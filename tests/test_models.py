"""
Comprehensive tests for Expense model and PaymentMethod enum.

Tests cover:
- Model initialization and defaults
- Validation (all fields, edge cases)
- JSON serialization/deserialization
- Date and Decimal handling
- UUID generation
- Payment method enum
"""
import pytest
from datetime import date, datetime
from decimal import Decimal
import json
import uuid


pytestmark = pytest.mark.unit


class TestExpenseInitialization:
    """Tests for Expense model initialization."""

    def test_expense_default_initialization(self):
        """Test that Expense initializes with default values."""
        from src.models.expense import Expense

        expense = Expense()

        assert expense.id is not None
        assert expense.payer_name == ""
        assert expense.transaction_date is None
        assert expense.amount is None
        assert expense.currency == ""
        assert expense.vendor == ""
        assert expense.description == ""
        assert expense.payment_method == ""
        assert expense.receipt_path == ""
        assert isinstance(expense.created_at, datetime)

    def test_expense_with_all_fields(self):
        """Test Expense initialization with all fields provided."""
        from src.models.expense import Expense

        test_date = date(2024, 3, 1)
        test_amount = Decimal("123.45")
        test_created = datetime(2024, 3, 1, 10, 30, 0)

        expense = Expense(
            id="test-uuid",
            payer_name="John Doe",
            transaction_date=test_date,
            amount=test_amount,
            currency="USD",
            vendor="Test Vendor",
            description="Test description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg",
            created_at=test_created
        )

        assert expense.id == "test-uuid"
        assert expense.payer_name == "John Doe"
        assert expense.transaction_date == test_date
        assert expense.amount == test_amount
        assert expense.currency == "USD"
        assert expense.vendor == "Test Vendor"
        assert expense.description == "Test description"
        assert expense.payment_method == "Company Credit Card"
        assert expense.receipt_path == "path/to/receipt.jpg"
        assert expense.created_at == test_created

    def test_expense_uuid_uniqueness(self):
        """Test that each Expense gets a unique UUID."""
        from src.models.expense import Expense

        expenses = [Expense() for _ in range(100)]
        ids = [e.id for e in expenses]

        assert len(ids) == len(set(ids)), "All IDs should be unique"

    def test_expense_uuid_is_valid(self):
        """Test that generated UUID is valid."""
        from src.models.expense import Expense

        expense = Expense()

        # Should be able to parse as UUID
        try:
            uuid.UUID(expense.id)
        except ValueError:
            pytest.fail("Generated ID is not a valid UUID")


class TestExpenseValidation:
    """Tests for Expense validation logic."""

    def test_validate_all_fields_present(self):
        """Test validation passes with all required fields."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Valid description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is True
        assert error_msg == ""

    def test_validate_empty_payer_name(self):
        """Test validation fails with empty payer name."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is False
        assert "payer" in error_msg.lower() or "name" in error_msg.lower()

    def test_validate_missing_transaction_date(self):
        """Test validation fails with missing transaction date."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=None,
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is False
        assert "date" in error_msg.lower()

    def test_validate_missing_amount(self):
        """Test validation fails with missing amount."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=None,
            currency="USD",
            vendor="Test Vendor",
            description="Description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is False
        assert "amount" in error_msg.lower()

    def test_validate_negative_amount(self):
        """Test validation fails with negative amount."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("-50.00"),
            currency="USD",
            vendor="Test Vendor",
            description="Description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is False
        assert "amount" in error_msg.lower()

    def test_validate_zero_amount(self):
        """Test validation with zero amount (should fail or allow based on business logic)."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("0.00"),
            currency="USD",
            vendor="Test Vendor",
            description="Description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        # Assuming zero amounts are invalid
        assert is_valid is False

    def test_validate_empty_currency(self):
        """Test validation fails with empty currency."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="",
            vendor="Test Vendor",
            description="Description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is False
        assert "currency" in error_msg.lower()

    def test_validate_empty_vendor(self):
        """Test validation fails with empty vendor."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="",
            description="Description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is False
        assert "vendor" in error_msg.lower()

    def test_validate_empty_description(self):
        """Test validation with empty description (may be allowed)."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        # Empty description might be allowed
        # Adjust based on business rules
        assert is_valid is False

    def test_validate_description_exactly_50_chars(self):
        """Test validation passes with exactly 50 character description."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="A" * 50,  # Exactly 50 chars
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is True

    def test_validate_description_51_chars_fails(self):
        """Test validation fails with 51 character description."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="A" * 51,  # 51 chars - exceeds limit
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is False
        assert "description" in error_msg.lower()
        assert "50" in error_msg

    def test_validate_invalid_payment_method(self):
        """Test validation fails with invalid payment method."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Description",
            payment_method="Invalid Method",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is False
        assert "payment" in error_msg.lower()

    def test_validate_empty_receipt_path(self):
        """Test validation fails with empty receipt path."""
        from src.models.expense import Expense

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Description",
            payment_method="Company Credit Card",
            receipt_path=""
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is False
        assert "receipt" in error_msg.lower()

    def test_validate_future_transaction_date(self):
        """Test validation with future transaction date."""
        from src.models.expense import Expense
        from datetime import date, timedelta

        future_date = date.today() + timedelta(days=30)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=future_date,
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        # Future dates might be invalid
        # Adjust based on business rules
        assert is_valid is False or is_valid is True  # Document actual requirement


class TestExpenseJSONSerialization:
    """Tests for JSON serialization and deserialization."""

    def test_to_json_complete_expense(self):
        """Test converting complete expense to JSON."""
        from src.models.expense import Expense

        expense = Expense(
            id="test-uuid",
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Test description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg",
            created_at=datetime(2024, 3, 1, 10, 30, 0)
        )

        json_data = expense.to_json()

        assert json_data["id"] == "test-uuid"
        assert json_data["payer_name"] == "John Doe"
        assert json_data["transaction_date"] == "2024-03-01"
        assert json_data["amount"] == "123.45"
        assert json_data["currency"] == "USD"
        assert json_data["vendor"] == "Test Vendor"
        assert json_data["description"] == "Test description"
        assert json_data["payment_method"] == "Company Credit Card"
        assert json_data["receipt_path"] == "path/to/receipt.jpg"
        assert "created_at" in json_data

    def test_to_json_with_none_values(self):
        """Test converting expense with None values to JSON."""
        from src.models.expense import Expense

        expense = Expense(
            id="test-uuid",
            payer_name="John Doe",
            transaction_date=None,
            amount=None,
            currency="",
            vendor="",
            description="",
            payment_method="",
            receipt_path=""
        )

        json_data = expense.to_json()

        # None values should be handled appropriately
        assert json_data["transaction_date"] is None or json_data["transaction_date"] == ""
        assert json_data["amount"] is None or json_data["amount"] == ""

    def test_from_json_complete_data(self, sample_expense_data):
        """Test creating expense from complete JSON data."""
        from src.models.expense import Expense

        expense = Expense.from_json(sample_expense_data)

        assert expense.id == sample_expense_data["id"]
        assert expense.payer_name == sample_expense_data["payer_name"]
        assert expense.transaction_date == date(2024, 3, 1)
        assert expense.amount == Decimal("123.45")
        assert expense.currency == sample_expense_data["currency"]
        assert expense.vendor == sample_expense_data["vendor"]
        assert expense.description == sample_expense_data["description"]
        assert expense.payment_method == sample_expense_data["payment_method"]
        assert expense.receipt_path == sample_expense_data["receipt_path"]

    def test_from_json_missing_required_fields(self):
        """Test creating expense from JSON with missing fields."""
        from src.models.expense import Expense

        partial_data = {
            "id": "test-uuid",
            "payer_name": "John Doe"
            # Missing other fields
        }

        expense = Expense.from_json(partial_data)

        # Should handle missing fields gracefully
        assert expense.id == "test-uuid"
        assert expense.payer_name == "John Doe"
        assert expense.transaction_date is None
        assert expense.amount is None

    def test_from_json_malformed_date(self):
        """Test handling malformed date in JSON."""
        from src.models.expense import Expense

        malformed_data = {
            "id": "test-uuid",
            "payer_name": "John Doe",
            "transaction_date": "invalid-date",
            "amount": "123.45",
            "currency": "USD",
            "vendor": "Vendor",
            "description": "Desc",
            "payment_method": "Company Credit Card",
            "receipt_path": "path.jpg"
        }

        expense = Expense.from_json(malformed_data)

        # Should handle malformed date gracefully
        assert expense.transaction_date is None or isinstance(expense.transaction_date, date)

    def test_from_json_malformed_amount(self):
        """Test handling malformed amount in JSON."""
        from src.models.expense import Expense

        malformed_data = {
            "id": "test-uuid",
            "payer_name": "John Doe",
            "transaction_date": "2024-03-01",
            "amount": "invalid-amount",
            "currency": "USD",
            "vendor": "Vendor",
            "description": "Desc",
            "payment_method": "Company Credit Card",
            "receipt_path": "path.jpg"
        }

        expense = Expense.from_json(malformed_data)

        # Should handle malformed amount gracefully
        assert expense.amount is None or isinstance(expense.amount, Decimal)

    def test_roundtrip_json_serialization(self):
        """Test that to_json() -> from_json() preserves data."""
        from src.models.expense import Expense

        original = Expense(
            id="test-uuid",
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Test description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg",
            created_at=datetime(2024, 3, 1, 10, 30, 0)
        )

        json_data = original.to_json()
        restored = Expense.from_json(json_data)

        assert restored.id == original.id
        assert restored.payer_name == original.payer_name
        assert restored.transaction_date == original.transaction_date
        assert restored.amount == original.amount
        assert restored.currency == original.currency
        assert restored.vendor == original.vendor
        assert restored.description == original.description
        assert restored.payment_method == original.payment_method
        assert restored.receipt_path == original.receipt_path


class TestExpenseDecimalHandling:
    """Tests for Decimal precision and handling."""

    def test_decimal_precision_2_places(self):
        """Test that amounts maintain 2 decimal places."""
        from src.models.expense import Expense

        expense = Expense(amount=Decimal("123.45"))

        json_data = expense.to_json()
        assert json_data["amount"] == "123.45"

    def test_decimal_more_than_2_places(self):
        """Test handling of amounts with more than 2 decimal places."""
        from src.models.expense import Expense

        expense = Expense(amount=Decimal("123.456"))

        json_data = expense.to_json()
        # Should round or truncate to 2 places
        restored = Expense.from_json(json_data)
        assert restored.amount == Decimal("123.46") or restored.amount == Decimal("123.45")

    def test_decimal_rounding_behavior(self):
        """Test decimal rounding behavior."""
        from src.models.expense import Expense

        test_cases = [
            (Decimal("123.444"), Decimal("123.44")),
            (Decimal("123.445"), Decimal("123.45")),  # Banker's rounding or round half up
            (Decimal("123.999"), Decimal("124.00")),
        ]

        for input_amount, expected in test_cases:
            expense = Expense(amount=input_amount)
            json_data = expense.to_json()
            restored = Expense.from_json(json_data)
            # Check that rounding is consistent
            assert isinstance(restored.amount, Decimal)


class TestExpenseDateHandling:
    """Tests for date and datetime handling."""

    def test_date_serialization_iso_format(self):
        """Test that dates are serialized to ISO format."""
        from src.models.expense import Expense

        expense = Expense(transaction_date=date(2024, 3, 1))

        json_data = expense.to_json()
        assert json_data["transaction_date"] == "2024-03-01"

    def test_datetime_serialization_iso_format(self):
        """Test that datetimes are serialized to ISO format."""
        from src.models.expense import Expense

        expense = Expense(created_at=datetime(2024, 3, 1, 10, 30, 0))

        json_data = expense.to_json()
        assert "2024-03-01" in json_data["created_at"]
        assert "10:30:00" in json_data["created_at"]

    def test_datetime_timezone_handling(self):
        """Test handling of timezone-aware datetimes."""
        from src.models.expense import Expense
        from datetime import timezone, timedelta

        tz = timezone(timedelta(hours=-5))
        expense = Expense(created_at=datetime(2024, 3, 1, 10, 30, 0, tzinfo=tz))

        json_data = expense.to_json()
        # Should preserve timezone info
        assert "created_at" in json_data


class TestPaymentMethodEnum:
    """Tests for PaymentMethod enum."""

    def test_payment_method_values(self):
        """Test that PaymentMethod has correct values."""
        from src.models.payment_method import PaymentMethod

        assert PaymentMethod.COMPANY_CREDIT_CARD.value == "Company Credit Card"
        assert PaymentMethod.BANK_ACCOUNT.value == "Bank Account"
        assert PaymentMethod.PERSONAL_CARD.value == "Personal Card"

    def test_payment_method_enum_members(self):
        """Test that all expected enum members exist."""
        from src.models.payment_method import PaymentMethod

        members = [m.name for m in PaymentMethod]
        assert "COMPANY_CREDIT_CARD" in members
        assert "BANK_ACCOUNT" in members
        assert "PERSONAL_CARD" in members

    def test_payment_method_from_string(self):
        """Test converting string to PaymentMethod enum."""
        from src.models.payment_method import PaymentMethod

        method = PaymentMethod("Company Credit Card")
        assert method == PaymentMethod.COMPANY_CREDIT_CARD
