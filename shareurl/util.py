"""Path helpers, cloudflared discovery, and Windows-startup registration."""

import os
import shutil
import sys
from pathlib import Path

from . import APP_NAME


def is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def app_dir() -> Path:
    """Directory next to the exe (frozen) or the project root (dev).

    Settings JSON and log files live here.
    """
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def bundle_dir() -> Path:
    """Where PyInstaller extracts bundled data files (_MEIPASS)."""
    if is_frozen():
        return Path(getattr(sys, "_MEIPASS", app_dir()))
    return app_dir()


def find_asset(name: str) -> Path | None:
    """Locate a bundled asset (e.g. "icon.png").

    Checks the assets folder next to the exe/project and the PyInstaller
    extraction dir. Returns None if not found.
    """
    for base in (app_dir(), bundle_dir()):
        candidate = base / "assets" / name
        if candidate.is_file():
            return candidate
    return None


def find_cloudflared() -> str | None:
    """Locate cloudflared.exe.

    Order: next to the exe (user override) → bundled inside the package →
    anywhere on PATH. Returns None if not found.
    """
    for candidate in (app_dir() / "cloudflared.exe", bundle_dir() / "cloudflared.exe"):
        if candidate.is_file():
            return str(candidate)
    return shutil.which("cloudflared")


def _startup_command() -> str:
    if is_frozen():
        return f'"{sys.executable}"'
    main_py = app_dir() / "main.py"
    return f'"{sys.executable}" "{main_py}"'


def set_launch_on_startup(enable: bool) -> None:
    """Register/unregister the app in HKCU\\...\\Run (per-user, no admin needed)."""
    if os.name != "nt":
        return
    import winreg

    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as key:
        if enable:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, _startup_command())
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except FileNotFoundError:
                pass


def detect_local_scheme(port: int, timeout: float = 1.5) -> str:
    """Return 'https' if the local service speaks TLS on this port, else 'http'.

    Some services (e.g. the AI photobooth) serve HTTPS locally with a
    self-signed cert; pointing cloudflared at them with http:// makes the
    tunnel return a Cloudflare error page.
    """
    import socket
    import ssl

    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout) as sock:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            with context.wrap_socket(sock, server_hostname="localhost"):
                return "https"
    except (OSError, ssl.SSLError):
        return "http"


def probe_local_service(port: int, timeout: float = 1.0) -> bool:
    """Return True if something is listening on 127.0.0.1:<port>."""
    import socket

    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            return True
    except OSError:
        return False
