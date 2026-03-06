"""PayPT - Local-First Expense Tracker

Main entry point for the PayPT desktop application.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import src.config.config_manager
import src.storage.storage_manager
import src.ocr.receipt_processor
import src.gui.main_window


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)

logger = logging.getLogger(__name__)


def main() -> None:
    """Initialize and launch the PayPT application."""
    try:
        # Initialize configuration manager
        logger.info("Initializing PayPT...")
        config = src.config.config_manager.ConfigManager()

        # Get storage directories from config
        data_dir = config.get_data_dir()
        receipts_dir = config.get_receipts_dir()

        logger.info(f"Data directory: {data_dir}")
        logger.info(f"Receipts directory: {receipts_dir}")

        # Initialize storage manager
        storage = src.storage.storage_manager.StorageManager(data_dir, receipts_dir)

        # Initialize OCR processor
        try:
            ocr = src.ocr.receipt_processor.ReceiptProcessor()
            logger.info("OCR processor initialized successfully")
        except Exception as e:
            logger.warning(f"OCR initialization warning: {e}")
            logger.warning("OCR functionality may be limited")
            ocr = src.ocr.receipt_processor.ReceiptProcessor()

        # Launch GUI
        logger.info("Launching GUI...")
        app = src.gui.main_window.MainWindow(config, storage, ocr)
        app.mainloop()

    except ImportError as e:
        logger.error(f"Missing dependency: {e}")
        logger.error("Please ensure all required packages are installed")
        logger.error("Run: pip install -r paypt_requirements.txt")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Fatal error during startup: {e}")
        logger.exception("Full traceback:")
        sys.exit(1)


if __name__ == "__main__":
    main()
