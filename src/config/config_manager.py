"""Configuration manager for PayPT."""

from __future__ import annotations

import json
import os
import tempfile
import threading
from pathlib import Path
from typing import Any


class ConfigManager:
    """Load, validate, and persist runtime configuration."""

    DEFAULT_CONFIG: dict[str, Any] = {
        "data_directory": "./data",
        "receipts_directory": "./receipts",
    }

    def __init__(self, config_path: str | Path = "config.json") -> None:
        self.config_path = Path(config_path)
        self._lock = threading.RLock()
        self._config: dict[str, Any] = {}

        if self.config_path.exists() and self.config_path.is_dir():
            raise IsADirectoryError(f"Config path points to a directory: {self.config_path}")

        self._load_config()
        self._ensure_directories_exist()

    def _load_config(self) -> None:
        """Load config from disk and merge with defaults."""
        with self._lock:
            if not self.config_path.exists():
                self._config = dict(self.DEFAULT_CONFIG)
                self.save_config()
                return

            try:
                raw_text = self.config_path.read_text(encoding="utf-8")
                loaded = json.loads(raw_text)
                if not isinstance(loaded, dict):
                    loaded = {}
            except (json.JSONDecodeError, OSError, UnicodeDecodeError):
                loaded = {}

            self._config = dict(self.DEFAULT_CONFIG)
            self._config.update(loaded)

            # Rewrite invalid/partial files into a normalized valid config.
            if loaded != self._config:
                self.save_config()

    def _ensure_directories_exist(self) -> None:
        """Create configured directories if they do not exist."""
        data_dir = self.get_data_dir()
        receipts_dir = self.get_receipts_dir()
        data_dir.mkdir(parents=True, exist_ok=True)
        receipts_dir.mkdir(parents=True, exist_ok=True)

    def get_data_dir(self) -> Path:
        """Return the configured data directory."""
        with self._lock:
            return Path(self._config["data_directory"])

    def get_receipts_dir(self) -> Path:
        """Return the configured receipts directory."""
        with self._lock:
            return Path(self._config["receipts_directory"])

    def set_directories(self, data_directory: str | Path, receipts_directory: str | Path) -> None:
        """Update data and receipts directories and ensure they exist."""
        with self._lock:
            self._config["data_directory"] = str(Path(data_directory))
            self._config["receipts_directory"] = str(Path(receipts_directory))
            self._ensure_directories_exist()

    def get(self, key: str, default: Any = None) -> Any:
        """Return a configuration value with an optional default."""
        with self._lock:
            return self._config.get(key, default)

    def save_config(self) -> None:
        """Persist configuration to disk using an atomic replace."""
        with self._lock:
            parent_dir = self.config_path.parent
            if parent_dir and not parent_dir.exists():
                parent_dir.mkdir(parents=True, exist_ok=True)

            fd, temp_file = tempfile.mkstemp(
                prefix=f"{self.config_path.name}.",
                suffix=".tmp",
                dir=str(parent_dir) if str(parent_dir) else None,
            )
            temp_path = Path(temp_file)

            try:
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    json.dump(self._config, handle, indent=2, ensure_ascii=False)
                    handle.write("\n")
                os.replace(temp_path, self.config_path)
            finally:
                if temp_path.exists():
                    temp_path.unlink(missing_ok=True)
