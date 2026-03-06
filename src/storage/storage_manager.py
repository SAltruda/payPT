"""File-based expense persistence for PayPT."""

from __future__ import annotations

import json
import logging
import os
import re
import tempfile
import threading
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any

import shutil

from src.models.expense import Expense


LOGGER = logging.getLogger(__name__)

_INVALID_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_WHITESPACE = re.compile(r"\s+")
_SEPARATORS = re.compile(r"[_-]{2,}")


class StorageManager:
    """Manage local file persistence for expenses and receipts."""

    def __init__(self, data_dir: str | Path, receipts_dir: str | Path) -> None:
        self.data_dir = Path(data_dir)
        self.receipts_dir = Path(receipts_dir)
        self._lock = threading.RLock()

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.receipts_dir.mkdir(parents=True, exist_ok=True)

    def save_expense(self, expense: Expense, receipt_path: Path | str) -> bool:
        """Create a new expense record and copy the receipt into storage."""
        with self._lock:
            source_receipt = Path(receipt_path)
            if not source_receipt.exists() or not source_receipt.is_file():
                return False

            receipt_target = self._build_receipt_path(
                expense, source_receipt.suffix, ensure_unique=True
            )
            json_target = self._build_json_path(expense, ensure_unique=True)
            self._detect_potential_dropbox_conflicts(
                self.data_dir, json_target.stem, ".json"
            )
            self._detect_potential_dropbox_conflicts(
                self.receipts_dir, receipt_target.stem, receipt_target.suffix
            )

            try:
                # Persist canonical receipt path before JSON write.
                expense.receipt_path = str(receipt_target)
                self._write_json_atomic(json_target, expense.to_json())
            except OSError:
                return False
            except (TypeError, ValueError):
                json_target.unlink(missing_ok=True)
                return False

            try:
                shutil.copy2(source_receipt, receipt_target)
                return True
            except OSError:
                # Roll back JSON if receipt copy fails.
                json_target.unlink(missing_ok=True)
                receipt_target.unlink(missing_ok=True)
                return False

    def update_expense(self, expense: Expense, new_receipt_path: Path | str | None = None) -> bool:
        """Update an existing expense, renaming files when naming fields change."""
        with self._lock:
            current_json = self._find_json_for_expense_id(expense.id)
            if current_json is None:
                return False

            current_expense = self._read_expense_file(current_json)
            if current_expense is None:
                return False

            original_receipt = self._resolve_receipt_path(current_expense.receipt_path)
            desired_json = self._build_json_path(
                expense,
                fixed_timestamp=self._extract_timestamp(current_json),
                ensure_unique=False,
            )

            receipt_source: Path | None = None
            receipt_ext = original_receipt.suffix if original_receipt.suffix else ".jpg"

            if new_receipt_path is not None:
                candidate = Path(new_receipt_path)
                if not candidate.exists() or not candidate.is_file():
                    return False
                receipt_source = candidate
                receipt_ext = candidate.suffix or receipt_ext

            desired_receipt = self._build_receipt_path(
                expense, receipt_ext, ensure_unique=False
            )

            # Keep original files for rollback.
            original_json_text = self._safe_read_text(current_json)
            old_receipt_backup: Path | None = None
            new_receipt_created = False

            try:
                if receipt_source is not None:
                    # Replace receipt with provided file.
                    if original_receipt.exists():
                        old_receipt_backup = self._unique_path(
                            self.receipts_dir / f"{original_receipt.name}.bak"
                        )
                        os.replace(original_receipt, old_receipt_backup)

                    desired_receipt = self._unique_path(desired_receipt)
                    shutil.copy2(receipt_source, desired_receipt)
                    new_receipt_created = True
                else:
                    # Rename existing receipt when naming fields changed.
                    if original_receipt.exists() and original_receipt != desired_receipt:
                        if desired_receipt.exists():
                            desired_receipt = self._unique_path(desired_receipt)
                        os.replace(original_receipt, desired_receipt)
                    elif not original_receipt.exists():
                        desired_receipt = original_receipt

                expense.receipt_path = str(desired_receipt)

                if desired_json != current_json:
                    desired_json = self._unique_path(desired_json)
                    os.replace(current_json, desired_json)
                else:
                    desired_json = current_json

                self._write_json_atomic(desired_json, expense.to_json())
            except OSError:
                self._rollback_update(
                    current_json=current_json,
                    desired_json=desired_json,
                    original_json_text=original_json_text,
                    original_receipt=original_receipt,
                    desired_receipt=desired_receipt,
                    old_receipt_backup=old_receipt_backup,
                    new_receipt_created=new_receipt_created,
                )
                return False
            except (TypeError, ValueError):
                self._rollback_update(
                    current_json=current_json,
                    desired_json=desired_json,
                    original_json_text=original_json_text,
                    original_receipt=original_receipt,
                    desired_receipt=desired_receipt,
                    old_receipt_backup=old_receipt_backup,
                    new_receipt_created=new_receipt_created,
                )
                return False

            if old_receipt_backup is not None:
                old_receipt_backup.unlink(missing_ok=True)
            return True

    def delete_expense(self, expense_id: str) -> bool:
        """Delete an expense JSON and its receipt file."""
        with self._lock:
            json_path = self._find_json_for_expense_id(expense_id)
            if json_path is None:
                return False

            expense = self._read_expense_file(json_path)
            if expense is not None and expense.receipt_path:
                receipt = self._resolve_receipt_path(expense.receipt_path)
                try:
                    receipt.unlink(missing_ok=True)
                except OSError:
                    # Continue deleting JSON even if receipt cannot be removed.
                    pass

            try:
                json_path.unlink(missing_ok=True)
                return True
            except OSError:
                return False

    def load_all_expenses(self) -> list[Expense]:
        """Load all valid expense JSON files sorted by created_at descending."""
        with self._lock:
            expenses: list[Expense] = []
            for json_file in sorted(self.data_dir.glob("*.json")):
                if self._is_dropbox_conflict_name(json_file.name):
                    LOGGER.warning("Potential Dropbox conflict file detected: %s", json_file)

                expense = self._read_expense_file(json_file)
                if expense is not None:
                    expenses.append(expense)

            expenses.sort(key=lambda item: item.created_at, reverse=True)
            return expenses

    def get_expense_by_id(self, expense_id: str) -> Expense | None:
        """Return one expense by ID or None."""
        with self._lock:
            json_path = self._find_json_for_expense_id(expense_id)
            if json_path is None:
                return None
            return self._read_expense_file(json_path)

    def _find_json_for_expense_id(self, expense_id: str) -> Path | None:
        expense_id = str(expense_id or "").strip()
        if not expense_id:
            return None

        for json_file in self.data_dir.glob("*.json"):
            payload = self._read_json_file(json_file)
            if payload is None:
                continue
            if str(payload.get("id", "")).strip() == expense_id:
                return json_file
        return None

    def _read_expense_file(self, path: Path) -> Expense | None:
        payload = self._read_json_file(path)
        if payload is None:
            return None
        try:
            return Expense.from_json(payload)
        except Exception:
            return None

    def _read_json_file(self, path: Path) -> dict[str, Any] | None:
        try:
            with path.open("r", encoding="utf-8") as handle:
                loaded = json.load(handle)
        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            return None

        if not isinstance(loaded, dict):
            return None
        return loaded

    def _write_json_atomic(self, path: Path, data: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(prefix=f"{path.name}.", suffix=".tmp", dir=str(path.parent))
        temp_path = Path(temp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(data, handle, indent=2, ensure_ascii=False)
                handle.write("\n")
            os.replace(temp_path, path)
        finally:
            temp_path.unlink(missing_ok=True)

    def _build_json_path(
        self,
        expense: Expense,
        fixed_timestamp: str | None = None,
        ensure_unique: bool = True,
    ) -> Path:
        timestamp = fixed_timestamp or self._timestamp_now()
        vendor = self._sanitize_filename_component(expense.vendor, fallback="vendor")
        payer = self._sanitize_filename_component(expense.payer_name, fallback="payer")
        stem = f"{timestamp}_{vendor}_{payer}"
        target = self.data_dir / f"{stem}.json"
        return self._unique_path(target) if ensure_unique else target

    def _build_receipt_path(
        self, expense: Expense, extension: str, ensure_unique: bool = True
    ) -> Path:
        date_value = expense.transaction_date.strftime("%Y%m%d") if expense.transaction_date else "unknown-date"
        vendor = self._sanitize_filename_component(expense.vendor, fallback="vendor")
        payer = self._sanitize_filename_component(expense.payer_name, fallback="payer")
        ext = extension if extension.startswith(".") else f".{extension}"
        ext = self._sanitize_extension(ext)
        stem = f"{date_value}_{vendor}_{payer}"
        max_stem = max(16, 255 - len(ext) - 1)
        if len(stem) > max_stem:
            stem = stem[:max_stem]
        target = self.receipts_dir / f"{stem}{ext}"
        return self._unique_path(target) if ensure_unique else target

    def _sanitize_filename_component(self, value: Any, fallback: str = "item", max_len: int = 80) -> str:
        raw = str(value or "").strip()
        if not raw:
            return fallback

        normalized = unicodedata.normalize("NFKD", raw)
        normalized = "".join(ch for ch in normalized if not unicodedata.combining(ch))
        normalized = _INVALID_FILENAME_CHARS.sub("", normalized)
        normalized = normalized.replace("'", "")
        normalized = _WHITESPACE.sub("", normalized)
        normalized = re.sub(r"[^0-9A-Za-z._-]", "", normalized)
        normalized = _SEPARATORS.sub("_", normalized).strip("._- ")

        if not normalized:
            return fallback
        if len(normalized) > max_len:
            normalized = normalized[:max_len]
        return normalized

    def _sanitize_extension(self, ext: str) -> str:
        cleaned = _INVALID_FILENAME_CHARS.sub("", ext.strip())
        if not cleaned.startswith("."):
            cleaned = f".{cleaned}"
        cleaned = cleaned.lower()
        if cleaned in (".", ""):
            return ".bin"
        if len(cleaned) > 10:
            return cleaned[:10]
        return cleaned

    def _unique_path(self, path: Path) -> Path:
        if not path.exists():
            return path
        counter = 1
        while True:
            candidate = path.with_name(f"{path.stem}_{counter}{path.suffix}")
            if not candidate.exists():
                return candidate
            counter += 1

    def _timestamp_now(self) -> str:
        return datetime.now().strftime("%Y%m%d%H%M%S%f")

    def _extract_timestamp(self, json_path: Path) -> str | None:
        stem = json_path.stem
        if "_" not in stem:
            return None
        first = stem.split("_", 1)[0]
        if first.isdigit():
            return first
        return None

    def _resolve_receipt_path(self, stored_path: str) -> Path:
        path = Path(stored_path)
        if path.is_absolute():
            return path
        # Support both absolute-like and relative serialized paths.
        if path.parts and path.parts[0] == self.receipts_dir.name:
            return self.receipts_dir / Path(*path.parts[1:])
        return self.receipts_dir / path.name

    def _safe_read_text(self, path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8")
        except OSError:
            return ""

    def _rollback_update(
        self,
        *,
        current_json: Path,
        desired_json: Path,
        original_json_text: str,
        original_receipt: Path,
        desired_receipt: Path,
        old_receipt_backup: Path | None,
        new_receipt_created: bool,
    ) -> None:
        try:
            if desired_json.exists() and desired_json != current_json and not current_json.exists():
                os.replace(desired_json, current_json)
        except OSError:
            pass

        if original_json_text:
            try:
                current_json.write_text(original_json_text, encoding="utf-8")
            except OSError:
                pass

        if new_receipt_created:
            desired_receipt.unlink(missing_ok=True)

        if old_receipt_backup is not None:
            try:
                if old_receipt_backup.exists():
                    if original_receipt.exists():
                        original_receipt.unlink(missing_ok=True)
                    os.replace(old_receipt_backup, original_receipt)
            except OSError:
                pass
        elif original_receipt != desired_receipt:
            try:
                if desired_receipt.exists() and not original_receipt.exists():
                    os.replace(desired_receipt, original_receipt)
            except OSError:
                pass

    def _detect_potential_dropbox_conflicts(self, directory: Path, stem: str, suffix: str) -> None:
        if self._is_dropbox_conflict_name(f"{stem}{suffix}"):
            LOGGER.warning("Potential Dropbox conflict naming pattern detected: %s%s", stem, suffix)
            return

        pattern = f"{stem}*{suffix}"
        for candidate in directory.glob(pattern):
            if self._is_dropbox_conflict_name(candidate.name):
                LOGGER.warning("Potential Dropbox conflict file detected: %s", candidate)
                return

    def _is_dropbox_conflict_name(self, filename: str) -> bool:
        lowered = filename.lower()
        return "conflict" in lowered or "conflicted copy" in lowered
