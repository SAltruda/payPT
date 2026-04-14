from __future__ import annotations

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QMainWindow,
    QStackedWidget,
    QStatusBar,
    QWidget,
)

from src.config.config_manager import ConfigManager
from src.models.expense import Expense
from src.ocr.engine import OCREngine
from src.storage.storage_manager import StorageManager
from src.ui.history_table import HistoryTable
from src.ui.new_expense_view import NewExpenseView
from src.ui.sidebar import SidebarWidget
from src.ui.themes import ThemeManager
from src.version import main_window_title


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
        self.setWindowTitle(main_window_title())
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

        # Create central widget with horizontal layout
        central = QWidget()
        main_layout = QHBoxLayout(central)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Sidebar (left, fixed width)
        self._sidebar = SidebarWidget()
        self._sidebar.view_changed.connect(self._on_view_changed)
        main_layout.addWidget(self._sidebar)

        # Stacked widget for views (right, expanding)
        self._stacked_widget = QStackedWidget()

        # Create views
        self._new_expense_view = NewExpenseView(self.storage, self.ocr_engine)
        self._new_expense_view.expense_saved.connect(self._on_expense_saved)

        self._history_table = HistoryTable(self.storage)
        self._history_table.edit_requested.connect(self._on_edit_requested)

        # Add to stack
        self._stacked_widget.addWidget(self._new_expense_view)  # index 0
        self._stacked_widget.addWidget(self._history_table)      # index 1

        main_layout.addWidget(self._stacked_widget, 1)  # stretch
        self.setCentralWidget(central)

        # Set default view
        self._sidebar.select_view("new_expense")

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

    def _on_view_changed(self, view_name: str) -> None:
        """Handle sidebar navigation.

        Args:
            view_name: "new_expense" or "history"
        """
        if view_name == "new_expense":
            self._stacked_widget.setCurrentWidget(self._new_expense_view)
        elif view_name == "history":
            self._stacked_widget.setCurrentWidget(self._history_table)

    def _on_edit_requested(self, expense: Expense) -> None:
        """Handle edit from history: switch view and load expense.

        Args:
            expense: Expense to edit
        """
        self._stacked_widget.setCurrentWidget(self._new_expense_view)
        self._sidebar.select_view("new_expense")
        self._new_expense_view.load_expense(expense)
        self.statusBar().showMessage(f"Editing: {expense.vendor}", 3000)

    def _on_expense_saved(self) -> None:
        """Handle expense saved signal — refresh history and update status."""
        self._history_table.refresh()
        self.statusBar().showMessage("Expense saved", 3000)
