from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QApplication,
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
from src.ui.themes import ThemeManager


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

        # Menu bar
        menubar = self.menuBar()
        view_menu = menubar.addMenu("&View")

        # Dark mode toggle action
        self._dark_mode_action = QAction("🌙 Dark Mode", self)
        self._dark_mode_action.setCheckable(True)
        self._dark_mode_action.setChecked(self.config.get_dark_mode())
        self._dark_mode_action.triggered.connect(self._toggle_dark_mode)
        view_menu.addAction(self._dark_mode_action)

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

        # Apply theme based on saved preference
        self._apply_theme()

        # Load expenses on startup
        self._history_table.refresh()

    def _apply_theme(self) -> None:
        """Apply the current theme based on config."""
        dark_mode = self.config.get_dark_mode()
        app = QApplication.instance()
        if app:
            ThemeManager.apply_theme(app, dark_mode)
        self._dark_mode_action.setChecked(dark_mode)

    def _toggle_dark_mode(self, checked: bool) -> None:
        """Toggle between light and dark themes."""
        self.config.set_dark_mode(checked)
        self._apply_theme()
        self.statusBar().showMessage(
            "Dark mode enabled" if checked else "Light mode enabled",
            2000
        )

    def _on_expense_saved(self) -> None:
        """Handle expense saved signal — refresh history and update status."""
        self._history_table.refresh()
        self.statusBar().showMessage("Expense saved", 3000)
