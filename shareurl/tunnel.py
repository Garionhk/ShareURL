"""cloudflared Quick Tunnel lifecycle management.

Runs `cloudflared tunnel --url http://localhost:<port>` as a subprocess,
parses the assigned trycloudflare.com URL from its output, and keeps a
watchdog: if the process dies unexpectedly it is restarted with
exponential backoff (2s → 60s) and the NEW URL is re-published.
"""

import logging
import re
import subprocess
import threading
import time
from enum import Enum

from PySide6.QtCore import QObject, Signal

from .logsetup import SUCCESS
from .strings import tr
from .util import detect_local_scheme

log = logging.getLogger("shareurl.tunnel")

URL_RE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")
URL_TIMEOUT_SECONDS = 30
MAX_URL_FAILURES = 3
BACKOFF_INITIAL = 2
BACKOFF_MAX = 60


class TunnelState(Enum):
    STOPPED = "stopped"
    STARTING = "starting"
    ONLINE = "online"
    RECONNECTING = "reconnecting"
    ERROR = "error"


class TunnelManager(QObject):
    """Owns the cloudflared subprocess and its watchdog thread.

    Signals are emitted from the worker thread; Qt delivers them queued to
    the UI thread automatically.
    """

    url_ready = Signal(str)
    state_changed = Signal(object)  # TunnelState

    def __init__(self, exe_getter, port_getter, parent=None):
        super().__init__(parent)
        self._exe_getter = exe_getter
        self._port_getter = port_getter
        self._thread: threading.Thread | None = None
        self._proc: subprocess.Popen | None = None
        self._stop_event = threading.Event()
        self._start_lock = threading.Lock()
        self.state = TunnelState.STOPPED

    # ---- public API (call from any thread) ----------------------------

    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        with self._start_lock:
            if self.is_running():
                return
            self._stop_event.clear()
            self._thread = threading.Thread(target=self._loop, daemon=True, name="tunnel-loop")
            self._thread.start()

    def stop(self, join: bool = False) -> None:
        self._stop_event.set()
        self._terminate_proc()
        if join and self._thread is not None:
            self._thread.join(timeout=10)

    def restart(self) -> None:
        """Stop then start again (used when the port changes). Non-blocking."""

        def worker():
            self.stop(join=True)
            self.start()

        threading.Thread(target=worker, daemon=True, name="tunnel-restart").start()

    # ---- internals -----------------------------------------------------

    def _set_state(self, state: TunnelState) -> None:
        self.state = state
        self.state_changed.emit(state)

    def _terminate_proc(self) -> None:
        proc = self._proc
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            except OSError:
                pass

    def _loop(self) -> None:
        url_failures = 0
        backoff = BACKOFF_INITIAL
        first_attempt = True

        while not self._stop_event.is_set():
            self._set_state(TunnelState.STARTING if first_attempt else TunnelState.RECONNECTING)

            try:
                url = self._spawn_and_wait_for_url()
            except FileNotFoundError:
                log.error(tr("err_cloudflared_missing").splitlines()[0])
                self._set_state(TunnelState.ERROR)
                return
            except OSError as exc:
                log.error("cloudflared launch failed: %s", exc)
                self._set_state(TunnelState.ERROR)
                return

            if self._stop_event.is_set():
                break

            if url is None:
                self._terminate_proc()
                url_failures += 1
                if url_failures >= MAX_URL_FAILURES:
                    log.error(tr("log_url_gave_up"))
                    self._set_state(TunnelState.ERROR)
                    return
                log.warning(tr("log_url_timeout", n=url_failures))
                self._stop_event.wait(BACKOFF_INITIAL)
                continue

            url_failures = 0
            backoff = BACKOFF_INITIAL
            log.log(SUCCESS, tr("log_url_assigned", url=url))
            self.url_ready.emit(url)
            self._set_state(TunnelState.ONLINE)

            # Watchdog: wait until the process exits or we are told to stop.
            while not self._stop_event.is_set() and self._proc.poll() is None:
                self._stop_event.wait(0.5)

            if self._stop_event.is_set():
                break

            # Unexpected exit → restart with exponential backoff. The old
            # URL is dead forever; a fresh one is parsed on the next pass.
            log.warning(tr("log_crashed", code=self._proc.returncode, delay=backoff))
            self._set_state(TunnelState.RECONNECTING)
            self._stop_event.wait(backoff)
            backoff = min(backoff * 2, BACKOFF_MAX)
            first_attempt = False

        self._terminate_proc()
        log.info(tr("log_stopped"))
        self._set_state(TunnelState.STOPPED)

    def _spawn_and_wait_for_url(self) -> str | None:
        """Start cloudflared and wait up to 30s for the assigned URL."""
        exe = self._exe_getter()
        if not exe:
            raise FileNotFoundError("cloudflared.exe not found")
        port = self._port_getter()
        log.info(tr("log_tunnel_starting", port=port))

        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        # 127.0.0.1 (not "localhost") avoids IPv6/IPv4 binding mismatches, and
        # the Host header is rewritten to what the origin expects locally —
        # services that validate Host reject requests arriving with
        # "Host: xxxx.trycloudflare.com" otherwise.
        scheme = detect_local_scheme(port)
        cmd = [
            exe,
            "tunnel",
            "--url", f"{scheme}://127.0.0.1:{port}",
            "--http-host-header", f"localhost:{port}",
            "--no-autoupdate",
        ]
        if scheme == "https":
            # Local HTTPS services use self-signed certs cloudflared can't verify.
            cmd.append("--no-tls-verify")
        log.debug("spawning: %s", " ".join(cmd))
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,  # cloudflared logs (incl. the URL) go to stderr
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=creation_flags,
        )
        self._proc = proc

        found = threading.Event()
        holder: dict[str, str] = {}

        def reader():
            try:
                for line in proc.stdout:
                    line = line.rstrip()
                    if line:
                        log.debug("cloudflared: %s", line)
                    match = URL_RE.search(line)
                    if match and not found.is_set():
                        holder["url"] = match.group(0)
                        found.set()
            except (OSError, ValueError):
                pass  # pipe closed on shutdown

        threading.Thread(target=reader, daemon=True, name="cloudflared-reader").start()

        deadline = time.monotonic() + URL_TIMEOUT_SECONDS
        while time.monotonic() < deadline and not self._stop_event.is_set():
            if found.wait(timeout=0.25):
                return holder["url"]
            if proc.poll() is not None:
                # Process died before printing a URL; give the reader a
                # moment to drain any final buffered line containing it.
                found.wait(timeout=1)
                break
        return holder.get("url")
