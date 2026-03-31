from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

from src.models.expense import Expense, OCRResult, PaymentMethod


class TestPaymentMethod:
    def test_has_exactly_three_members(self):
        assert len(PaymentMethod) == 3

    def test_values(self):
        assert PaymentMethod.COMPANY_CREDIT_CARD.value == "Company Credit Card"
        assert PaymentMethod.BANK_ACCOUNT.value == "Bank Account"
        assert PaymentMethod.PERSONAL_CARD.value == "Personal Card"

    def test_is_string_enum(self):
        assert isinstance(PaymentMethod.COMPANY_CREDIT_CARD, str)


class TestOCRResult:
    def test_defaults_to_none_fields(self):
        result = OCRResult()
        assert result.date is None
        assert result.amount is None
        assert result.currency is None
        assert result.vendor is None
        assert result.raw_text == ""
        assert result.confidence == 0.0
        assert result.page_count == 1

    def test_with_values(self):
        result = OCRResult(
            date="2025-03-15",
            amount=Decimal("42.50"),
            currency="EUR",
            vendor="ACME Store",
            raw_text="some text",
            confidence=0.75,
            page_count=2,
        )
        assert result.date == "2025-03-15"
        assert result.amount == Decimal("42.50")
        assert result.page_count == 2


class TestExpense:
    def _make_expense(self, **overrides) -> Expense:
        defaults = {
            "id": "test-uuid-1234",
            "payer_name": "John Smith",
            "transaction_date": "2025-03-15",
            "amount": Decimal("42.50"),
            "currency": "EUR",
            "vendor": "Office Supplies Co",
            "description": "Printer paper",
            "payment_method": PaymentMethod.COMPANY_CREDIT_CARD,
            "receipt_filename": "2025-03-15_office-supplies-co_john-smith.jpg",
            "json_filename": "20250315T143000_office-supplies-co_john-smith.json",
            "created_at": "2025-03-15T14:30:00",
            "updated_at": "2025-03-15T14:30:00",
        }
        defaults.update(overrides)
        return Expense(**defaults)

    def test_to_dict_keys(self):
        expense = self._make_expense()
        d = expense.to_dict()
        expected_keys = {
            "id", "payer_name", "transaction_date", "amount", "currency",
            "vendor", "description", "payment_method", "category",
            "receipt_filename", "json_filename", "created_at", "updated_at",
        }
        assert set(d.keys()) == expected_keys

    def test_to_dict_serializes_decimal_as_string(self):
        expense = self._make_expense(amount=Decimal("1234.56"))
        d = expense.to_dict()
        assert d["amount"] == "1234.56"
        assert isinstance(d["amount"], str)

    def test_to_dict_serializes_enum_as_value(self):
        expense = self._make_expense(payment_method=PaymentMethod.BANK_ACCOUNT)
        d = expense.to_dict()
        assert d["payment_method"] == "Bank Account"

    def test_from_dict_round_trip(self):
        original = self._make_expense()
        d = original.to_dict()
        restored = Expense.from_dict(d)
        assert restored.id == original.id
        assert restored.payer_name == original.payer_name
        assert restored.transaction_date == original.transaction_date
        assert restored.amount == original.amount
        assert restored.currency == original.currency
        assert restored.vendor == original.vendor
        assert restored.description == original.description
        assert restored.payment_method == original.payment_method
        assert restored.receipt_filename == original.receipt_filename
        assert restored.created_at == original.created_at
        assert restored.updated_at == original.updated_at

    def test_decimal_precision_preserved(self):
        original = self._make_expense(amount=Decimal("0.10"))
        restored = Expense.from_dict(original.to_dict())
        assert restored.amount == Decimal("0.10")
        assert str(restored.amount) == "0.10"

    def test_from_json_file(self, tmp_path: Path):
        expense = self._make_expense()
        file_path = tmp_path / "test.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(expense.to_dict(), f)

        loaded = Expense.from_json_file(file_path)
        assert loaded.id == expense.id
        assert loaded.amount == expense.amount
        assert loaded.json_filename == "test.json"

    def test_default_id_is_uuid(self):
        e1 = Expense()
        e2 = Expense()
        assert e1.id != e2.id
        assert len(e1.id) == 36  # UUID4 string length

    def test_default_timestamps_are_set(self):
        expense = Expense()
        assert expense.created_at != ""
        assert expense.updated_at != ""
