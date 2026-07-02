"""Settings persistence.

Settings live in shareurl_settings.json next to the exe. The file is an
implementation detail written only by the app — if it is missing or
corrupted it is silently recreated with defaults.
"""

import json
import logging
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from .util import app_dir

log = logging.getLogger("shareurl.config")

SETTINGS_FILENAME = "shareurl_settings.json"


@dataclass
class Settings:
    service_port: int = 8080
    ntfy_topic: str = ""
    auto_start_sharing: bool = False
    start_minimized: bool = False
    launch_on_startup: bool = False
    language: str = "zh"  # "zh" or "en"

    @staticmethod
    def path() -> Path:
        return app_dir() / SETTINGS_FILENAME

    @classmethod
    def load(cls) -> "Settings":
        settings = cls()
        try:
            raw = json.loads(cls.path().read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("settings root is not an object")
            for f in fields(cls):
                value = raw.get(f.name)
                if isinstance(value, type(getattr(settings, f.name))):
                    setattr(settings, f.name, value)
            if not (1 <= settings.service_port <= 65535):
                settings.service_port = cls.service_port
            if settings.language not in ("zh", "en"):
                settings.language = cls.language
        except FileNotFoundError:
            settings.save()
        except Exception as exc:  # corrupted file → recreate silently
            log.warning("Settings file unreadable (%s); recreating defaults.", exc)
            settings = cls()
            settings.save()
        return settings

    def save(self) -> None:
        try:
            self.path().write_text(
                json.dumps(asdict(self), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as exc:
            log.error("Could not write settings file: %s", exc)
