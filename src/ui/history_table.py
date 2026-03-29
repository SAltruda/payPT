from __future__ import annotations

import logging

from PyQt6.QtCore import QDate, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QDateEdit,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.models.expense import Expense
from src.storage.storage_manager import StorageManager
from src.ui.dialogs import show_delete_confirmation, show_error_dialog

logger = logging.getLogger(__name__)


class HistoryTable(QWidget):
    """Right panel: expense history with filtering, edit/delete actions."""

    edit_requested = pyqtSignal(object)

    def __init__(self, storage: StorageManager, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.storage = storage
        self._expenses: list[Expense] = []
        self._init_ui()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        # --- Filter Bar ---
        filter_layout = QHBoxLayout()

        self._payer_filter = QLineEdit()
        self._payer_filter.setPlaceholderText("Filter payer...")
        self._payer_filter.setClearButtonEnabled(True)
        self._payer_filter.textChanged.connect(self._on_filter_changed)
        filter_layout.addWidget(self._payer_filter)

        self._vendor_filter = QLineEdit()
        self._vendor_filter.setPlaceholderText("Filter vendor...")
        self._vendor_filter.setClearButtonEnabled(True)
        self._vendor_filter.textChanged.connect(self._on_filter_changed)
        filter_layout.addWidget(self._vendor_filter)

        # Date From
        self._from_check = QCheckBox("From:")
        self._from_check.toggled.connect(self._on_filter_changed)
        filter_layout.addWidget(self._from_check)
        self._from_date = QDateEdit()
        self._from_date.setCalendarPopup(True)
        self._from_date.setDisplayFormat("yyyy-MM-dd")
        self._from_date.setDate(QDate.currentDate().addMonths(-1))
        self._from_date.setEnabled(False)
        self._from_check.toggled.connect(self._from_date.setEnabled)
        self._from_date.dateChanged.connect(self._on_filter_changed)
        filter_layout.addWidget(self._from_date)

        # Date To
        self._to_check = QCheckBox("To:")
        self._to_check.toggled.connect(self._on_filter_changed)
        filter_layout.addWidget(self._to_check)
        self._to_date = QDateEdit()
        self._to_date.setCalendarPopup(True)
        self._to_date.setDisplayFormat("yyyy-MM-dd")
        self._to_date.setDate(QDate.currentDate())
        self._to_date.setEnabled(False)
        self._to_check.toggled.connect(self._to_date.setEnabled)
        self._to_date.dateChanged.connect(self._on_filter_changed)
        filter_layout.addWidget(self._to_date)

        # Buttons
        clear_btn = QPushButton("Clear Filters")
        clear_btn.clicked.connect(self._clear_filters)
        filter_layout.addWidget(clear_btn)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh)
        filter_layout.addWidget(refresh_btn)

        layout.addLayout(filter_layout)

        # --- Table ---
        self._table = QTableWidget()
        self._table.setColumnCount(8)
        self._table.setHorizontalHeaderLabels(
            ["Date", "Payer", "Vendor", "Amount", "Currency", "Description", "Payment", "Actions"]
        )
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setAlternatingRowColors(True)
        self._table.verticalHeader().setVisible(False)

        # Column widths
        header = self._table.horizontalHeader()
        header.resizeSection(0, 100)   # Date
        header.resizeSection(1, 120)   # Payer
        header.resizeSection(2, 150)   # Vendor
        header.resizeSection(3, 80)    # Amount
        header.resizeSection(4, 60)    # Currency
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)  # Description
        header.resizeSection(6, 140)   # Payment
        header.resizeSection(7, 120)   # Actions

        layout.addWidget(self._table)

        # --- Conflict Warning Bar ---
        self._conflict_bar = QLabel()
        self._conflict_bar.setStyleSheet(
            "QLabel { background: #FFF3CD; color: #856404; padding: 8px; "
            "border: 1px solid #FFEEBA; border-radius: 4px; }"
        )
        self._conflict_bar.setVisible(False)
        layout.addWidget(self._conflict_bar)

    # --- Filtering ---

    def _on_filter_changed(self) -> None:
        self._display_expenses()

    def _clear_filters(self) -> None:
        self._payer_filter.clear()
        self._vendor_filter.clear()
        self._from_check.setChecked(False)
        self._to_check.setChecked(False)
        self._display_expenses()

    def _apply_filters(self, expenses: list[Expense]) -> list[Expense]:
        result = expenses

        payer_text = self._payer_filter.text().strip().lower()
        if payer_text:
            result = [e for e in result if payer_text in e.payer_name.lower()]

        vendor_text = self._vendor_filter.text().strip().lower()
        if vendor_text:
            result = [e for e in result if vendor_text in e.vendor.lower()]

        if self._from_check.isChecked():
            from_str = self._from_date.date().toString("yyyy-MM-dd")
            result = [e for e in result if e.transaction_date >= from_str]

        if self._to_check.isChecked():
            to_str = self._to_date.date().toString("yyyy-MM-dd")
            result = [e for e in result if e.transaction_date <= to_str]

        return result

    # --- Data Loading ---

    def refresh(self) -> None:
        """Reload expenses from disk and display."""
        self._expenses = self.storage.load_all()
        self._display_expenses()

        # Check conflicts
        conflicts = self.storage.detect_conflicts()
        if conflicts:
            self._conflict_bar.setText(
                f"Warning: Dropbox sync conflicts detected: {len(conflicts)} file(s). Check the data folder."
            )
            self._conflict_bar.setVisible(True)
        else:
            self._conflict_bar.setVisible(False)

    def _display_expenses(self) -> None:
        filtered = self._apply_filters(self._expenses)
        self._table.setRowCount(0)

        for expense in filtered:
            row = self._table.rowCount()
            self._table.insertRow(row)

            self._table.setItem(row, 0, QTableWidgetItem(expense.transaction_date))
            self._table.setItem(row, 1, QTableWidgetItem(expense.payer_name))
            self._table.setItem(row, 2, QTableWidgetItem(expense.vendor))

            amount_item = QTableWidgetItem(str(expense.amount))
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._table.setItem(row, 3, amount_item)

            self._table.setItem(row, 4, QTableWidgetItem(expense.currency))
            self._table.setItem(row, 5, QTableWidgetItem(expense.description))
            self._table.setItem(row, 6, QTableWidgetItem(expense.payment_method.value))

            # Action buttons
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(2, 2, 2, 2)

            edit_btn = QPushButton("Edit")
            edit_btn.setStyleSheet("QPushButton { padding: 2px 8px; }")
            edit_btn.clicked.connect(lambda checked, e=expense: self._on_edit_clicked(e))
            action_layout.addWidget(edit_btn)

            delete_btn = QPushButton("Delete")
            delete_btn.setStyleSheet("QPushButton { padding: 2px 8px; color: #F44336; }")
            delete_btn.clicked.connect(lambda checked, e=expense: self._on_delete_clicked(e))
            action_layout.addWidget(delete_btn)

            self._table.setCellWidget(row, 7, action_widget)

    # --- Actions ---

    def _on_edit_clicked(self, expense: Expense) -> None:
        self.edit_requested.emit(expense)

    def _on_delete_clicked(self, expense: Expense) -> None:
        if not show_delete_confirmation(self):
            return
        try:
            self.storage.delete_expense(expense)
            logger.info("Expense deleted: %s", expense.id)
            self.refresh()
        except OSError as e:
            logger.error("Delete failed: %s", e)
            show_error_dialog(self, "Delete Error", f"Failed to delete expense:\n{e}")
