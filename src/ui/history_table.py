from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QDate, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMenu,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.models.expense import Expense
from src.storage.storage_manager import StorageManager
from src.ui.dialogs import show_delete_confirmation, show_error_dialog
from src.ui.summary_dialog import SummaryDialog
from src.version import main_window_title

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

        # --- Global Search Bar ---
        search_layout = QHBoxLayout()

        self._global_search = QLineEdit()
        self._global_search.setPlaceholderText("🔍 Global search (search across all fields)...")
        self._global_search.setClearButtonEnabled(True)
        self._global_search.textChanged.connect(self._on_filter_changed)
        search_layout.addWidget(self._global_search)

        toggle_filters_btn = QPushButton("Show Advanced Filters")
        toggle_filters_btn.setCheckable(True)
        toggle_filters_btn.toggled.connect(self._toggle_advanced_filters)
        search_layout.addWidget(toggle_filters_btn)
        self._toggle_filters_btn = toggle_filters_btn

        layout.addLayout(search_layout)

        # --- Advanced Filter Box ---
        self._filter_group = QGroupBox("Advanced Filters")
        self._filter_group.setVisible(False)
        filter_grid = QGridLayout()

        # Row 0: Payer and Vendor
        filter_grid.addWidget(QLabel("Payer:"), 0, 0)
        self._payer_filter = QLineEdit()
        self._payer_filter.setPlaceholderText("Filter by payer name...")
        self._payer_filter.setClearButtonEnabled(True)
        self._payer_filter.textChanged.connect(self._on_filter_changed)
        filter_grid.addWidget(self._payer_filter, 0, 1)

        filter_grid.addWidget(QLabel("Vendor:"), 0, 2)
        self._vendor_filter = QLineEdit()
        self._vendor_filter.setPlaceholderText("Filter by vendor...")
        self._vendor_filter.setClearButtonEnabled(True)
        self._vendor_filter.textChanged.connect(self._on_filter_changed)
        filter_grid.addWidget(self._vendor_filter, 0, 3)

        # Row 1: Description and Currency
        filter_grid.addWidget(QLabel("Description:"), 1, 0)
        self._description_filter = QLineEdit()
        self._description_filter.setPlaceholderText("Filter by description...")
        self._description_filter.setClearButtonEnabled(True)
        self._description_filter.textChanged.connect(self._on_filter_changed)
        filter_grid.addWidget(self._description_filter, 1, 1)

        filter_grid.addWidget(QLabel("Currency:"), 1, 2)
        self._currency_filter = QComboBox()
        self._currency_filter.addItem("All Currencies", "")
        self._currency_filter.currentIndexChanged.connect(self._on_filter_changed)
        filter_grid.addWidget(self._currency_filter, 1, 3)

        # Row 2: Amount Range
        filter_grid.addWidget(QLabel("Amount (Min):"), 2, 0)
        self._amount_min = QLineEdit()
        self._amount_min.setPlaceholderText("Min amount...")
        self._amount_min.setClearButtonEnabled(True)
        self._amount_min.textChanged.connect(self._on_filter_changed)
        filter_grid.addWidget(self._amount_min, 2, 1)

        filter_grid.addWidget(QLabel("Amount (Max):"), 2, 2)
        self._amount_max = QLineEdit()
        self._amount_max.setPlaceholderText("Max amount...")
        self._amount_max.setClearButtonEnabled(True)
        self._amount_max.textChanged.connect(self._on_filter_changed)
        filter_grid.addWidget(self._amount_max, 2, 3)

        # Row 3: Payment Method and Category
        filter_grid.addWidget(QLabel("Payment Method:"), 3, 0)
        self._payment_filter = QComboBox()
        self._payment_filter.addItem("All Payment Methods", "")
        self._payment_filter.currentIndexChanged.connect(self._on_filter_changed)
        filter_grid.addWidget(self._payment_filter, 3, 1)

        filter_grid.addWidget(QLabel("Category:"), 3, 2)
        self._category_filter = QComboBox()
        self._category_filter.addItem("All Categories", "")
        self._category_filter.currentIndexChanged.connect(self._on_filter_changed)
        filter_grid.addWidget(self._category_filter, 3, 3)

        # Row 4: Date Range
        date_layout = QHBoxLayout()
        self._from_check = QCheckBox("From:")
        self._from_check.toggled.connect(self._on_filter_changed)
        date_layout.addWidget(self._from_check)

        self._from_date = QDateEdit()
        self._from_date.setCalendarPopup(True)
        self._from_date.setDisplayFormat("yyyy-MM-dd")
        self._from_date.setDate(QDate.currentDate().addMonths(-1))
        self._from_date.setEnabled(False)
        self._from_date.setMinimumWidth(120)
        self._from_check.toggled.connect(self._from_date.setEnabled)
        self._from_date.dateChanged.connect(self._on_filter_changed)
        date_layout.addWidget(self._from_date)

        self._to_check = QCheckBox("To:")
        self._to_check.toggled.connect(self._on_filter_changed)
        date_layout.addWidget(self._to_check)

        self._to_date = QDateEdit()
        self._to_date.setCalendarPopup(True)
        self._to_date.setDisplayFormat("yyyy-MM-dd")
        self._to_date.setDate(QDate.currentDate())
        self._to_date.setEnabled(False)
        self._to_date.setMinimumWidth(120)
        self._to_check.toggled.connect(self._to_date.setEnabled)
        self._to_date.dateChanged.connect(self._on_filter_changed)
        date_layout.addWidget(self._to_date)

        date_layout.addStretch()
        filter_grid.addLayout(date_layout, 4, 0, 1, 4)

        # Row 5: Action Buttons
        button_layout = QHBoxLayout()
        clear_btn = QPushButton("Clear All Filters")
        clear_btn.clicked.connect(self._clear_filters)
        button_layout.addWidget(clear_btn)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh)
        button_layout.addWidget(refresh_btn)

        export_btn = QPushButton("Export...")
        export_btn.setToolTip("Export expenses to CSV or Excel")
        export_btn.clicked.connect(self._show_export_menu)
        button_layout.addWidget(export_btn)
        self._export_btn = export_btn

        summary_btn = QPushButton("Summary Report")
        summary_btn.setToolTip("View expense summaries and statistics")
        summary_btn.clicked.connect(self._show_summary_dialog)
        button_layout.addWidget(summary_btn)

        button_layout.addStretch()
        filter_grid.addLayout(button_layout, 5, 0, 1, 4)

        self._filter_group.setLayout(filter_grid)
        layout.addWidget(self._filter_group)

        # --- Table ---
        self._table = QTableWidget()
        self._table.setColumnCount(9)
        self._table.setHorizontalHeaderLabels(
            ["Date", "Payer", "Vendor", "Amount", "Currency", "Category", "Description", "Payment", "Actions"]
        )
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setAlternatingRowColors(True)
        self._table.verticalHeader().setVisible(False)
        self._table.setSortingEnabled(True)
        self._table.itemDoubleClicked.connect(self._on_item_activated)
        self._table.itemActivated.connect(self._on_item_activated)

        # Column widths
        header = self._table.horizontalHeader()
        header.resizeSection(0, 100)   # Date
        header.resizeSection(1, 120)   # Payer
        header.resizeSection(2, 150)   # Vendor
        header.resizeSection(3, 80)    # Amount
        header.resizeSection(4, 60)    # Currency
        header.resizeSection(5, 150)   # Category
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)  # Description
        header.resizeSection(7, 140)   # Payment
        header.resizeSection(8, 120)   # Actions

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

    def _toggle_advanced_filters(self, checked: bool) -> None:
        """Toggle visibility of advanced filter group."""
        self._filter_group.setVisible(checked)
        self._toggle_filters_btn.setText(
            "Hide Advanced Filters" if checked else "Show Advanced Filters"
        )

    def _on_filter_changed(self) -> None:
        self._display_expenses()

    def _clear_filters(self) -> None:
        """Clear all filter fields."""
        self._global_search.clear()
        self._payer_filter.clear()
        self._vendor_filter.clear()
        self._description_filter.clear()
        self._amount_min.clear()
        self._amount_max.clear()
        self._currency_filter.setCurrentIndex(0)
        self._payment_filter.setCurrentIndex(0)
        self._category_filter.setCurrentIndex(0)
        self._from_check.setChecked(False)
        self._to_check.setChecked(False)
        self._display_expenses()

    def _apply_filters(self, expenses: list[Expense]) -> list[Expense]:
        """Apply all active filters to the expense list."""
        result = expenses

        # Global search across all text fields
        global_text = self._global_search.text().strip().lower()
        if global_text:
            result = [
                e for e in result
                if global_text in e.payer_name.lower()
                or global_text in e.vendor.lower()
                or global_text in e.description.lower()
                or global_text in e.currency.lower()
                or global_text in e.category.lower()
                or global_text in e.payment_method.value.lower()
                or global_text in str(e.amount)
                or global_text in e.transaction_date
            ]

        # Payer filter
        payer_text = self._payer_filter.text().strip().lower()
        if payer_text:
            result = [e for e in result if payer_text in e.payer_name.lower()]

        # Vendor filter
        vendor_text = self._vendor_filter.text().strip().lower()
        if vendor_text:
            result = [e for e in result if vendor_text in e.vendor.lower()]

        # Description filter
        desc_text = self._description_filter.text().strip().lower()
        if desc_text:
            result = [e for e in result if desc_text in e.description.lower()]

        # Currency filter
        currency = self._currency_filter.currentData()
        if currency:
            result = [e for e in result if e.currency == currency]

        # Payment method filter
        payment = self._payment_filter.currentData()
        if payment:
            result = [e for e in result if e.payment_method.value == payment]

        # Category filter
        category = self._category_filter.currentData()
        if category:
            result = [e for e in result if e.category == category]

        # Amount range filter
        min_text = self._amount_min.text().strip()
        if min_text:
            try:
                from decimal import Decimal
                min_amount = Decimal(min_text)
                result = [e for e in result if e.amount >= min_amount]
            except (ValueError, ArithmeticError):
                pass  # Ignore invalid input

        max_text = self._amount_max.text().strip()
        if max_text:
            try:
                from decimal import Decimal
                max_amount = Decimal(max_text)
                result = [e for e in result if e.amount <= max_amount]
            except (ValueError, ArithmeticError):
                pass  # Ignore invalid input

        # Date range filter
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
        self._populate_filter_dropdowns()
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

    def _populate_filter_dropdowns(self) -> None:
        """Populate currency and payment method dropdowns based on loaded expenses."""
        # Currency dropdown
        currencies = sorted(set(e.currency for e in self._expenses if e.currency))
        current_currency = self._currency_filter.currentData()
        self._currency_filter.clear()
        self._currency_filter.addItem("All Currencies", "")
        for currency in currencies:
            self._currency_filter.addItem(currency, currency)
        # Restore previous selection if it still exists
        if current_currency:
            index = self._currency_filter.findData(current_currency)
            if index >= 0:
                self._currency_filter.setCurrentIndex(index)

        # Payment method dropdown
        from src.models.expense import PaymentMethod
        current_payment = self._payment_filter.currentData()
        self._payment_filter.clear()
        self._payment_filter.addItem("All Payment Methods", "")
        for method in PaymentMethod:
            self._payment_filter.addItem(method.value, method.value)
        # Restore previous selection if it still exists
        if current_payment:
            index = self._payment_filter.findData(current_payment)
            if index >= 0:
                self._payment_filter.setCurrentIndex(index)

        # Category dropdown
        categories = sorted(set(e.category for e in self._expenses if e.category))
        current_category = self._category_filter.currentData()
        self._category_filter.clear()
        self._category_filter.addItem("All Categories", "")
        for category in categories:
            self._category_filter.addItem(category, category)
        # Restore previous selection if it still exists
        if current_category:
            index = self._category_filter.findData(current_category)
            if index >= 0:
                self._category_filter.setCurrentIndex(index)

    def _display_expenses(self) -> None:
        """Display filtered expenses in the table."""
        filtered = self._apply_filters(self._expenses)
        self._table.setSortingEnabled(False)
        self._table.setRowCount(0)

        # Update window title with filter count
        if len(filtered) < len(self._expenses):
            self.window().setWindowTitle(
                main_window_title(f"(Showing {len(filtered)} of {len(self._expenses)} expenses)")
            )
        else:
            self.window().setWindowTitle(
                main_window_title(f"({len(self._expenses)} expenses)")
            )

        for expense in filtered:
            row = self._table.rowCount()
            self._table.insertRow(row)

            date_item = QTableWidgetItem(expense.transaction_date)
            date_item.setData(Qt.ItemDataRole.UserRole, expense)
            self._table.setItem(row, 0, date_item)
            self._table.setItem(row, 1, QTableWidgetItem(expense.payer_name))
            self._table.setItem(row, 2, QTableWidgetItem(expense.vendor))

            amount_item = NumericTableWidgetItem(str(expense.amount), expense.amount)
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._table.setItem(row, 3, amount_item)

            self._table.setItem(row, 4, QTableWidgetItem(expense.currency))
            self._table.setItem(row, 5, QTableWidgetItem(expense.category))
            self._table.setItem(row, 6, QTableWidgetItem(expense.description))
            self._table.setItem(row, 7, QTableWidgetItem(expense.payment_method.value))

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

            self._table.setCellWidget(row, 8, action_widget)

        self._table.setSortingEnabled(True)

    def _on_item_activated(self, item: QTableWidgetItem) -> None:
        """Open the selected expense when a row is activated."""
        expense = self._expense_for_row(item.row())
        if expense is not None:
            self.edit_requested.emit(expense)

    def _expense_for_row(self, row: int) -> Expense | None:
        date_item = self._table.item(row, 0)
        if date_item is None:
            return None
        expense = date_item.data(Qt.ItemDataRole.UserRole)
        return expense if isinstance(expense, Expense) else None

    # --- Export ---

    def _show_export_menu(self) -> None:
        """Show export options menu."""
        menu = QMenu(self)

        csv_action = menu.addAction("Export to CSV")
        csv_action.triggered.connect(self._export_to_csv)

        excel_action = menu.addAction("Export to Excel")
        excel_action.triggered.connect(self._export_to_excel)

        # Show menu at button position
        menu.exec(self._export_btn.mapToGlobal(self._export_btn.rect().bottomLeft()))

    def _prepare_export_data(self) -> list[dict]:
        """Prepare expense data for export (applies current filters)."""
        filtered = self._apply_filters(self._expenses)
        export_data = []

        for expense in filtered:
            export_data.append({
                "ID": expense.id,
                "Date": expense.transaction_date,
                "Payer": expense.payer_name,
                "Vendor": expense.vendor,
                "Amount": str(expense.amount),
                "Currency": expense.currency,
                "Category": expense.category,
                "Description": expense.description,
                "Payment Method": expense.payment_method.value,
                "Receipt File": expense.receipt_filename,
                "Created At": expense.created_at,
                "Updated At": expense.updated_at,
            })

        return export_data

    def _export_to_csv(self) -> None:
        """Export filtered expenses to CSV file."""
        try:
            import pandas as pd

            data = self._prepare_export_data()
            if not data:
                show_error_dialog(self, "Export Error", "No expenses to export.")
                return

            # Generate default filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_name = f"paypt_expenses_{timestamp}.csv"

            # File dialog
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Export to CSV",
                default_name,
                "CSV Files (*.csv)"
            )

            if not file_path:
                return  # User cancelled

            # Export to CSV
            df = pd.DataFrame(data)
            df.to_csv(file_path, index=False, encoding="utf-8")

            logger.info("Exported %d expenses to CSV: %s", len(data), file_path)
            self.window().statusBar().showMessage(
                f"Successfully exported {len(data)} expenses to {Path(file_path).name}",
                5000
            )

        except ImportError:
            show_error_dialog(
                self,
                "Missing Dependency",
                "pandas library is required for CSV export.\n\n"
                "Install with: pip install pandas"
            )
        except Exception as e:
            logger.error("CSV export failed: %s", e)
            show_error_dialog(self, "Export Error", f"Failed to export to CSV:\n{e}")

    def _export_to_excel(self) -> None:
        """Export filtered expenses to Excel file."""
        try:
            import pandas as pd

            data = self._prepare_export_data()
            if not data:
                show_error_dialog(self, "Export Error", "No expenses to export.")
                return

            # Generate default filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_name = f"paypt_expenses_{timestamp}.xlsx"

            # File dialog
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Export to Excel",
                default_name,
                "Excel Files (*.xlsx)"
            )

            if not file_path:
                return  # User cancelled

            # Export to Excel
            df = pd.DataFrame(data)
            with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Expenses")

                # Auto-adjust column widths
                worksheet = writer.sheets["Expenses"]
                for idx, col in enumerate(df.columns):
                    max_length = max(
                        df[col].astype(str).apply(len).max(),
                        len(str(col))
                    )
                    worksheet.column_dimensions[chr(65 + idx)].width = min(max_length + 2, 50)

            logger.info("Exported %d expenses to Excel: %s", len(data), file_path)
            self.window().statusBar().showMessage(
                f"Successfully exported {len(data)} expenses to {Path(file_path).name}",
                5000
            )

        except ImportError as e:
            missing_lib = "pandas" if "pandas" in str(e) else "openpyxl"
            show_error_dialog(
                self,
                "Missing Dependency",
                f"{missing_lib} library is required for Excel export.\n\n"
                f"Install with: pip install {missing_lib}"
            )
        except Exception as e:
            logger.error("Excel export failed: %s", e)
            show_error_dialog(self, "Export Error", f"Failed to export to Excel:\n{e}")

    # --- Summary ---

    def _show_summary_dialog(self) -> None:
        """Show expense summary dialog."""
        if not self._expenses:
            show_error_dialog(self, "No Data", "No expenses to summarize.")
            return

        dialog = SummaryDialog(self._expenses, self)
        dialog.exec()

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
