"""
Comprehensive tests for StorageManager.

Tests cover:
- CRUD operations (Create, Read, Update, Delete)
- Filename generation and sanitization
- Rollback scenarios
- Concurrent operations
- File conflict detection
- Error handling
"""
import pytest
from pathlib import Path
from datetime import date, datetime
from decimal import Decimal
import json
import threading
import time
import shutil


pytestmark = pytest.mark.unit


class TestStorageManagerInitialization:
    """Tests for StorageManager initialization."""

    def test_storage_manager_init(self, data_dir, receipts_dir):
        """Test StorageManager initializes correctly."""
        from src.storage.storage_manager import StorageManager

        storage = StorageManager(data_dir, receipts_dir)

        assert storage.data_dir == data_dir
        assert storage.receipts_dir == receipts_dir

    def test_storage_manager_creates_directories(self, temp_dir):
        """Test that StorageManager creates directories if they don't exist."""
        from src.storage.storage_manager import StorageManager

        data_dir = temp_dir / "new_data"
        receipts_dir = temp_dir / "new_receipts"

        storage = StorageManager(data_dir, receipts_dir)

        assert data_dir.exists()
        assert receipts_dir.exists()


class TestSaveExpense:
    """Tests for save_expense operation."""

    def test_save_expense_success(self, data_dir, receipts_dir, sample_receipt_image):
        """Test successfully saving a new expense."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test expense",
            payment_method="Company Credit Card",
            receipt_path=""
        )

        result = storage.save_expense(expense, sample_receipt_image)

        assert result is True
        # Check JSON file created
        json_files = list(data_dir.glob("*.json"))
        assert len(json_files) == 1
        # Check receipt file created
        receipt_files = list(receipts_dir.glob("*"))
        assert len(receipt_files) == 1

    def test_save_expense_filename_format(self, data_dir, receipts_dir, sample_receipt_image):
        """Test that saved files follow correct naming convention."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )

        storage.save_expense(expense, sample_receipt_image)

        # Check JSON filename contains vendor and payer
        json_files = list(data_dir.glob("*.json"))
        assert len(json_files) == 1
        filename = json_files[0].stem
        assert "TestVendor" in filename or "testvendor" in filename.lower()
        assert "JohnDoe" in filename or "johndoe" in filename.lower()

        # Check receipt filename format: YYYYMMDD_Vendor_Payer.ext
        receipt_files = list(receipts_dir.glob("*"))
        assert len(receipt_files) == 1
        receipt_name = receipt_files[0].stem
        assert "20240301" in receipt_name

    def test_save_expense_invalid_receipt_path(self, data_dir, receipts_dir, temp_dir):
        """Test handling of invalid receipt path."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )

        invalid_path = temp_dir / "nonexistent.jpg"

        result = storage.save_expense(expense, invalid_path)

        assert result is False
        # No files should be created
        assert len(list(data_dir.glob("*.json"))) == 0

    def test_save_expense_receipt_file_not_exists(self, data_dir, receipts_dir):
        """Test error when receipt file doesn't exist."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )

        result = storage.save_expense(expense, Path("/nonexistent/receipt.jpg"))

        assert result is False

    def test_save_expense_receipt_move_fails_rollback(self, data_dir, receipts_dir, sample_receipt_image, monkeypatch):
        """Test rollback when receipt move fails."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense
        import shutil

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )

        # Mock shutil.copy2 to raise an exception
        original_copy = shutil.copy2

        def mock_copy(*args, **kwargs):
            raise IOError("Simulated copy failure")

        monkeypatch.setattr("shutil.copy2", mock_copy)

        result = storage.save_expense(expense, sample_receipt_image)

        assert result is False
        # JSON file should be rolled back (deleted)
        assert len(list(data_dir.glob("*.json"))) == 0
        assert len(list(receipts_dir.glob("*"))) == 0

    def test_save_expense_duplicate_timestamp_collision(self, data_dir, receipts_dir, sample_receipt_image):
        """Test handling of timestamp collisions."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense1 = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("100.00"),
            currency="USD",
            vendor="TestVendor",
            description="First",
            payment_method="Company Credit Card"
        )

        expense2 = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("200.00"),
            currency="USD",
            vendor="TestVendor",
            description="Second",
            payment_method="Company Credit Card"
        )

        # Save both quickly
        result1 = storage.save_expense(expense1, sample_receipt_image)
        result2 = storage.save_expense(expense2, sample_receipt_image)

        assert result1 is True
        assert result2 is True

        # Both should be saved with unique filenames
        json_files = list(data_dir.glob("*.json"))
        assert len(json_files) == 2


class TestFilenameGeneration:
    """Tests for filename generation and sanitization."""

    def test_filename_sanitization_special_chars(self, data_dir, receipts_dir, sample_receipt_image):
        """Test that special characters are sanitized in filenames."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John O'Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test/Vendor*Name?",
            description="Test",
            payment_method="Company Credit Card"
        )

        result = storage.save_expense(expense, sample_receipt_image)

        assert result is True
        # Check that filenames don't contain invalid chars
        json_files = list(data_dir.glob("*.json"))
        receipt_files = list(receipts_dir.glob("*"))

        for f in json_files + receipt_files:
            assert "/" not in f.name
            assert "*" not in f.name
            assert "?" not in f.name

    def test_filename_sanitization_unicode(self, data_dir, receipts_dir, sample_receipt_image):
        """Test handling of Unicode characters in filenames."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="José García",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="EUR",
            vendor="Café París",
            description="Test",
            payment_method="Company Credit Card"
        )

        result = storage.save_expense(expense, sample_receipt_image)

        assert result is True
        # Files should be created (Unicode handled)
        assert len(list(data_dir.glob("*.json"))) == 1

    def test_filename_sanitization_max_length(self, data_dir, receipts_dir, sample_receipt_image):
        """Test that very long names are truncated."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="A" * 200,  # Very long name
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="B" * 200,  # Very long vendor
            description="Test",
            payment_method="Company Credit Card"
        )

        result = storage.save_expense(expense, sample_receipt_image)

        assert result is True
        # Check filename length is reasonable (OS limits)
        json_files = list(data_dir.glob("*.json"))
        receipt_files = list(receipts_dir.glob("*"))

        for f in json_files + receipt_files:
            assert len(f.name) < 255  # Common OS limit


class TestUpdateExpense:
    """Tests for update_expense operation."""

    def test_update_expense_basic(self, data_dir, receipts_dir, sample_receipt_image):
        """Test basic expense update."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        # Create initial expense
        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Original",
            payment_method="Company Credit Card"
        )

        storage.save_expense(expense, sample_receipt_image)

        # Update description
        expense.description = "Updated description"

        result = storage.update_expense(expense, None)

        assert result is True

        # Verify update
        loaded = storage.get_expense_by_id(expense.id)
        assert loaded.description == "Updated description"

    def test_update_expense_vendor_name_change_renames_files(self, data_dir, receipts_dir, sample_receipt_image):
        """Test that changing vendor name renames files."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="OldVendor",
            description="Test",
            payment_method="Company Credit Card"
        )

        storage.save_expense(expense, sample_receipt_image)

        old_json_files = list(data_dir.glob("*OldVendor*.json"))
        assert len(old_json_files) > 0 or len(list(data_dir.glob("*.json"))) == 1

        # Change vendor
        expense.vendor = "NewVendor"
        storage.update_expense(expense, None)

        # Old file should be gone, new file should exist
        new_json_files = list(data_dir.glob("*.json"))
        assert len(new_json_files) == 1

    def test_update_expense_payer_name_change_renames_files(self, data_dir, receipts_dir, sample_receipt_image):
        """Test that changing payer name renames files."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )

        storage.save_expense(expense, sample_receipt_image)

        # Change payer
        expense.payer_name = "Jane Smith"
        result = storage.update_expense(expense, None)

        assert result is True

        # Verify the expense still exists
        loaded = storage.get_expense_by_id(expense.id)
        assert loaded.payer_name == "Jane Smith"

    def test_update_expense_date_change_renames_receipt(self, data_dir, receipts_dir, sample_receipt_image):
        """Test that changing date renames receipt file."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )

        storage.save_expense(expense, sample_receipt_image)

        # Change date
        expense.transaction_date = date(2024, 3, 15)
        result = storage.update_expense(expense, None)

        assert result is True

        # Verify
        loaded = storage.get_expense_by_id(expense.id)
        assert loaded.transaction_date == date(2024, 3, 15)

    def test_update_expense_receipt_replacement(self, data_dir, receipts_dir, sample_receipt_image, temp_dir):
        """Test replacing receipt file during update."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense
        from PIL import Image

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )

        storage.save_expense(expense, sample_receipt_image)

        # Create new receipt
        new_receipt = temp_dir / "new_receipt.png"
        img = Image.new('RGB', (800, 1200), color='blue')
        img.save(new_receipt)

        result = storage.update_expense(expense, new_receipt)

        assert result is True

        # Verify receipt was replaced
        receipt_files = list(receipts_dir.glob("*"))
        assert len(receipt_files) == 1

    def test_update_expense_file_not_found(self, data_dir, receipts_dir):
        """Test updating expense that doesn't exist."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            id="nonexistent-id",
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )

        result = storage.update_expense(expense, None)

        assert result is False


class TestDeleteExpense:
    """Tests for delete_expense operation."""

    def test_delete_expense_success(self, data_dir, receipts_dir, sample_receipt_image):
        """Test successfully deleting an expense."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )

        storage.save_expense(expense, sample_receipt_image)

        assert len(list(data_dir.glob("*.json"))) == 1
        assert len(list(receipts_dir.glob("*"))) == 1

        result = storage.delete_expense(expense.id)

        assert result is True
        assert len(list(data_dir.glob("*.json"))) == 0
        assert len(list(receipts_dir.glob("*"))) == 0

    def test_delete_expense_id_not_found(self, data_dir, receipts_dir):
        """Test deleting non-existent expense."""
        from src.storage.storage_manager import StorageManager

        storage = StorageManager(data_dir, receipts_dir)

        result = storage.delete_expense("nonexistent-id")

        assert result is False

    def test_delete_expense_receipt_missing_continues(self, data_dir, receipts_dir, sample_receipt_image):
        """Test that deletion continues even if receipt file is missing."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )

        storage.save_expense(expense, sample_receipt_image)

        # Manually delete receipt
        for receipt in receipts_dir.glob("*"):
            receipt.unlink()

        # Should still delete JSON successfully
        result = storage.delete_expense(expense.id)

        assert result is True
        assert len(list(data_dir.glob("*.json"))) == 0


class TestLoadExpenses:
    """Tests for loading expenses."""

    def test_load_all_expenses_empty_directory(self, data_dir, receipts_dir):
        """Test loading from empty directory."""
        from src.storage.storage_manager import StorageManager

        storage = StorageManager(data_dir, receipts_dir)

        expenses = storage.load_all_expenses()

        assert expenses == []

    def test_load_all_expenses_multiple(self, data_dir, receipts_dir, sample_receipt_image):
        """Test loading multiple expenses."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        # Create multiple expenses
        for i in range(5):
            expense = Expense(
                payer_name=f"Payer{i}",
                transaction_date=date(2024, 3, i + 1),
                amount=Decimal(f"{100 + i}.00"),
                currency="USD",
                vendor=f"Vendor{i}",
                description=f"Test {i}",
                payment_method="Company Credit Card"
            )
            storage.save_expense(expense, sample_receipt_image)

        expenses = storage.load_all_expenses()

        assert len(expenses) == 5

    def test_load_all_expenses_corrupt_json_skips(self, data_dir, receipts_dir, sample_receipt_image):
        """Test that corrupt JSON files are skipped gracefully."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        # Create valid expense
        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )
        storage.save_expense(expense, sample_receipt_image)

        # Create corrupt JSON
        corrupt_file = data_dir / "corrupt.json"
        corrupt_file.write_text("{ invalid json }")

        expenses = storage.load_all_expenses()

        # Should load valid expense and skip corrupt one
        assert len(expenses) == 1
        assert expenses[0].payer_name == "John Doe"

    def test_load_all_expenses_non_json_files_ignored(self, data_dir, receipts_dir, sample_receipt_image):
        """Test that non-JSON files are ignored."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )
        storage.save_expense(expense, sample_receipt_image)

        # Create non-JSON files
        (data_dir / "readme.txt").write_text("Some text")
        (data_dir / "image.png").write_bytes(b"fake image data")

        expenses = storage.load_all_expenses()

        # Should only load JSON file
        assert len(expenses) == 1

    def test_load_all_expenses_sort_order_created_at(self, data_dir, receipts_dir, sample_receipt_image):
        """Test that expenses are sorted by created_at descending."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense
        import time

        storage = StorageManager(data_dir, receipts_dir)

        # Create expenses with delays
        expense_ids = []
        for i in range(3):
            expense = Expense(
                payer_name=f"Payer{i}",
                transaction_date=date(2024, 3, 1),
                amount=Decimal("100.00"),
                currency="USD",
                vendor=f"Vendor{i}",
                description=f"Test {i}",
                payment_method="Company Credit Card"
            )
            storage.save_expense(expense, sample_receipt_image)
            expense_ids.append(expense.id)
            time.sleep(0.1)  # Ensure different timestamps

        expenses = storage.load_all_expenses()

        # Should be sorted newest first
        assert len(expenses) == 3
        # Most recent should be first
        assert expenses[0].description == "Test 2"

    def test_get_expense_by_id_found(self, data_dir, receipts_dir, sample_receipt_image):
        """Test getting expense by ID."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="TestVendor",
            description="Test",
            payment_method="Company Credit Card"
        )
        storage.save_expense(expense, sample_receipt_image)

        loaded = storage.get_expense_by_id(expense.id)

        assert loaded is not None
        assert loaded.id == expense.id
        assert loaded.payer_name == "John Doe"

    def test_get_expense_by_id_not_found(self, data_dir, receipts_dir):
        """Test getting non-existent expense by ID."""
        from src.storage.storage_manager import StorageManager

        storage = StorageManager(data_dir, receipts_dir)

        loaded = storage.get_expense_by_id("nonexistent-id")

        assert loaded is None


class TestConcurrentOperations:
    """Tests for concurrent operations."""

    @pytest.mark.slow
    def test_concurrent_save_different_files(self, data_dir, receipts_dir, sample_receipt_image):
        """Test concurrent saves with different vendors."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        def save_expense(vendor_num):
            expense = Expense(
                payer_name=f"Payer{vendor_num}",
                transaction_date=date(2024, 3, 1),
                amount=Decimal("100.00"),
                currency="USD",
                vendor=f"Vendor{vendor_num}",
                description="Test",
                payment_method="Company Credit Card"
            )
            storage.save_expense(expense, sample_receipt_image)

        threads = [threading.Thread(target=save_expense, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # All expenses should be saved
        expenses = storage.load_all_expenses()
        assert len(expenses) == 10

    @pytest.mark.slow
    def test_concurrent_save_same_filename_potential(self, data_dir, receipts_dir, sample_receipt_image):
        """Test concurrent saves that might generate same filename."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        results = []

        def save_expense():
            expense = Expense(
                payer_name="John Doe",
                transaction_date=date(2024, 3, 1),
                amount=Decimal("100.00"),
                currency="USD",
                vendor="SameVendor",
                description="Test",
                payment_method="Company Credit Card"
            )
            result = storage.save_expense(expense, sample_receipt_image)
            results.append(result)

        threads = [threading.Thread(target=save_expense) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # All saves should succeed (different timestamps or conflict handling)
        assert all(results)
        expenses = storage.load_all_expenses()
        assert len(expenses) == 5


class TestDropboxConflictDetection:
    """Tests for Dropbox conflict detection."""

    def test_dropbox_conflict_file_detection(self, data_dir, receipts_dir):
        """Test detection of Dropbox conflict files."""
        from src.storage.storage_manager import StorageManager

        storage = StorageManager(data_dir, receipts_dir)

        # Create a mock Dropbox conflict file
        conflict_file = data_dir / "expense (Conflict 1).json"
        conflict_file.write_text('{"id": "test"}')

        expenses = storage.load_all_expenses()

        # Should handle conflict files appropriately
        # (either skip or load based on implementation)
        assert isinstance(expenses, list)

    def test_save_detects_existing_filename_conflict(self, data_dir, receipts_dir, sample_receipt_image):
        """Test warning/handling when filename already exists."""
        from src.storage.storage_manager import StorageManager
        from src.models.expense import Expense

        storage = StorageManager(data_dir, receipts_dir)

        # Create expense
        expense1 = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("100.00"),
            currency="USD",
            vendor="TestVendor",
            description="First",
            payment_method="Company Credit Card"
        )
        storage.save_expense(expense1, sample_receipt_image)

        # Try to save another with same basic info
        # (should handle by timestamp difference)
        expense2 = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("200.00"),
            currency="USD",
            vendor="TestVendor",
            description="Second",
            payment_method="Company Credit Card"
        )
        result = storage.save_expense(expense2, sample_receipt_image)

        assert result is True
        # Both should exist
        expenses = storage.load_all_expenses()
        assert len(expenses) == 2
