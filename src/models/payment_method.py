"""Payment method enum for expense records."""

from enum import Enum


class PaymentMethod(str, Enum):
    """Supported payment methods for an expense."""

    COMPANY_CREDIT_CARD = "Company Credit Card"
    BANK_ACCOUNT = "Bank Account"
    PERSONAL_CARD = "Personal Card"

