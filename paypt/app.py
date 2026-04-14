"""Application entry point used by installed launches and local development."""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler

from PyQt6.QtWidgets import QApplication

from src.config.config_manager import ConfigManager
from src.ocr.engine import OCREngine
from src.storage.storage_manager import StorageManager
from src.ui.dialogs import show_path_invalid, show_tesseract_missing
from src.ui.main_window import MainWindow
from src.ui.setup_dialog import SetupDialog
from src.version import APP_NAME

logger = logging.getLogger("paypt")


def setup_logging(config: ConfigManager) -> None:
    """Configure logging with RotatingFileHandler."""
    log_dir = config._config_dir
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "paypt.log"

    handler = RotatingFileHandler(log_file, maxBytes=1_000_000, backupCount=5)
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    )

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)
    root.addHandler(handler)

    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    root.addHandler(console)


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)

    config = ConfigManager()
    setup_logging(config)
    logger.info("%s starting", APP_NAME)

    if not OCREngine.check_tesseract():
        logger.error("Tesseract OCR not found")
        show_tesseract_missing(None)
        sys.exit(1)

    if config.is_first_launch():
        dialog = SetupDialog()
        if dialog.exec():
            config.save(dialog.selected_path)
            config.ensure_dirs()
            logger.info("First launch setup complete: %s", dialog.selected_path)
        else:
            logger.info("First launch setup cancelled")
            sys.exit(0)

    dropbox_path = config.get_dropbox_path()
    path_valid, path_error = config.validate_storage_path(dropbox_path)
    if not path_valid:
        display_path = str(dropbox_path) if dropbox_path is not None else "(not configured)"
        logger.warning("Storage path unavailable: %s (%s)", display_path, path_error)
        if show_path_invalid(None, display_path, path_error):
            dialog = SetupDialog()
            if dialog.exec():
                config.save(dialog.selected_path)
                config.ensure_dirs()
            else:
                sys.exit(0)
        else:
            sys.exit(0)

    storage = StorageManager(config)
    ocr_engine = OCREngine()

    window = MainWindow(config, storage, ocr_engine)
    window.show()

    logger.info("%s ready", APP_NAME)
    sys.exit(app.exec())
