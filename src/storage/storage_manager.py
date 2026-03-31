from __future__ import annotations

import json
import logging
import os
import re
import shutil
import tempfile
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from src.config.config_manager import ConfigManager
from src.models.expense import Expense

logger = logging.getLogger(__name__)


def sanitize_filename(text: str) -> str:
    """Remove special chars, replace spaces with hyphens, lowercase, truncate."""
    text = text.strip()
    text = text.lower()
    text = text.replace(" ", "-")
    text = re.sub(r"[^a-z0-9_\-]", "", text)
    text = re.sub(r"-{2,}", "-", text)
    text = text.strip("-")
    text = text[:50]
    return text


def generate_json_filename(expense: Expense, data_dir: Path) -> str:
    """Generate unique JSON filename: {timestamp}_{vendor}_{payer}.json"""
    timestamp = expense.created_at.replace(":", "").replace("-", "")
    vendor = sanitize_filename(expense.vendor)
    payer = sanitize_filename(expense.payer_name)
    base = f"{timestamp}_{vendor}_{payer}"
    candidate = f"{base}.json"
    counter = 2
    while (data_dir / candidate).exists():
        candidate = f"{base}_{counter}.json"
        counter += 1
    return candidate


def generate_receipt_filename(expense: Expense, extension: str, receipts_dir: Path) -> str:
    """Generate unique receipt filename: YYYY-MM-DD_[Vendor]_[Payer].ext"""
    date = expense.transaction_date
    vendor = sanitize_filename(expense.vendor)
    payer = sanitize_filename(expense.payer_name)
    ext = extension.lstrip(".")
    base = f"{date}_{vendor}_{payer}"
    candidate = f"{base}.{ext}"
    counter = 2
    while (receipts_dir / candidate).exists():
        candidate = f"{base}_{counter}.{ext}"
        counter += 1
    return candidate


class StorageManager:
    def __init__(self, config: ConfigManager) -> None:
        self.config = config
        self.config.ensure_dirs()

    def _data_dir(self) -> Path:
        return self.config.get_data_dir()

    def _receipts_dir(self) -> Path:
        return self.config.get_receipts_dir()

    def _validate_path(self, path: Path, base_dir: Path) -> bool:
        """Ensure path stays within base_dir (no directory traversal)."""
        try:
            resolved = path.resolve()
            base_resolved = base_dir.resolve()
            return str(resolved).startswith(str(base_resolved))
        except (OSError, ValueError):
            return False

    def _write_json_atomic(self, destination: Path, data: dict) -> None:
        """Write JSON via a temp file, then replace the destination."""
        fd, temp_name = tempfile.mkstemp(
            dir=destination.parent,
            prefix=f".{destination.stem}_",
            suffix=".tmp",
            text=True,
        )
        temp_path = Path(temp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            os.replace(temp_path, destination)
        except Exception:
            if temp_path.exists():
                temp_path.unlink()
            raise

    def save_expense(self, expense: Expense, receipt_source: Path) -> Expense:
        """Save expense JSON and copy receipt. Receipt-first write order."""
        data_dir = self._data_dir()
        receipts_dir = self._receipts_dir()

        # Generate filenames
        ext = receipt_source.suffix
        receipt_name = generate_receipt_filename(expense, ext, receipts_dir)
        json_name = generate_json_filename(expense, data_dir)

        receipt_dest = receipts_dir / receipt_name
        json_dest = data_dir / json_name

        # Validate paths
        if not self._validate_path(receipt_dest, receipts_dir):
            raise ValueError(f"Invalid receipt path: {receipt_dest}")
        if not self._validate_path(json_dest, data_dir):
            raise ValueError(f"Invalid JSON path: {json_dest}")

        # Write receipt first (crash-safe order)
        shutil.copy2(receipt_source, receipt_dest)
        logger.info("Receipt saved: %s", receipt_name)

        try:
            # Update expense with filenames and write JSON
            expense.receipt_filename = receipt_name
            expense.json_filename = json_name
            self._write_json_atomic(json_dest, expense.to_dict())
            logger.info("Expense saved: %s", json_name)
        except Exception:
            if receipt_dest.exists():
                receipt_dest.unlink()
            raise

        return expense

    def load_all(self) -> list[Expense]:
        """Load all expenses from data/ directory. Skip corrupt files."""
        data_dir = self._data_dir()
        expenses = []
        if not data_dir.exists():
            return expenses

        for json_file in sorted(data_dir.glob("*.json")):
            try:
                expense = Expense.from_json_file(json_file)
                expenses.append(expense)
            except (json.JSONDecodeError, KeyError, ValueError) as e:
                logger.warning("Skipping corrupt file %s: %s", json_file.name, e)

        # Sort by transaction date descending (newest first)
        expenses.sort(key=lambda e: e.transaction_date, reverse=True)
        logger.info("Loaded %d expenses", len(expenses))
        return expenses

    def update_expense(
        self,
        old_expense: Expense,
        new_expense: Expense,
        new_receipt: Path | None = None,
    ) -> Expense:
        """Update expense. Rename files if key fields changed."""
        data_dir = self._data_dir()
        receipts_dir = self._receipts_dir()

        new_expense.updated_at = datetime.now().isoformat(timespec="seconds")

        key_fields_changed = (
            old_expense.transaction_date != new_expense.transaction_date
            or old_expense.vendor != new_expense.vendor
            or old_expense.payer_name != new_expense.payer_name
        )

        old_json_path = data_dir / old_expense.json_filename
        old_receipt_path = receipts_dir / old_expense.receipt_filename
        old_json_name = old_expense.json_filename
        old_receipt_name = old_expense.receipt_filename
        receipt_renamed = False
        copied_new_receipt = False

        if new_receipt is not None:
            # Copy the replacement receipt first so a later failure keeps the original intact.
            ext = new_receipt.suffix
            receipt_name = generate_receipt_filename(new_expense, ext, receipts_dir)
            receipt_dest = receipts_dir / receipt_name
            if not self._validate_path(receipt_dest, receipts_dir):
                raise ValueError(f"Invalid receipt path: {receipt_dest}")
            shutil.copy2(new_receipt, receipt_dest)
            copied_new_receipt = True
            new_expense.receipt_filename = receipt_name
            logger.info("New receipt saved: %s", receipt_name)
        elif key_fields_changed:
            # Same receipt but key fields changed — rename receipt file
            ext = Path(old_expense.receipt_filename).suffix
            receipt_name = generate_receipt_filename(new_expense, ext, receipts_dir)
            receipt_dest = receipts_dir / receipt_name
            if not self._validate_path(receipt_dest, receipts_dir):
                raise ValueError(f"Invalid receipt path: {receipt_dest}")
            if old_receipt_path.exists():
                old_receipt_path.rename(receipt_dest)
                receipt_renamed = True
            new_expense.receipt_filename = receipt_name
            logger.info("Receipt renamed: %s → %s", old_expense.receipt_filename, receipt_name)
        else:
            new_expense.receipt_filename = old_expense.receipt_filename

        # Generate new JSON filename if key fields changed, else reuse
        if key_fields_changed:
            json_name = generate_json_filename(new_expense, data_dir)
        else:
            json_name = old_expense.json_filename

        new_expense.json_filename = json_name
        json_dest = data_dir / json_name
        if not self._validate_path(json_dest, data_dir):
            raise ValueError(f"Invalid JSON path: {json_dest}")

        try:
            self._write_json_atomic(json_dest, new_expense.to_dict())

            if key_fields_changed and old_json_path.exists() and old_json_name != json_name:
                old_json_path.unlink()

            if copied_new_receipt and old_receipt_path.exists() and old_receipt_name != new_expense.receipt_filename:
                old_receipt_path.unlink()
                logger.info("Deleted old receipt: %s", old_expense.receipt_filename)

            logger.info("Expense updated: %s", json_name)
        except Exception:
            if copied_new_receipt and receipt_dest.exists():
                receipt_dest.unlink()
            if receipt_renamed and receipt_dest.exists():
                receipt_dest.rename(old_receipt_path)
            raise

        return new_expense

    def delete_expense(self, expense: Expense) -> None:
        """Delete expense JSON and receipt files."""
        data_dir = self._data_dir()
        receipts_dir = self._receipts_dir()

        json_path = data_dir / expense.json_filename
        receipt_path = receipts_dir / expense.receipt_filename

        if json_path.exists():
            json_path.unlink()
            logger.info("Deleted JSON: %s", expense.json_filename)

        if receipt_path.exists():
            receipt_path.unlink()
            logger.info("Deleted receipt: %s", expense.receipt_filename)

    def check_duplicate(self, date: str, vendor: str, amount: Decimal) -> Expense | None:
        """Find an existing expense with the same date, vendor, and amount."""
        for expense in self.load_all():
            if (
                expense.transaction_date == date
                and expense.vendor.lower() == vendor.lower()
                and expense.amount == amount
            ):
                return expense
        return None

    def detect_conflicts(self) -> list[str]:
        """Find Dropbox 'conflicted copy' files in data/ directory."""
        data_dir = self._data_dir()
        conflicts = []
        if not data_dir.exists():
            return conflicts
        for f in data_dir.iterdir():
            if "conflicted copy" in f.name.lower():
                conflicts.append(f.name)
        return conflicts
