from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

APP_NAME = "PayPT"
APP_VERSION = "1.0.0"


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
            return {"dropbox_path": "", "version": APP_VERSION}
        try:
            with open(self._config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            logger.info("Config loaded from %s", self._config_path)
            return data
        except (json.JSONDecodeError, OSError) as e:
            logger.error("Failed to load config: %s", e)
            return {"dropbox_path": "", "version": APP_VERSION}

    def save(self, dropbox_path: str) -> None:
        self._config_dir.mkdir(parents=True, exist_ok=True)
        data = {"dropbox_path": str(dropbox_path), "version": APP_VERSION}
        with open(self._config_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        logger.info("Config saved to %s", self._config_path)

    def get_dropbox_path(self) -> Path:
        config = self.load()
        return Path(config.get("dropbox_path", ""))

    def get_data_dir(self) -> Path:
        return self.get_dropbox_path() / "data"

    def get_receipts_dir(self) -> Path:
        return self.get_dropbox_path() / "receipts"

    def ensure_dirs(self) -> None:
        self.get_data_dir().mkdir(parents=True, exist_ok=True)
        self.get_receipts_dir().mkdir(parents=True, exist_ok=True)
        logger.info("Ensured data/ and receipts/ directories exist")
