"""Expense summary dialog with monthly and yearly statistics."""

from __future__ import annotations

import logging
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

if TYPE_CHECKING:
    from src.models.expense import Expense

logger = logging.getLogger(__name__)


class NumericTableWidgetItem(QTableWidgetItem):
    """Table item that sorts by an explicit numeric value."""

    def __init__(self, text: str, numeric_value: object) -> None:
        super().__init__(text)
        self._numeric_value = numeric_value

    def __lt__(self, other: QTableWidgetItem) -> bool:
        if isinstance(other, NumericTableWidgetItem):
            return self._numeric_value < other._numeric_value
        return super().__lt__(other)


class SummaryDialog(QDialog):
    """Dialog displaying expense summaries and statistics."""

    def __init__(self, expenses: list[Expense], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.expenses = expenses
        self._init_ui()
        self._populate_summaries()

    def _init_ui(self) -> None:
        self.setWindowTitle("Expense Summary Report")
        self.setMinimumSize(900, 600)

        layout = QVBoxLayout(self)

        # Period selector
        period_layout = QHBoxLayout()
        period_layout.addWidget(QLabel("Period:"))

        self._period_combo = QComboBox()
        self._period_combo.currentIndexChanged.connect(self._on_period_changed)
        period_layout.addWidget(self._period_combo)

        period_layout.addStretch()

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        period_layout.addWidget(close_btn)

        layout.addLayout(period_layout)

        # Tabs for different summary views
        self._tabs = QTabWidget()

        # Overview Tab
        self._overview_widget = self._create_overview_tab()
        self._tabs.addTab(self._overview_widget, "Overview")

        # By Category Tab
        self._category_widget = self._create_table_tab()
        self._tabs.addTab(self._category_widget, "By Category")

        # By Payer Tab
        self._payer_widget = self._create_table_tab()
        self._tabs.addTab(self._payer_widget, "By Payer")

        # By Payment Method Tab
        self._payment_widget = self._create_table_tab()
        self._tabs.addTab(self._payment_widget, "By Payment Method")

        # By Vendor Tab
        self._vendor_widget = self._create_table_tab()
        self._tabs.addTab(self._vendor_widget, "By Vendor")

        layout.addWidget(self._tabs)

    def _create_overview_tab(self) -> QWidget:
        """Create overview tab with key statistics."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Statistics group
        stats_group = QGroupBox("Summary Statistics")
        stats_layout = QVBoxLayout(stats_group)

        self._total_label = QLabel()
        self._total_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2196F3;")
        stats_layout.addWidget(self._total_label)

        self._count_label = QLabel()
        stats_layout.addWidget(self._count_label)

        self._average_label = QLabel()
        stats_layout.addWidget(self._average_label)

        self._min_label = QLabel()
        stats_layout.addWidget(self._min_label)

        self._max_label = QLabel()
        stats_layout.addWidget(self._max_label)

        layout.addWidget(stats_group)

        # Currency breakdown group
        currency_group = QGroupBox("By Currency")
        currency_layout = QVBoxLayout(currency_group)

        self._currency_table = QTableWidget()
        self._currency_table.setColumnCount(3)
        self._currency_table.setHorizontalHeaderLabels(["Currency", "Total", "Count"])
        self._currency_table.verticalHeader().setVisible(False)
        self._currency_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        currency_layout.addWidget(self._currency_table)

        layout.addWidget(currency_group)
        layout.addStretch()

        return widget

    def _create_table_tab(self) -> QTableWidget:
        """Create a generic table widget for breakdown tabs."""
        table = QTableWidget()
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["Category", "Total", "Count"])
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.setSortingEnabled(True)
        return table

    def _populate_summaries(self) -> None:
        """Populate period selector and summary data."""
        # Extract unique year-month combinations
        periods = set()
        for expense in self.expenses:
            try:
                date = datetime.fromisoformat(expense.transaction_date)
                periods.add((date.year, date.month))
            except (ValueError, AttributeError):
                pass

        # Sort periods and populate combo
        sorted_periods = sorted(periods, reverse=True)

        self._period_combo.clear()
        self._period_combo.addItem("All Time", None)

        for year in sorted(set(y for y, _ in sorted_periods), reverse=True):
            self._period_combo.addItem(f"{year} (Full Year)", (year, None))

        for year, month in sorted_periods:
            month_name = datetime(year, month, 1).strftime("%B")
            self._period_combo.addItem(f"{month_name} {year}", (year, month))

        # Populate with all-time data initially
        self._update_summaries(None)

    def _on_period_changed(self, index: int) -> None:
        """Handle period selection change."""
        period = self._period_combo.itemData(index)
        self._update_summaries(period)

    def _update_summaries(self, period: tuple[int, int | None] | None) -> None:
        """Update all summary views based on selected period."""
        # Filter expenses by period
        if period is None:
            filtered = self.expenses
        elif period[1] is None:
            # Full year
            year = period[0]
            filtered = [
                e for e in self.expenses
                if e.transaction_date.startswith(str(year))
            ]
        else:
            # Specific month
            year, month = period
            month_str = f"{year}-{month:02d}"
            filtered = [
                e for e in self.expenses
                if e.transaction_date.startswith(month_str)
            ]

        if not filtered:
            self._clear_summaries()
            return

        # Update overview
        self._update_overview(filtered)

        # Update breakdown tables
        self._update_category_breakdown(filtered)
        self._update_payer_breakdown(filtered)
        self._update_payment_breakdown(filtered)
        self._update_vendor_breakdown(filtered)

    def _update_overview(self, expenses: list[Expense]) -> None:
        """Update overview statistics."""
        if not expenses:
            return

        # Group by currency
        by_currency = defaultdict(list)
        for expense in expenses:
            by_currency[expense.currency].append(expense.amount)

        # Calculate primary currency stats (use first currency or most common)
        if len(by_currency) == 1:
            primary_currency = next(iter(by_currency))
            amounts = by_currency[primary_currency]

            total = sum(amounts)
            count = len(amounts)
            average = total / count if count > 0 else Decimal("0")
            min_amount = min(amounts) if amounts else Decimal("0")
            max_amount = max(amounts) if amounts else Decimal("0")

            self._total_label.setText(f"Total: {total:,.2f} {primary_currency}")
            self._count_label.setText(f"Number of Expenses: {count}")
            self._average_label.setText(f"Average: {average:,.2f} {primary_currency}")
            self._min_label.setText(f"Smallest: {min_amount:,.2f} {primary_currency}")
            self._max_label.setText(f"Largest: {max_amount:,.2f} {primary_currency}")
        else:
            self._total_label.setText("Total: Mixed currencies - see breakdown below")
            self._count_label.setText(
                f"Number of Expenses: {len(expenses)} across {len(by_currency)} currencies"
            )
            self._average_label.setText("Average: unavailable across mixed currencies")
            self._min_label.setText("Smallest: unavailable across mixed currencies")
            self._max_label.setText("Largest: unavailable across mixed currencies")

        # Update currency breakdown
        self._currency_table.setRowCount(len(by_currency))
        for row, (currency, amounts) in enumerate(sorted(by_currency.items())):
            self._currency_table.setItem(row, 0, QTableWidgetItem(currency))

            total_item = NumericTableWidgetItem(f"{sum(amounts):,.2f}", sum(amounts))
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._currency_table.setItem(row, 1, total_item)

            count_item = NumericTableWidgetItem(str(len(amounts)), len(amounts))
            count_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._currency_table.setItem(row, 2, count_item)

        self._currency_table.resizeColumnsToContents()

    def _update_category_breakdown(self, expenses: list[Expense]) -> None:
        """Update category breakdown table."""
        by_category = defaultdict(list)
        for expense in expenses:
            category = expense.category if expense.category else "Uncategorized"
            by_category[category].append(expense.amount)

        self._populate_breakdown_table(self._category_widget, by_category, "Category")

    def _update_payer_breakdown(self, expenses: list[Expense]) -> None:
        """Update payer breakdown table."""
        by_payer = defaultdict(list)
        for expense in expenses:
            by_payer[expense.payer_name].append(expense.amount)

        self._populate_breakdown_table(self._payer_widget, by_payer, "Payer")

    def _update_payment_breakdown(self, expenses: list[Expense]) -> None:
        """Update payment method breakdown table."""
        by_payment = defaultdict(list)
        for expense in expenses:
            by_payment[expense.payment_method.value].append(expense.amount)

        self._populate_breakdown_table(self._payment_widget, by_payment, "Payment Method")

    def _update_vendor_breakdown(self, expenses: list[Expense]) -> None:
        """Update vendor breakdown table."""
        by_vendor = defaultdict(list)
        for expense in expenses:
            by_vendor[expense.vendor].append(expense.amount)

        self._populate_breakdown_table(self._vendor_widget, by_vendor, "Vendor")

    def _populate_breakdown_table(
        self,
        table: QTableWidget,
        data: dict[str, list[Decimal]],
        label: str
    ) -> None:
        """Populate a breakdown table with aggregated data."""
        table.setSortingEnabled(False)
        table.setRowCount(len(data))

        # Update header
        table.setHorizontalHeaderLabels([label, "Total", "Count"])

        # Sort by total descending
        sorted_data = sorted(data.items(), key=lambda x: sum(x[1]), reverse=True)

        for row, (key, amounts) in enumerate(sorted_data):
            table.setItem(row, 0, QTableWidgetItem(key))

            total_item = NumericTableWidgetItem(f"{sum(amounts):,.2f}", sum(amounts))
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 1, total_item)

            count_item = NumericTableWidgetItem(str(len(amounts)), len(amounts))
            count_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 2, count_item)

        table.resizeColumnsToContents()
        table.setSortingEnabled(True)

    def _clear_summaries(self) -> None:
        """Clear all summary displays."""
        self._total_label.setText("No expenses in selected period")
        self._count_label.clear()
        self._average_label.clear()
        self._min_label.clear()
        self._max_label.clear()
        self._currency_table.setRowCount(0)
        self._category_widget.setRowCount(0)
        self._payer_widget.setRowCount(0)
        self._payment_widget.setRowCount(0)
        self._vendor_widget.setRowCount(0)
