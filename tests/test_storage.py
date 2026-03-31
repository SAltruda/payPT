from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import pytest

from src.config.config_manager import ConfigManager
from src.models.expense import Expense, PaymentMethod
from src.storage.storage_manager import (
    StorageManager,
    generate_json_filename,
    generate_receipt_filename,
    sanitize_filename,
)

# --- Fixtures ---

@pytest.fixture
def dropbox_dir(tmp_path: Path) -> Path:
    d = tmp_path / "dropbox"
    d.mkdir()
    return d


@pytest.fixture
def config(tmp_path: Path, dropbox_dir: Path) -> ConfigManager:
    c = ConfigManager()
    c._config_dir = tmp_path / "config"
    c._config_path = c._config_dir / "config.json"
    c.save(str(dropbox_dir))
    return c


@pytest.fixture
def storage(config: ConfigManager) -> StorageManager:
    return StorageManager(config)


@pytest.fixture
def sample_receipt(tmp_path: Path) -> Path:
    receipt = tmp_path / "receipt.jpg"
    receipt.write_bytes(b"fake image data")
    return receipt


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
        "receipt_filename": "",
        "json_filename": "",
        "created_at": "2025-03-15T14:30:00",
        "updated_at": "2025-03-15T14:30:00",
    }
    defaults.update(overrides)
    return Expense(**defaults)


# --- sanitize_filename tests ---

class TestSanitizeFilename:
    def test_spaces_to_hyphens(self):
        assert sanitize_filename("hello world") == "hello-world"

    def test_special_chars_removed(self):
        assert sanitize_filename("café & résumé!") == "caf-rsum"

    def test_truncation(self):
        result = sanitize_filename("a" * 100)
        assert len(result) <= 50

    def test_empty_string(self):
        assert sanitize_filename("") == ""

    def test_multiple_hyphens_collapsed(self):
        assert sanitize_filename("hello---world") == "hello-world"

    def test_leading_trailing_hyphens_stripped(self):
        assert sanitize_filename(" -hello- ") == "hello"

    def test_lowercase(self):
        assert sanitize_filename("HELLO World") == "hello-world"


# --- Filename generation tests ---

class TestGenerateFilenames:
    def test_json_filename_format(self, tmp_path: Path):
        expense = make_expense()
        name = generate_json_filename(expense, tmp_path)
        assert name.endswith(".json")
        assert "office-supplies-co" in name
        assert "john-smith" in name

    def test_receipt_filename_format(self, tmp_path: Path):
        expense = make_expense()
        name = generate_receipt_filename(expense, ".jpg", tmp_path)
        assert name.endswith(".jpg")
        assert "2025-03-15" in name
        assert "office-supplies-co" in name
        assert "john-smith" in name

    def test_json_collision_handling(self, tmp_path: Path):
        expense = make_expense()
        name1 = generate_json_filename(expense, tmp_path)
        (tmp_path / name1).touch()
        name2 = generate_json_filename(expense, tmp_path)
        assert name1 != name2
        assert "_2" in name2

    def test_receipt_collision_handling(self, tmp_path: Path):
        expense = make_expense()
        name1 = generate_receipt_filename(expense, ".jpg", tmp_path)
        (tmp_path / name1).touch()
        name2 = generate_receipt_filename(expense, ".jpg", tmp_path)
        assert name1 != name2
        assert "_2" in name2

    def test_receipt_preserves_extension(self, tmp_path: Path):
        expense = make_expense()
        assert generate_receipt_filename(expense, ".png", tmp_path).endswith(".png")
        assert generate_receipt_filename(expense, ".pdf", tmp_path).endswith(".pdf")


# --- StorageManager tests ---

class TestStorageManagerSave:
    def test_save_creates_both_files(self, storage: StorageManager, sample_receipt: Path):
        expense = make_expense()
        saved = storage.save_expense(expense, sample_receipt)

        json_path = storage._data_dir() / saved.json_filename
        receipt_path = storage._receipts_dir() / saved.receipt_filename
        assert json_path.exists()
        assert receipt_path.exists()

    def test_save_json_content_matches(self, storage: StorageManager, sample_receipt: Path):
        expense = make_expense()
        saved = storage.save_expense(expense, sample_receipt)

        json_path = storage._data_dir() / saved.json_filename
        with open(json_path) as f:
            data = json.load(f)
        assert data["id"] == "test-uuid-1234"
        assert data["amount"] == "42.50"
        assert data["vendor"] == "Office Supplies Co"

    def test_save_receipt_content_preserved(self, storage: StorageManager, sample_receipt: Path):
        expense = make_expense()
        saved = storage.save_expense(expense, sample_receipt)

        receipt_path = storage._receipts_dir() / saved.receipt_filename
        assert receipt_path.read_bytes() == b"fake image data"

    def test_save_rolls_back_receipt_when_json_write_fails(
        self,
        storage: StorageManager,
        sample_receipt: Path,
    ):
        expense = make_expense()

        with patch("src.storage.storage_manager.json.dump", side_effect=OSError("disk full")):
            with pytest.raises(OSError, match="disk full"):
                storage.save_expense(expense, sample_receipt)

        assert list(storage._data_dir().glob("*.json")) == []
        assert list(storage._receipts_dir().iterdir()) == []


class TestStorageManagerLoad:
    def test_load_all_returns_saved(self, storage: StorageManager, sample_receipt: Path):
        e1 = make_expense(id="id-1", transaction_date="2025-03-10", vendor="A")
        e2 = make_expense(id="id-2", transaction_date="2025-03-15", vendor="B")
        storage.save_expense(e1, sample_receipt)
        storage.save_expense(e2, sample_receipt)

        loaded = storage.load_all()
        assert len(loaded) == 2
        # Sorted by date descending
        assert loaded[0].transaction_date == "2025-03-15"
        assert loaded[1].transaction_date == "2025-03-10"

    def test_load_all_skips_corrupt_json(self, storage: StorageManager, sample_receipt: Path):
        expense = make_expense()
        storage.save_expense(expense, sample_receipt)

        # Create a corrupt JSON file
        corrupt = storage._data_dir() / "corrupt.json"
        corrupt.write_text("not json{{{")

        loaded = storage.load_all()
        assert len(loaded) == 1

    def test_load_all_empty_directory(self, storage: StorageManager):
        loaded = storage.load_all()
        assert loaded == []


class TestStorageManagerUpdate:
    def test_update_without_key_field_change(self, storage: StorageManager, sample_receipt: Path):
        expense = make_expense()
        saved = storage.save_expense(expense, sample_receipt)

        updated = Expense.from_dict(saved.to_dict())
        updated.description = "New description"
        storage.update_expense(saved, updated)

        loaded = storage.load_all()
        assert len(loaded) == 1
        assert loaded[0].description == "New description"

    def test_update_with_vendor_change_renames_files(self, storage: StorageManager, sample_receipt: Path):
        expense = make_expense()
        saved = storage.save_expense(expense, sample_receipt)

        old_json = saved.json_filename
        old_receipt = saved.receipt_filename

        updated = Expense.from_dict(saved.to_dict())
        updated.vendor = "New Vendor"
        result = storage.update_expense(saved, updated)

        # Old files should be gone
        assert not (storage._data_dir() / old_json).exists()
        assert not (storage._receipts_dir() / old_receipt).exists()
        # New files should exist
        assert (storage._data_dir() / result.json_filename).exists()
        assert (storage._receipts_dir() / result.receipt_filename).exists()
        assert "new-vendor" in result.receipt_filename

    def test_update_with_new_receipt(self, storage: StorageManager, sample_receipt: Path, tmp_path: Path):
        expense = make_expense()
        saved = storage.save_expense(expense, sample_receipt)

        old_receipt = saved.receipt_filename

        new_receipt = tmp_path / "new_receipt.png"
        new_receipt.write_bytes(b"new image data")

        updated = Expense.from_dict(saved.to_dict())
        result = storage.update_expense(saved, updated, new_receipt=new_receipt)

        # Old receipt gone
        assert not (storage._receipts_dir() / old_receipt).exists()
        # New receipt exists with correct extension
        assert result.receipt_filename.endswith(".png")
        assert (storage._receipts_dir() / result.receipt_filename).read_bytes() == b"new image data"

    def test_update_renamed_receipt_rolls_back_when_json_write_fails(
        self,
        storage: StorageManager,
        sample_receipt: Path,
    ):
        expense = make_expense()
        saved = storage.save_expense(expense, sample_receipt)

        old_json = saved.json_filename
        old_receipt = saved.receipt_filename

        updated = Expense.from_dict(saved.to_dict())
        updated.vendor = "New Vendor"

        with patch("src.storage.storage_manager.json.dump", side_effect=OSError("disk full")):
            with pytest.raises(OSError, match="disk full"):
                storage.update_expense(saved, updated)

        assert (storage._data_dir() / old_json).exists()
        assert (storage._receipts_dir() / old_receipt).exists()
        assert not any("new-vendor" in path.name for path in storage._data_dir().glob("*.json"))
        assert not any("new-vendor" in path.name for path in storage._receipts_dir().iterdir())

    def test_update_new_receipt_rolls_back_when_json_write_fails(
        self,
        storage: StorageManager,
        sample_receipt: Path,
        tmp_path: Path,
    ):
        expense = make_expense()
        saved = storage.save_expense(expense, sample_receipt)

        old_json = saved.json_filename
        old_receipt = saved.receipt_filename

        new_receipt = tmp_path / "new_receipt.png"
        new_receipt.write_bytes(b"new image data")

        updated = Expense.from_dict(saved.to_dict())

        with patch("src.storage.storage_manager.json.dump", side_effect=OSError("disk full")):
            with pytest.raises(OSError, match="disk full"):
                storage.update_expense(saved, updated, new_receipt=new_receipt)

        assert (storage._data_dir() / old_json).exists()
        assert (storage._receipts_dir() / old_receipt).exists()
        assert list(storage._receipts_dir().glob("*.png")) == []


class TestStorageManagerDelete:
    def test_delete_removes_both_files(self, storage: StorageManager, sample_receipt: Path):
        expense = make_expense()
        saved = storage.save_expense(expense, sample_receipt)

        storage.delete_expense(saved)

        assert not (storage._data_dir() / saved.json_filename).exists()
        assert not (storage._receipts_dir() / saved.receipt_filename).exists()

    def test_delete_missing_files_no_crash(self, storage: StorageManager):
        expense = make_expense(json_filename="nonexistent.json", receipt_filename="nonexistent.jpg")
        storage.delete_expense(expense)  # Should not raise


class TestStorageManagerDuplicateDetection:
    def test_check_duplicate_finds_match(self, storage: StorageManager, sample_receipt: Path):
        expense = make_expense()
        storage.save_expense(expense, sample_receipt)

        result = storage.check_duplicate("2025-03-15", "Office Supplies Co", Decimal("42.50"))
        assert result is not None
        assert result.id == "test-uuid-1234"

    def test_check_duplicate_case_insensitive_vendor(self, storage: StorageManager, sample_receipt: Path):
        expense = make_expense()
        storage.save_expense(expense, sample_receipt)

        result = storage.check_duplicate("2025-03-15", "office supplies co", Decimal("42.50"))
        assert result is not None

    def test_check_duplicate_no_match(self, storage: StorageManager, sample_receipt: Path):
        expense = make_expense()
        storage.save_expense(expense, sample_receipt)

        result = storage.check_duplicate("2025-03-16", "Other Vendor", Decimal("99.99"))
        assert result is None


class TestStorageManagerConflicts:
    def test_detect_conflicts_finds_conflict_files(self, storage: StorageManager):
        data_dir = storage._data_dir()
        (data_dir / "expense (John's conflicted copy 2025-03-15).json").touch()
        (data_dir / "normal.json").touch()

        conflicts = storage.detect_conflicts()
        assert len(conflicts) == 1
        assert "conflicted copy" in conflicts[0].lower()

    def test_detect_conflicts_empty_when_none(self, storage: StorageManager):
        assert storage.detect_conflicts() == []


class TestStorageManagerPathValidation:
    def test_rejects_path_traversal(self, storage: StorageManager, sample_receipt: Path):
        expense = make_expense(vendor="../../../etc")
        # The sanitize function should strip the path traversal
        saved = storage.save_expense(expense, sample_receipt)
        # Verify the file is within the receipts dir
        receipt_path = storage._receipts_dir() / saved.receipt_filename
        assert str(receipt_path.resolve()).startswith(str(storage._receipts_dir().resolve()))
