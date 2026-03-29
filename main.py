"""PayPT — Local-First Expense Tracker."""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler

from PyQt6.QtWidgets import QApplication

from src.config.config_manager import ConfigManager
from src.ocr.engine import OCREngine
from src.storage.storage_manager import StorageManager
from src.ui.dialogs import show_path_missing, show_tesseract_missing
from src.ui.main_window import MainWindow
from src.ui.setup_dialog import SetupDialog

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

    # Also log to stderr at INFO level
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    root.addHandler(console)


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("PayPT")

    config = ConfigManager()
    setup_logging(config)
    logger.info("PayPT starting")

    # Check Tesseract
    if not OCREngine.check_tesseract():
        logger.error("Tesseract OCR not found")
        show_tesseract_missing(None)
        sys.exit(1)

    # First launch setup
    if config.is_first_launch():
        dialog = SetupDialog()
        if dialog.exec():
            config.save(dialog.selected_path)
            config.ensure_dirs()
            logger.info("First launch setup complete: %s", dialog.selected_path)
        else:
            logger.info("First launch setup cancelled")
            sys.exit(0)

    # Validate Dropbox path
    dropbox_path = config.get_dropbox_path()
    if not dropbox_path.is_dir():
        logger.warning("Dropbox path missing: %s", dropbox_path)
        if show_path_missing(None, str(dropbox_path)):
            dialog = SetupDialog()
            if dialog.exec():
                config.save(dialog.selected_path)
                config.ensure_dirs()
            else:
                sys.exit(0)
        else:
            sys.exit(0)

    # Create services
    storage = StorageManager(config)
    ocr_engine = OCREngine()

    # Show main window
    window = MainWindow(config, storage, ocr_engine)
    window.show()

    logger.info("PayPT ready")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
