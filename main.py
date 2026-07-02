"""ShareURL entry point."""

import sys

from PySide6.QtWidgets import QApplication

from shareurl import APP_NAME, __version__, strings
from shareurl.config import Settings
from shareurl.logsetup import setup_logging


def main() -> int:
    logger = setup_logging()
    logger.info("%s v%s starting", APP_NAME, __version__)

    settings = Settings.load()
    strings.set_lang(settings.language)

    # Imported after the language is set so module-level defaults are right.
    from shareurl.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setQuitOnLastWindowClosed(False)  # lives in the tray

    window = MainWindow(settings)
    if not settings.start_minimized:
        window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
