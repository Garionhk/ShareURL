"""Logging: rotating file next to the exe + a Qt bridge for the log panel.

A custom SUCCESS level (between INFO and WARNING) marks highlight events —
URL assigned, settings saved — rendered in the accent color in the panel.
"""

import logging
from datetime import datetime
from logging.handlers import RotatingFileHandler

from PySide6.QtCore import QObject, Signal

from .util import app_dir

LOG_FILENAME = "shareurl.log"

SUCCESS = 25
logging.addLevelName(SUCCESS, "SUCCESS")


class LogBridge(QObject):
    """Re-emits log records as a Qt signal so any thread can feed the UI panel."""

    message = Signal(str, str, int)  # time "HH:MM:SS", message, levelno


class QtLogHandler(logging.Handler):
    def __init__(self, bridge: LogBridge):
        super().__init__(level=logging.INFO)
        self.bridge = bridge

    def emit(self, record: logging.LogRecord) -> None:
        try:
            time_str = datetime.fromtimestamp(record.created).strftime("%H:%M:%S")
            self.bridge.message.emit(time_str, record.getMessage(), record.levelno)
        except Exception:
            pass


def setup_logging() -> logging.Logger:
    """File handler at DEBUG (includes raw cloudflared output); panel is INFO."""
    logger = logging.getLogger("shareurl")
    logger.setLevel(logging.DEBUG)
    if logger.handlers:  # already configured
        return logger

    try:
        file_handler = RotatingFileHandler(
            app_dir() / LOG_FILENAME,
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8",
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)-7s %(name)s: %(message)s")
        )
        logger.addHandler(file_handler)
    except OSError:
        pass  # read-only location; UI panel still works

    return logger
