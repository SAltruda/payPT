"""New expense view: Form (left) + Receipt preview (right)."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QSplitter, QWidget

from src.models.expense import Expense
from src.ocr.engine import OCREngine
from src.storage.storage_manager import StorageManager
from src.ui.expense_form import ExpenseForm
from src.ui.receipt_viewer import ReceiptViewer


class NewExpenseView(QWidget):
    """New expense view: Form (left) + Receipt preview (right)."""

    expense_saved = pyqtSignal()  # Forward from form

    def __init__(
        self,
        storage: StorageManager,
        ocr_engine: OCREngine,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.storage = storage
        self.ocr_engine = ocr_engine
        self._init_ui()

    def _init_ui(self) -> None:
        """Initialize the UI with horizontal splitter."""
        # Create horizontal splitter
        self._splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left: Expense form (without preview)
        self._form = ExpenseForm(self.storage, self.ocr_engine)
        self._form.expense_saved.connect(self._on_expense_saved)
        self._form.receipt_updated.connect(self._on_receipt_updated)

        # Right: Receipt viewer
        self._viewer = ReceiptViewer()

        # Add to splitter
        self._splitter.addWidget(self._form)
        self._splitter.addWidget(self._viewer)

        # Set initial sizes for 50/50 split
        self._splitter.setSizes([500, 500])

        # Set splitter as main layout
        from PyQt6.QtWidgets import QVBoxLayout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._splitter)

    def _on_expense_saved(self) -> None:
        """Forward expense_saved signal to parent."""
        self.expense_saved.emit()
        # Clear receipt viewer after save
        self._viewer.clear_receipt()

    def _on_receipt_updated(self, path: Path) -> None:
        """Handle receipt update from form."""
        self._viewer.set_receipt(path)

    def load_expense(self, expense: Expense) -> None:
        """Load expense for editing (both form and receipt).

        Args:
            expense: Expense to load for editing
        """
        self._form.load_expense(expense)
        # Receipt will be automatically updated via receipt_updated signal
        # when form loads the expense
