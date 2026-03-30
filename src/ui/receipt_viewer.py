"""Standalone receipt preview widget supporting PDF and images."""

from __future__ import annotations

import logging
from pathlib import Path

from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QPixmap, QResizeEvent
from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget

logger = logging.getLogger(__name__)


class ReceiptViewer(QWidget):
    """Standalone receipt preview widget supporting PDF and images."""

    receipt_changed = pyqtSignal(Path)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("receiptViewer")
        self._original_pixmap: QPixmap | None = None
        self._init_ui()

    def _init_ui(self) -> None:
        """Initialize the UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)

        # Preview image label
        self._preview_image = QLabel()
        self._preview_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_image.setStyleSheet(
            "QLabel { border: 1px solid #ddd; border-radius: 4px; "
            "padding: 8px; background: white; }"
        )
        self._preview_image.setScaledContents(False)

        layout.addWidget(self._preview_image)

        # Show placeholder by default
        self._show_placeholder()

    def resizeEvent(self, event: QResizeEvent) -> None:
        """Handle resize events to scale preview to fit."""
        super().resizeEvent(event)
        if self._original_pixmap and not self._original_pixmap.isNull():
            self._scale_to_fit()

    def set_receipt(self, path: Path | None) -> None:
        """Load and display receipt (PDF or image).

        Args:
            path: Path to receipt file (PDF or image)
        """
        if path is None or not path.exists():
            self._show_placeholder()
            if path is not None:
                logger.warning("Receipt file not found: %s", path)
            return

        try:
            pixmap = None

            if path.suffix.lower() == ".pdf":
                # Convert PDF first page to image
                import fitz  # PyMuPDF
                doc = fitz.open(path)
                if doc.page_count > 0:
                    page = doc[0]
                    # Higher zoom for better quality
                    pix = page.get_pixmap(matrix=fitz.Matrix(3, 3))
                    # Convert PyMuPDF pixmap to QPixmap
                    img_data = pix.tobytes("ppm")
                    qpixmap = QPixmap()
                    qpixmap.loadFromData(img_data)
                    pixmap = qpixmap
                doc.close()
            else:
                # Load image file directly
                pixmap = QPixmap(str(path))

            if pixmap and not pixmap.isNull():
                # Store original pixmap
                self._original_pixmap = pixmap
                self._preview_image.setStyleSheet(
                    "QLabel { border: 1px solid #ddd; border-radius: 4px; "
                    "padding: 8px; background: white; }"
                )
                # Scale to fit current size
                self._scale_to_fit()
                logger.info("Receipt preview loaded: %s", path.name)
                self.receipt_changed.emit(path)
            else:
                self._show_placeholder()
                logger.warning("Failed to load receipt preview: %s", path.name)

        except Exception as e:
            logger.error("Preview error: %s", e)
            self._show_placeholder()

    def _scale_to_fit(self) -> None:
        """Scale the original pixmap to fit the available space."""
        if not self._original_pixmap or self._original_pixmap.isNull():
            return

        # Get available size (accounting for padding and margins)
        available_size = self._preview_image.size()
        if available_size.width() <= 0 or available_size.height() <= 0:
            return

        # Scale to fit while maintaining aspect ratio
        scaled_pixmap = self._original_pixmap.scaled(
            available_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self._preview_image.setPixmap(scaled_pixmap)

    def clear_receipt(self) -> None:
        """Clear preview and show placeholder."""
        self._original_pixmap = None
        self._show_placeholder()

    def _show_placeholder(self) -> None:
        """Show placeholder when no receipt is loaded."""
        self._original_pixmap = None
        self._preview_image.clear()
        self._preview_image.setText("No receipt selected\n\nUpload a receipt to preview it here")
        self._preview_image.setStyleSheet(
            "QLabel { border: 2px dashed #ccc; border-radius: 8px; "
            "padding: 40px; background: #fafafa; color: #999; font-size: 14px; }"
        )
