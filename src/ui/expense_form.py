from __future__ import annotations

import logging
from decimal import Decimal, InvalidOperation
from enum import Enum
from pathlib import Path

from PyQt6.QtCore import QDate, Qt, QThread, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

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
    receipt_updated = pyqtSignal(Path)  # Emitted when receipt changes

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
        self._active_ocr_workers: list[OCRWorker] = []
        self._ocr_request_id = 0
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
        browse_btn.setText("Select Receipt...")
        browse_btn.clicked.connect(self._on_browse)
        upload_layout.addWidget(browse_btn)
        self._browse_btn = browse_btn

        # Progress bar
        self._progress_bar = QProgressBar()
        self._progress_bar.setVisible(False)
        upload_layout.addWidget(self._progress_bar)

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

        self._commit_btn = QPushButton("Submit")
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

    def _notify_receipt_change(self, path: Path) -> None:
        """Notify external viewer of receipt change.

        Args:
            path: Path to the receipt file
        """
        self.receipt_updated.emit(path)
        logger.info("Receipt updated: %s", path.name)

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
        # Advance the request id so any older in-flight OCR work becomes stale.
        self._invalidate_pending_ocr()
        request_id = self._ocr_request_id

        self._receipt_path = path
        self._drop_zone.setText(f"📄 {path.name}")
        self._drop_zone.setStyleSheet(
            "QLabel { border: 2px solid #4CAF50; border-radius: 8px; "
            "padding: 20px; background: #f0fff0; color: #333; }"
        )
        self._progress_bar.setVisible(True)
        self._progress_bar.setValue(0)
        self._browse_btn.setEnabled(False)

        # Notify receipt change
        self._notify_receipt_change(path)

        worker = OCRWorker(self.ocr_engine, path)
        self._ocr_worker = worker
        self._active_ocr_workers.append(worker)
        worker.progress.connect(
            lambda value, request_id=request_id: self._on_ocr_progress(request_id, value)
        )
        worker.completed.connect(
            lambda result, request_id=request_id: self._on_ocr_complete(request_id, result)
        )
        worker.failed.connect(
            lambda error, request_id=request_id: self._on_ocr_failed(request_id, error)
        )
        worker.finished.connect(
            lambda request_id=request_id, worker=worker: self._on_ocr_finished(request_id, worker)
        )
        worker.start()

    def _invalidate_pending_ocr(self) -> None:
        """Invalidate any in-flight OCR result and reset OCR-related UI state."""
        self._ocr_request_id += 1
        self._progress_bar.setVisible(False)
        self._browse_btn.setEnabled(True)

    def _on_ocr_progress(self, request_id: int, value: int) -> None:
        if request_id != self._ocr_request_id:
            return
        self._progress_bar.setValue(value)

    def _on_ocr_complete(self, request_id: int, result: OCRResult) -> None:
        if request_id != self._ocr_request_id:
            logger.info("Ignoring stale OCR result for request %d", request_id)
            return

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

    def _on_ocr_failed(self, request_id: int, error: str) -> None:
        if request_id != self._ocr_request_id:
            logger.info("Ignoring stale OCR error for request %d", request_id)
            return

        self._progress_bar.setVisible(False)
        self._browse_btn.setEnabled(True)
        logger.error("OCR failed: %s", error)
        show_error_dialog(self, "OCR Error", f"Failed to process receipt:\n{error}")

    def _on_ocr_finished(self, request_id: int, worker: OCRWorker) -> None:
        """Clean up finished OCR workers without letting stale results affect the UI."""
        self._active_ocr_workers = [active for active in self._active_ocr_workers if active is not worker]
        if request_id == self._ocr_request_id and self._ocr_worker is worker:
            self._ocr_worker = None
        worker.deleteLater()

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

    # --- Submit (NEW state) ---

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
            logger.info("Expense submitted: %s", expense.json_filename)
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
        self._invalidate_pending_ocr()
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

        # Notify receipt change if receipt file exists
        if self._receipt_path.exists():
            self._notify_receipt_change(self._receipt_path)
        else:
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
        self._invalidate_pending_ocr()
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
