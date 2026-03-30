from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from pathlib import Path


class PaymentMethod(str, Enum):
    COMPANY_CREDIT_CARD = "Company Credit Card"
    BANK_ACCOUNT = "Bank Account"
    PERSONAL_CARD = "Personal Card"


@dataclass
class OCRResult:
    date: str | None = None
    amount: Decimal | None = None
    currency: str | None = None
    vendor: str | None = None
    raw_text: str = ""
    confidence: float = 0.0
    page_count: int = 1


@dataclass
class Expense:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    payer_name: str = ""
    transaction_date: str = ""
    amount: Decimal = Decimal("0.00")
    currency: str = ""
    vendor: str = ""
    description: str = ""
    payment_method: PaymentMethod = PaymentMethod.COMPANY_CREDIT_CARD
    category: str = ""
    receipt_filename: str = ""
    json_filename: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "payer_name": self.payer_name,
            "transaction_date": self.transaction_date,
            "amount": str(self.amount),
            "currency": self.currency,
            "vendor": self.vendor,
            "description": self.description,
            "payment_method": self.payment_method.value,
            "category": self.category,
            "receipt_filename": self.receipt_filename,
            "json_filename": self.json_filename,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Expense:
        return cls(
            id=data["id"],
            payer_name=data["payer_name"],
            transaction_date=data["transaction_date"],
            amount=Decimal(data["amount"]),
            currency=data["currency"],
            vendor=data["vendor"],
            description=data["description"],
            payment_method=PaymentMethod(data["payment_method"]),
            category=data.get("category", ""),  # Backward compatible
            receipt_filename=data["receipt_filename"],
            json_filename=data.get("json_filename", ""),
            created_at=data["created_at"],
            updated_at=data["updated_at"],
        )

    @classmethod
    def from_json_file(cls, path: Path) -> Expense:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        expense = cls.from_dict(data)
        expense.json_filename = path.name
        return expense
