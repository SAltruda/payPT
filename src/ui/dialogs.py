from __future__ import annotations

from PyQt6.QtWidgets import QMessageBox, QWidget


def show_error_dialog(parent: QWidget | None, title: str, message: str) -> None:
    """Show a critical error dialog."""
    QMessageBox.critical(parent, title, message)


def show_duplicate_warning(parent: QWidget | None) -> bool:
    """Show duplicate expense warning. Returns True if user wants to proceed."""
    result = QMessageBox.warning(
        parent,
        "Possible Duplicate",
        "A similar expense already exists (same date, vendor, amount).\n\n"
        "Submit anyway?",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    )
    return result == QMessageBox.StandardButton.Yes


def show_delete_confirmation(parent: QWidget | None) -> bool:
    """Show delete confirmation. Returns True if user confirms."""
    result = QMessageBox.question(
        parent,
        "Delete Expense",
        "Are you sure you want to delete this expense?\n\n"
        "This will remove both the data file and the receipt.",
        QMessageBox.StandardButton.Delete | QMessageBox.StandardButton.Cancel,
        QMessageBox.StandardButton.Cancel,
    )
    return result == QMessageBox.StandardButton.Delete


def show_tesseract_missing(parent: QWidget | None) -> None:
    """Show Tesseract not found error with install instructions."""
    QMessageBox.critical(
        parent,
        "Tesseract OCR Not Found",
        "Tesseract OCR is an external system requirement and was not found.\n\n"
        "Install it:\n"
        "  macOS:   brew install tesseract\n"
        "  Windows: choco install tesseract\n"
        "  Linux:   sudo apt install tesseract-ocr\n\n"
        "Make sure the `tesseract` command is available on your PATH, then restart PayPT.",
    )


def show_path_invalid(parent: QWidget | None, path: str, reason: str) -> bool:
    """Show invalid storage path details. Returns True if user wants to reconfigure."""
    result = QMessageBox.warning(
        parent,
        "Storage Folder Unavailable",
        f"The configured storage folder cannot be used:\n{path}\n\nReason:\n{reason}\n\n"
        "Would you like to select a different folder?",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.Yes,
    )
    return result == QMessageBox.StandardButton.Yes


def show_path_missing(parent: QWidget | None, path: str) -> bool:
    """Show missing Dropbox path error. Returns True if user wants to reconfigure."""
    result = QMessageBox.warning(
        parent,
        "Dropbox Folder Not Found",
        f"The configured Dropbox folder does not exist:\n{path}\n\n"
        "Would you like to select a new folder?",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.Yes,
    )
    return result == QMessageBox.StandardButton.Yes
