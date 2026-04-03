import logging
import os
import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from subgen import APP_NAME, APP_VERSION
from subgen.core.transcriber import Transcriber
from subgen.core.utils import app_data_dir, resource_path
from subgen.ui.main_window import MainWindow


class _NullWriter:
    def write(self, _text):
        return 0

    def flush(self):
        return None


def configure_stdio() -> None:
    if sys.stdout is None:
        sys.stdout = _NullWriter()
    if sys.stderr is None:
        sys.stderr = _NullWriter()


def configure_logging() -> None:
    log_dir = app_data_dir()
    log_path = log_dir / "subgen.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding="utf-8"),
        ],
    )
    logging.info("SubGen starting")


def load_stylesheet(app: QApplication) -> None:
    style_path = resource_path(Path("ui") / "styles.qss")
    if style_path.exists():
        app.setStyleSheet(style_path.read_text(encoding="utf-8"))
        logging.info("Stylesheet loaded from %s", style_path)
    else:
        logging.warning("Stylesheet not found: %s", style_path)


def load_app_icon(app: QApplication) -> None:
    icon_path = resource_path(Path("assets") / "app_icon.ico")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
        logging.info("App icon loaded from %s", icon_path)
    else:
        logging.warning("App icon not found: %s", icon_path)


def main() -> int:
    configure_stdio()
    configure_logging()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    load_app_icon(app)
    load_stylesheet(app)

    transcriber = Transcriber()

    window = MainWindow(transcriber=transcriber)
    window.show()
    logging.info("Main window shown")

    transcriber.preload_model()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
