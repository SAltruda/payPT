from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QMainWindow,
    QSplitter,
    QStatusBar,
    QWidget,
)

from src.config.config_manager import ConfigManager
from src.ocr.engine import OCREngine
from src.storage.storage_manager import StorageManager
from src.ui.expense_form import ExpenseForm
from src.ui.history_table import HistoryTable


class MainWindow(QMainWindow):
    """Main application window with expense form (left) and history table (right)."""

    def __init__(
        self,
        config: ConfigManager,
        storage: StorageManager,
        ocr_engine: OCREngine,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.config = config
        self.storage = storage
        self.ocr_engine = ocr_engine

        self._init_ui()

    def _init_ui(self) -> None:
        self.setWindowTitle("PayPT v1.0.0 — Expense Tracker")
        self.setMinimumSize(1000, 600)

        # Central splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left panel: Expense form
        self._expense_form = ExpenseForm(self.storage, self.ocr_engine)
        self._expense_form.expense_saved.connect(self._on_expense_saved)

        # Right panel: History table
        self._history_table = HistoryTable(self.storage)
        self._history_table.edit_requested.connect(self._expense_form.load_expense)

        splitter.addWidget(self._expense_form)
        splitter.addWidget(self._history_table)
        splitter.setSizes([400, 600])

        self.setCentralWidget(splitter)

        # Status bar
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Ready")

        # Basic stylesheet
        self.setStyleSheet("""
            QGroupBox { font-weight: bold; margin-top: 8px; }
            QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 4px; }
            QPushButton { min-height: 28px; }
            QTableWidget { gridline-color: #ddd; }
            QTableWidget::item { padding: 4px; }
        """)

        # Load expenses on startup
        self._history_table.refresh()

    def _on_expense_saved(self) -> None:
        """Handle expense saved signal — refresh history and update status."""
        self._history_table.refresh()
        self.statusBar().showMessage("Expense saved", 3000)
