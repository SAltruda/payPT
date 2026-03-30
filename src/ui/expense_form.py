from __future__ import annotations

import logging
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from enum import Enum
from pathlib import Path

from PyQt6.QtCore import QThread, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
    QFileDialog,
)
from PyQt6.QtCore import QDate, QUrl
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QPixmap

from src.models.expense import Expense, OCRResult, PaymentMethod
from src.ocr.engine import OCREngine
from src.storage.storage_manager import StorageManager
from src.ui.dialogs import show_duplicate_warning, show_error_dialog

logger = logging.getLogger(__name__)


class OCRWorker(QThread):
    """Background thread for OCR processing."""

    progress = pyqtSignal(int)
    completed = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, ocr_engine: OCREngine, file_path: Path) -> None:
        super().__init__()
        self.ocr_engine = ocr_engine
        self.file_path = file_path

    def run(self) -> None:
        try:
            result = self.ocr_engine.process_file(self.file_path, self.progress.emit)
            self.completed.emit(result)
        except Exception as e:
            logger.error("OCR failed: %s", e)
            self.failed.emit(str(e))


class FormState(Enum):
    NEW = "new"
    EDITING = "editing"


class ExpenseForm(QWidget):
    """Expense entry form with receipt upload and OCR."""

    expense_saved = pyqtSignal()

    def __init__(
        self,
        storage: StorageManager,
        ocr_engine: OCREngine,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.storage = storage
        self.ocr_engine = ocr_engine
        self._state = FormState.NEW
        self._receipt_path: Path | None = None
        self._editing_expense: Expense | None = None
        self._ocr_worker: OCRWorker | None = None
        self._init_ui()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)

        # --- Receipt Upload Section ---
        upload_group = QGroupBox("Receipt")
        upload_layout = QVBoxLayout(upload_group)

        # Drop zone
        self._drop_zone = QLabel("Drop receipt here\nor click Browse")
        self._drop_zone.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._drop_zone.setMinimumHeight(80)
        self._drop_zone.setStyleSheet(
            "QLabel { border: 2px dashed #aaa; border-radius: 8px; "
            "padding: 20px; background: #f8f8f8; color: #666; }"
        )
        self._drop_zone.setAcceptDrops(True)
        upload_layout.addWidget(self._drop_zone)

        # Browse button
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._on_browse)
        upload_layout.addWidget(browse_btn)
        self._browse_btn = browse_btn

        # Progress bar
        self._progress_bar = QProgressBar()
        self._progress_bar.setVisible(False)
        upload_layout.addWidget(self._progress_bar)

        # Receipt Preview
        preview_label = QLabel("Preview:")
        preview_label.setVisible(False)
        upload_layout.addWidget(preview_label)
        self._preview_label = preview_label

        self._preview_image = QLabel()
        self._preview_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_image.setStyleSheet(
            "QLabel { border: 1px solid #ddd; border-radius: 4px; "
            "padding: 4px; background: white; }"
        )
        self._preview_image.setMinimumHeight(200)
        self._preview_image.setMaximumHeight(300)
        self._preview_image.setScaledContents(False)
        self._preview_image.setVisible(False)

        # Wrap preview in scroll area for large images
        scroll_area = QScrollArea()
        scroll_area.setWidget(self._preview_image)
        scroll_area.setWidgetResizable(True)
        scroll_area.setVisible(False)
        upload_layout.addWidget(scroll_area)
        self._preview_scroll = scroll_area

        layout.addWidget(upload_group)

        # --- Form Fields ---
        form_group = QGroupBox("Expense Details")
        form_layout = QFormLayout(form_group)

        self._date_edit = QDateEdit()
        self._date_edit.setCalendarPopup(True)
        self._date_edit.setDisplayFormat("yyyy-MM-dd")
        self._date_edit.setDate(QDate.currentDate())
        form_layout.addRow("Date:", self._date_edit)

        self._amount_edit = QLineEdit()
        self._amount_edit.setPlaceholderText("0.00")
        form_layout.addRow("Amount:", self._amount_edit)

        self._currency_edit = QLineEdit()
        self._currency_edit.setPlaceholderText("EUR")
        self._currency_edit.setMaxLength(3)
        form_layout.addRow("Currency:", self._currency_edit)

        self._vendor_edit = QLineEdit()
        self._vendor_edit.setPlaceholderText("Store / company name")
        form_layout.addRow("Vendor:", self._vendor_edit)

        self._payer_edit = QLineEdit()
        self._payer_edit.setPlaceholderText("Your name")
        form_layout.addRow("Payer Name:", self._payer_edit)

        # Description with character counter
        desc_layout = QHBoxLayout()
        self._desc_edit = QLineEdit()
        self._desc_edit.setPlaceholderText("Brief description")
        self._desc_edit.setMaxLength(50)
        self._desc_edit.textChanged.connect(self._on_desc_changed)
        desc_layout.addWidget(self._desc_edit)
        self._desc_counter = QLabel("0/50")
        self._desc_counter.setStyleSheet("color: #888;")
        desc_layout.addWidget(self._desc_counter)
        form_layout.addRow("Description:", desc_layout)

        # Category combobox with predefined categories
        self._category_combo = QComboBox()
        self._category_combo.setEditable(True)  # Allow custom categories
        self._category_combo.addItem("", "")  # Empty option
        predefined_categories = [
            "Meals & Entertainment",
            "Travel",
            "Transportation",
            "Office Supplies",
            "Software & Subscriptions",
            "Marketing & Advertising",
            "Professional Services",
            "Training & Education",
            "Equipment & Hardware",
            "Utilities",
            "Other",
        ]
        for cat in predefined_categories:
            self._category_combo.addItem(cat, cat)
        form_layout.addRow("Category:", self._category_combo)

        self._payment_combo = QComboBox()
        for pm in PaymentMethod:
            self._payment_combo.addItem(pm.value, pm)
        form_layout.addRow("Payment Method:", self._payment_combo)

        layout.addWidget(form_group)

        # --- Buttons ---
        btn_layout = QHBoxLayout()

        self._commit_btn = QPushButton("Commit")
        self._commit_btn.setStyleSheet("QPushButton { background: #2196F3; color: white; padding: 8px 16px; border-radius: 4px; }")
        self._commit_btn.clicked.connect(self._on_commit)
        btn_layout.addWidget(self._commit_btn)

        self._update_btn = QPushButton("Update")
        self._update_btn.setStyleSheet("QPushButton { background: #FF9800; color: white; padding: 8px 16px; border-radius: 4px; }")
        self._update_btn.clicked.connect(self._on_update)
        self._update_btn.setVisible(False)
        btn_layout.addWidget(self._update_btn)

        self._cancel_btn = QPushButton("Cancel")
        self._cancel_btn.setStyleSheet("QPushButton { padding: 8px 16px; border-radius: 4px; }")
        self._cancel_btn.clicked.connect(self._on_cancel)
        self._cancel_btn.setVisible(False)
        btn_layout.addWidget(self._cancel_btn)

        self._clear_btn = QPushButton("Clear")
        self._clear_btn.setStyleSheet("QPushButton { padding: 8px 16px; border-radius: 4px; }")
        self._clear_btn.clicked.connect(self.clear_form)
        btn_layout.addWidget(self._clear_btn)

        layout.addWidget(QWidget())  # spacer
        layout.addLayout(btn_layout)

        # Enable drag-and-drop on the whole widget
        self.setAcceptDrops(True)

        # Tab order: receipt → date → amount → currency → vendor → payer → description → payment → commit
        self.setTabOrder(self._browse_btn, self._date_edit)
        self.setTabOrder(self._date_edit, self._amount_edit)
        self.setTabOrder(self._amount_edit, self._currency_edit)
        self.setTabOrder(self._currency_edit, self._vendor_edit)
        self.setTabOrder(self._vendor_edit, self._payer_edit)
        self.setTabOrder(self._payer_edit, self._desc_edit)
        self.setTabOrder(self._desc_edit, self._payment_combo)
        self.setTabOrder(self._payment_combo, self._commit_btn)

    # --- Drag and Drop ---

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls and self._is_valid_receipt(urls[0].toLocalFile()):
                event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent) -> None:
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if self._is_valid_receipt(file_path):
                self._start_ocr(Path(file_path))

    @staticmethod
    def _is_valid_receipt(path: str) -> bool:
        return Path(path).suffix.lower() in (".pdf", ".jpg", ".jpeg", ".png")

    def _update_preview(self, path: Path) -> None:
        """Load and display receipt preview image."""
        try:
            pixmap = None

            if path.suffix.lower() == ".pdf":
                # Convert PDF first page to image
                import fitz  # PyMuPDF
                doc = fitz.open(path)
                if doc.page_count > 0:
                    page = doc[0]
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better quality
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
                # Scale to fit preview area while maintaining aspect ratio
                scaled_pixmap = pixmap.scaled(
                    400, 300,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self._preview_image.setPixmap(scaled_pixmap)
                self._preview_label.setVisible(True)
                self._preview_scroll.setVisible(True)
                logger.info("Receipt preview loaded: %s", path.name)
            else:
                self._hide_preview()
                logger.warning("Failed to load receipt preview: %s", path.name)

        except Exception as e:
            logger.error("Preview error: %s", e)
            self._hide_preview()

    def _hide_preview(self) -> None:
        """Hide the receipt preview."""
        self._preview_label.setVisible(False)
        self._preview_scroll.setVisible(False)
        self._preview_image.clear()

    # --- File Selection ---

    def _on_browse(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Receipt",
            "",
            "Receipts (*.pdf *.jpg *.jpeg *.png)",
        )
        if file_path:
            self._start_ocr(Path(file_path))

    # --- OCR ---

    def _start_ocr(self, path: Path) -> None:
        # Cancel any running OCR worker before starting a new one
        if self._ocr_worker is not None and self._ocr_worker.isRunning():
            self._ocr_worker.quit()
            self._ocr_worker.wait(3000)

        self._receipt_path = path
        self._drop_zone.setText(f"📄 {path.name}")
        self._drop_zone.setStyleSheet(
            "QLabel { border: 2px solid #4CAF50; border-radius: 8px; "
            "padding: 20px; background: #f0fff0; color: #333; }"
        )
        self._progress_bar.setVisible(True)
        self._progress_bar.setValue(0)
        self._browse_btn.setEnabled(False)

        # Update preview
        self._update_preview(path)

        self._ocr_worker = OCRWorker(self.ocr_engine, path)
        self._ocr_worker.progress.connect(self._on_ocr_progress)
        self._ocr_worker.completed.connect(self._on_ocr_complete)
        self._ocr_worker.failed.connect(self._on_ocr_failed)
        self._ocr_worker.start()

    def _on_ocr_progress(self, value: int) -> None:
        self._progress_bar.setValue(value)

    def _on_ocr_complete(self, result: OCRResult) -> None:
        self._progress_bar.setVisible(False)
        self._browse_btn.setEnabled(True)

        # Populate fields from OCR (only non-None values)
        if result.date:
            d = QDate.fromString(result.date, "yyyy-MM-dd")
            if d.isValid():
                self._date_edit.setDate(d)
            else:
                logger.debug("OCR date '%s' did not parse as yyyy-MM-dd", result.date)

        if result.amount is not None:
            self._amount_edit.setText(str(result.amount))

        if result.currency:
            self._currency_edit.setText(result.currency.upper())

        if result.vendor:
            self._vendor_edit.setText(result.vendor)

        logger.info(
            "OCR complete: confidence=%.0f%%, fields=%d/4",
            result.confidence * 100,
            sum(1 for f in [result.date, result.amount, result.currency, result.vendor] if f is not None),
        )

    def _on_ocr_failed(self, error: str) -> None:
        self._progress_bar.setVisible(False)
        self._browse_btn.setEnabled(True)
        logger.error("OCR failed: %s", error)
        show_error_dialog(self, "OCR Error", f"Failed to process receipt:\n{error}")

    # --- Description counter ---

    def _on_desc_changed(self, text: str) -> None:
        count = len(text)
        self._desc_counter.setText(f"{count}/50")
        if count >= 45:
            self._desc_counter.setStyleSheet("color: #F44336;")
        else:
            self._desc_counter.setStyleSheet("color: #888;")

    # --- Validation ---

    def validate(self) -> list[str]:
        errors = []
        fields = {
            "Payer Name": self._payer_edit,
            "Vendor": self._vendor_edit,
            "Currency": self._currency_edit,
            "Description": self._desc_edit,
        }

        # Reset styles
        for widget in fields.values():
            widget.setStyleSheet("")
        self._amount_edit.setStyleSheet("")

        for name, widget in fields.items():
            if not widget.text().strip():
                errors.append(f"{name} is required")
                widget.setStyleSheet("border: 1px solid red;")

        # Amount validation
        amount_text = self._amount_edit.text().strip()
        if not amount_text:
            errors.append("Amount is required")
            self._amount_edit.setStyleSheet("border: 1px solid red;")
        else:
            try:
                val = Decimal(amount_text)
                if val <= 0:
                    errors.append("Amount must be positive")
                    self._amount_edit.setStyleSheet("border: 1px solid red;")
            except InvalidOperation:
                errors.append("Amount must be a valid number")
                self._amount_edit.setStyleSheet("border: 1px solid red;")

        # Receipt validation
        if self._receipt_path is None:
            errors.append("Receipt is required")

        return errors

    # --- Commit (NEW state) ---

    def _on_commit(self) -> None:
        errors = self.validate()
        if errors:
            show_error_dialog(self, "Validation Error", "\n".join(errors))
            return

        expense = self._build_expense()

        # Check duplicate
        dup = self.storage.check_duplicate(
            expense.transaction_date, expense.vendor, expense.amount
        )
        if dup and not show_duplicate_warning(self):
            return

        try:
            self.storage.save_expense(expense, self._receipt_path)
            logger.info("Expense committed: %s", expense.json_filename)
            self.expense_saved.emit()
            self.clear_form()
        except OSError as e:
            logger.error("Save failed: %s", e)
            show_error_dialog(self, "Save Error", f"Failed to save expense:\n{e}")

    # --- Update (EDITING state) ---

    def _on_update(self) -> None:
        errors = self.validate()
        if errors:
            show_error_dialog(self, "Validation Error", "\n".join(errors))
            return

        new_expense = self._build_expense()
        # Preserve id and created_at from original
        new_expense.id = self._editing_expense.id
        new_expense.created_at = self._editing_expense.created_at

        # Determine if receipt changed
        original_receipt = self.storage.config.get_receipts_dir() / self._editing_expense.receipt_filename
        if self._receipt_path and self._receipt_path != original_receipt:
            new_receipt = self._receipt_path
        else:
            new_receipt = None

        try:
            self.storage.update_expense(self._editing_expense, new_expense, new_receipt)
            logger.info("Expense updated: %s", new_expense.id)
            self.expense_saved.emit()
            self.clear_form()
        except OSError as e:
            logger.error("Update failed: %s", e)
            show_error_dialog(self, "Update Error", f"Failed to update expense:\n{e}")

    # --- Cancel (EDITING state) ---

    def _on_cancel(self) -> None:
        self.clear_form()

    # --- Load for editing ---

    def load_expense(self, expense: Expense) -> None:
        """Populate form from existing expense for editing."""
        self._editing_expense = expense
        self._receipt_path = self.storage.config.get_receipts_dir() / expense.receipt_filename

        # Populate fields
        d = QDate.fromString(expense.transaction_date, "yyyy-MM-dd")
        if d.isValid():
            self._date_edit.setDate(d)
        self._amount_edit.setText(str(expense.amount))
        self._currency_edit.setText(expense.currency)
        self._vendor_edit.setText(expense.vendor)
        self._payer_edit.setText(expense.payer_name)
        self._desc_edit.setText(expense.description)

        # Set category (either from dropdown or custom text)
        category_text = expense.category
        category_index = self._category_combo.findText(category_text)
        if category_index >= 0:
            self._category_combo.setCurrentIndex(category_index)
        else:
            # Custom category not in dropdown - set as current text
            self._category_combo.setCurrentText(category_text)

        # Set payment method
        for i in range(self._payment_combo.count()):
            if self._payment_combo.itemData(i) == expense.payment_method:
                self._payment_combo.setCurrentIndex(i)
                break

        # Update drop zone
        self._drop_zone.setText(f"📄 {expense.receipt_filename}")
        self._drop_zone.setStyleSheet(
            "QLabel { border: 2px solid #4CAF50; border-radius: 8px; "
            "padding: 20px; background: #f0fff0; color: #333; }"
        )

        # Update preview if receipt file exists
        if self._receipt_path.exists():
            self._update_preview(self._receipt_path)
        else:
            self._hide_preview()
            logger.warning("Receipt file not found: %s", self._receipt_path)

        self._set_state(FormState.EDITING)

    # --- Form state ---

    def _set_state(self, state: FormState) -> None:
        self._state = state
        if state == FormState.NEW:
            self._commit_btn.setVisible(True)
            self._update_btn.setVisible(False)
            self._cancel_btn.setVisible(False)
        else:
            self._commit_btn.setVisible(False)
            self._update_btn.setVisible(True)
            self._cancel_btn.setVisible(True)

    # --- Clear ---

    def clear_form(self) -> None:
        self._date_edit.setDate(QDate.currentDate())
        self._amount_edit.clear()
        self._currency_edit.clear()
        self._vendor_edit.clear()
        self._payer_edit.clear()
        self._desc_edit.clear()
        self._category_combo.setCurrentIndex(0)
        self._payment_combo.setCurrentIndex(0)
        self._receipt_path = None
        self._editing_expense = None
        self._drop_zone.setText("Drop receipt here\nor click Browse")
        self._drop_zone.setStyleSheet(
            "QLabel { border: 2px dashed #aaa; border-radius: 8px; "
            "padding: 20px; background: #f8f8f8; color: #666; }"
        )
        # Hide preview
        self._hide_preview()
        # Reset validation styles
        for widget in [self._amount_edit, self._payer_edit, self._vendor_edit,
                       self._currency_edit, self._desc_edit]:
            widget.setStyleSheet("")
        self._set_state(FormState.NEW)

    # --- Build expense from form ---

    def _build_expense(self) -> Expense:
        return Expense(
            payer_name=self._payer_edit.text().strip(),
            transaction_date=self._date_edit.date().toString("yyyy-MM-dd"),
            amount=Decimal(self._amount_edit.text().strip()),
            currency=self._currency_edit.text().strip().upper(),
            vendor=self._vendor_edit.text().strip(),
            description=self._desc_edit.text().strip(),
            payment_method=self._payment_combo.currentData(),
            category=self._category_combo.currentText().strip(),
        )
