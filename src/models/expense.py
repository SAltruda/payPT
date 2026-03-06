"""Expense model with validation and JSON serialization helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Mapping
from uuid import uuid4

from .payment_method import PaymentMethod


_CENT = Decimal("0.01")


@dataclass
class Expense:
    """Represents a single expense entry."""

    id: str = field(default_factory=lambda: str(uuid4()))
    payer_name: str = ""
    transaction_date: date | None = None
    amount: Decimal | None = None
    currency: str = ""
    vendor: str = ""
    description: str = ""
    payment_method: str = ""
    receipt_path: str = ""
    created_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self) -> None:
        if isinstance(self.id, str):
            self.id = self.id.strip() or str(uuid4())
        else:
            self.id = str(self.id)

        if isinstance(self.payment_method, PaymentMethod):
            self.payment_method = self.payment_method.value
        elif self.payment_method is None:
            self.payment_method = ""
        else:
            self.payment_method = str(self.payment_method).strip()

        if isinstance(self.transaction_date, datetime):
            self.transaction_date = self.transaction_date.date()

        if self.amount is not None:
            self.amount = self._normalize_amount(self.amount)

        if not isinstance(self.created_at, datetime):
            self.created_at = self._parse_datetime(self.created_at) or datetime.now()

    def validate(self) -> tuple[bool, str]:
        """Validate the expense data according to business rules."""
        if not self.payer_name.strip():
            return False, "Payer name is required."

        if self.transaction_date is None:
            return False, "Transaction date is required."

        if self.amount is None:
            return False, "Amount is required."

        if self.amount <= Decimal("0"):
            return False, "Amount must be greater than zero."

        if not self.currency.strip():
            return False, "Currency is required."

        if not self.vendor.strip():
            return False, "Vendor is required."

        if not self.description.strip():
            return False, "Description is required."

        if len(self.description) > 50:
            return False, "Description must be 50 characters or fewer."

        if self.payment_method not in self._valid_payment_methods():
            return False, "Payment method is invalid."

        if not self.receipt_path.strip():
            return False, "Receipt path is required."

        return True, ""

    def to_json(self) -> dict[str, Any]:
        """Serialize the model into a JSON-ready dictionary."""
        return {
            "id": self.id,
            "payer_name": self.payer_name,
            "transaction_date": self.transaction_date.isoformat()
            if self.transaction_date
            else None,
            "amount": str(self._normalize_amount(self.amount)) if self.amount is not None else None,
            "currency": self.currency,
            "vendor": self.vendor,
            "description": self.description,
            "payment_method": self.payment_method,
            "receipt_path": self.receipt_path,
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_json(cls, data: Mapping[str, Any]) -> Expense:
        """Build an Expense from a JSON dictionary."""
        if not isinstance(data, Mapping):
            data = {}

        payment_method = data.get("payment_method", "")
        if isinstance(payment_method, PaymentMethod):
            payment_method = payment_method.value
        elif payment_method is None:
            payment_method = ""
        else:
            payment_method = str(payment_method)

        return cls(
            id=str(data.get("id") or str(uuid4())),
            payer_name=str(data.get("payer_name") or ""),
            transaction_date=cls._parse_date(data.get("transaction_date")),
            amount=cls._parse_amount(data.get("amount")),
            currency=str(data.get("currency") or ""),
            vendor=str(data.get("vendor") or ""),
            description=str(data.get("description") or ""),
            payment_method=payment_method,
            receipt_path=str(data.get("receipt_path") or ""),
            created_at=cls._parse_datetime(data.get("created_at")) or datetime.now(),
        )

    @staticmethod
    def _normalize_amount(value: Any) -> Decimal:
        decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
        return decimal_value.quantize(_CENT, rounding=ROUND_HALF_UP)

    @staticmethod
    def _parse_amount(value: Any) -> Decimal | None:
        if value in (None, ""):
            return None
        try:
            return Expense._normalize_amount(value)
        except (InvalidOperation, ValueError, TypeError):
            return None

    @staticmethod
    def _parse_date(value: Any) -> date | None:
        if value in (None, ""):
            return None
        if isinstance(value, date) and not isinstance(value, datetime):
            return value
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, str):
            try:
                return date.fromisoformat(value)
            except ValueError:
                return None
        return None

    @staticmethod
    def _parse_datetime(value: Any) -> datetime | None:
        if value in (None, ""):
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            try:
                return datetime.fromisoformat(value)
            except ValueError:
                return None
        return None

    @staticmethod
    def _valid_payment_methods() -> set[str]:
        return {method.value for method in PaymentMethod}

