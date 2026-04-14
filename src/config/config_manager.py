from __future__ import annotations

import json
import logging
import sys
import tempfile
from pathlib import Path

from src.version import APP_NAME, APP_VERSION

logger = logging.getLogger(__name__)


class ConfigManager:
    CONFIG_FILENAME = "config.json"

    def __init__(self) -> None:
        self._config_dir = self._get_config_dir()
        self._config_path = self._config_dir / self.CONFIG_FILENAME

    @staticmethod
    def _get_config_dir() -> Path:
        if sys.platform == "darwin":
            return Path.home() / "Library" / "Application Support" / APP_NAME
        elif sys.platform == "win32":
            appdata = Path.home() / "AppData" / "Roaming"
            return appdata / APP_NAME
        else:
            return Path.home() / ".config" / APP_NAME

    def is_first_launch(self) -> bool:
        return not self._config_path.exists()

    def load(self) -> dict:
        if not self._config_path.exists():
            return {"dropbox_path": "", "dark_mode": False, "version": APP_VERSION}
        try:
            with open(self._config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            logger.info("Config loaded from %s", self._config_path)
            # Ensure dark_mode key exists for backward compatibility
            if "dark_mode" not in data:
                data["dark_mode"] = False
            return data
        except (json.JSONDecodeError, OSError) as e:
            logger.error("Failed to load config: %s", e)
            return {"dropbox_path": "", "dark_mode": False, "version": APP_VERSION}

    def save(self, dropbox_path: str, dark_mode: bool | None = None) -> None:
        self._config_dir.mkdir(parents=True, exist_ok=True)
        # Load existing config to preserve dark_mode if not specified
        existing = self.load() if self._config_path.exists() else {}
        data = {
            "dropbox_path": str(dropbox_path),
            "dark_mode": dark_mode if dark_mode is not None else existing.get("dark_mode", False),
            "version": APP_VERSION
        }
        with open(self._config_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        logger.info("Config saved to %s", self._config_path)

    def get_dropbox_path(self) -> Path | None:
        config = self.load()
        raw_path = str(config.get("dropbox_path", "")).strip()
        if not raw_path:
            return None
        return Path(raw_path).expanduser()

    def get_data_dir(self) -> Path:
        dropbox_path = self.get_dropbox_path()
        if dropbox_path is None:
            raise ValueError("Dropbox path is not configured")
        return dropbox_path / "data"

    def get_receipts_dir(self) -> Path:
        dropbox_path = self.get_dropbox_path()
        if dropbox_path is None:
            raise ValueError("Dropbox path is not configured")
        return dropbox_path / "receipts"

    def ensure_dirs(self) -> None:
        self.get_data_dir().mkdir(parents=True, exist_ok=True)
        self.get_receipts_dir().mkdir(parents=True, exist_ok=True)
        logger.info("Ensured data/ and receipts/ directories exist")

    def get_dark_mode(self) -> bool:
        """Get dark mode preference."""
        config = self.load()
        return config.get("dark_mode", False)

    def set_dark_mode(self, enabled: bool) -> None:
        """Set dark mode preference."""
        config = self.load()
        config["dark_mode"] = enabled
        dropbox_path = config.get("dropbox_path", "")
        self.save(dropbox_path, enabled)

    @staticmethod
    def validate_storage_path(path: str | Path | None) -> tuple[bool, str]:
        """Validate that the selected storage folder exists and is writable."""
        if path is None:
            return False, "No storage folder is configured."

        candidate = Path(path).expanduser()
        if str(candidate).strip() == "":
            return False, "No storage folder is configured."
        if not candidate.exists():
            return False, "The selected folder does not exist."
        if not candidate.is_dir():
            return False, "The selected path is not a folder."

        try:
            data_dir = candidate / "data"
            receipts_dir = candidate / "receipts"
            data_dir.mkdir(parents=True, exist_ok=True)
            receipts_dir.mkdir(parents=True, exist_ok=True)

            with tempfile.NamedTemporaryFile(dir=data_dir, prefix=".paypt_write_test_", delete=True):
                pass
        except OSError as exc:
            return False, f"PayPT cannot write to this folder: {exc}"

        return True, ""
