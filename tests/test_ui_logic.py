from __future__ import annotations

import os
from decimal import Decimal
from pathlib import Path

import pytest
from PyQt6.QtWidgets import QApplication

from src.config.config_manager import ConfigManager
from src.models.expense import Expense, OCRResult, PaymentMethod
from src.ocr.engine import OCREngine
from src.storage.storage_manager import StorageManager
from src.ui.expense_form import ExpenseForm
from src.ui.history_table import HistoryTable
from src.ui.main_window import MainWindow
from src.ui.summary_dialog import SummaryDialog

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture
def app() -> QApplication:
    existing = QApplication.instance()
    if existing is not None:
        return existing
    return QApplication([])


@pytest.fixture
def config(tmp_path: Path) -> ConfigManager:
    dropbox_dir = tmp_path / "dropbox"
    dropbox_dir.mkdir()

    config = ConfigManager()
    config._config_dir = tmp_path / "config"
    config._config_path = config._config_dir / "config.json"
    config.save(str(dropbox_dir))
    return config


@pytest.fixture
def storage(config: ConfigManager) -> StorageManager:
    return StorageManager(config)


def make_expense(**overrides) -> Expense:
    defaults = {
        "id": "test-uuid-1234",
        "payer_name": "John Smith",
        "transaction_date": "2025-03-15",
        "amount": Decimal("42.50"),
        "currency": "EUR",
        "vendor": "Office Supplies Co",
        "description": "Printer paper",
        "payment_method": PaymentMethod.COMPANY_CREDIT_CARD,
        "category": "Office Supplies",
        "receipt_filename": "2025-03-15_office-supplies-co_john-smith.jpg",
        "json_filename": "20250315T143000_office-supplies-co_john-smith.json",
        "created_at": "2025-03-15T14:30:00",
        "updated_at": "2025-03-15T14:30:00",
    }
    defaults.update(overrides)
    return Expense(**defaults)


def test_edit_request_switches_main_window_to_form(
    app: QApplication,
    config: ConfigManager,
    storage: StorageManager,
):
    window = MainWindow(config, storage, OCREngine())
    expense = make_expense()

    window._on_view_changed("history")
    assert window._stacked_widget.currentWidget() is window._history_table

    window._on_edit_requested(expense)

    assert window._stacked_widget.currentWidget() is window._new_expense_view
    assert window._new_expense_view._form._editing_expense.id == expense.id
    window.close()


def test_expense_form_ignores_stale_ocr_results(
    app: QApplication,
    storage: StorageManager,
):
    form = ExpenseForm(storage, OCREngine())
    current_request_id = 2
    form._ocr_request_id = current_request_id

    stale = OCRResult(vendor="Old Vendor", currency="USD", amount=Decimal("10.00"), date="2025-03-01")
    fresh = OCRResult(vendor="New Vendor", currency="EUR", amount=Decimal("42.50"), date="2025-03-15")

    form._on_ocr_complete(current_request_id - 1, stale)
    assert form._vendor_edit.text() == ""

    form._on_ocr_complete(current_request_id, fresh)
    assert form._vendor_edit.text() == "New Vendor"
    assert form._currency_edit.text() == "EUR"


def test_summary_dialog_flags_mixed_currency_totals(app: QApplication):
    expenses = [
        make_expense(currency="EUR", amount=Decimal("42.50")),
        make_expense(id="id-2", currency="USD", amount=Decimal("50.00"), vendor="Other Vendor"),
    ]

    dialog = SummaryDialog(expenses)

    assert "Mixed currencies" in dialog._total_label.text()
    assert "across 2 currencies" in dialog._count_label.text()
    dialog.close()


def test_history_export_preserves_decimal_as_string(
    app: QApplication,
    storage: StorageManager,
):
    table = HistoryTable(storage)
    table._expenses = [make_expense(amount=Decimal("42.50"))]

    export_data = table._prepare_export_data()

    assert export_data[0]["Amount"] == "42.50"
    assert isinstance(export_data[0]["Amount"], str)


def test_history_table_sorts_amounts_numerically(
    app: QApplication,
    storage: StorageManager,
):
    table = HistoryTable(storage)
    table._expenses = [
        make_expense(id="id-1", amount=Decimal("100.00"), vendor="Large"),
        make_expense(id="id-2", amount=Decimal("9.50"), vendor="Small"),
    ]
    table._display_expenses()

    table._table.sortItems(3)

    assert table._table.item(0, 2).text() == "Small"
    assert table._table.item(1, 2).text() == "Large"


def test_history_table_row_activation_emits_selected_expense(
    app: QApplication,
    storage: StorageManager,
):
    table = HistoryTable(storage)
    expense = make_expense(id="id-activation", vendor="Activated Vendor")
    table._expenses = [expense]
    table._display_expenses()

    emitted: list[Expense] = []
    table.edit_requested.connect(emitted.append)

    table._on_item_activated(table._table.item(0, 0))

    assert len(emitted) == 1
    assert emitted[0].id == "id-activation"
