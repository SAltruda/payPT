from __future__ import annotations

from pathlib import Path

from src.config.config_manager import ConfigManager


class TestConfigManager:
    def _make_config(self, tmp_path: Path) -> ConfigManager:
        """Create a ConfigManager that uses tmp_path instead of system dirs."""
        config = ConfigManager()
        config._config_dir = tmp_path / "config"
        config._config_path = config._config_dir / "config.json"
        return config

    def test_is_first_launch_when_no_config(self, tmp_path: Path):
        config = self._make_config(tmp_path)
        assert config.is_first_launch() is True

    def test_is_not_first_launch_after_save(self, tmp_path: Path):
        config = self._make_config(tmp_path)
        config.save("/some/dropbox/path")
        assert config.is_first_launch() is False

    def test_save_creates_config_dir(self, tmp_path: Path):
        config = self._make_config(tmp_path)
        config.save("/some/path")
        assert config._config_dir.exists()

    def test_save_creates_config_file(self, tmp_path: Path):
        config = self._make_config(tmp_path)
        config.save("/some/path")
        assert config._config_path.exists()

    def test_load_returns_saved_values(self, tmp_path: Path):
        config = self._make_config(tmp_path)
        config.save("/my/dropbox")
        data = config.load()
        assert data["dropbox_path"] == "/my/dropbox"
        assert "version" in data

    def test_load_returns_defaults_when_no_config(self, tmp_path: Path):
        config = self._make_config(tmp_path)
        data = config.load()
        assert data["dropbox_path"] == ""
        assert "version" in data

    def test_load_returns_defaults_on_corrupt_file(self, tmp_path: Path):
        config = self._make_config(tmp_path)
        config._config_dir.mkdir(parents=True)
        config._config_path.write_text("not json{{{")
        data = config.load()
        assert data["dropbox_path"] == ""

    def test_get_dropbox_path(self, tmp_path: Path):
        config = self._make_config(tmp_path)
        config.save("/my/dropbox")
        assert config.get_dropbox_path() == Path("/my/dropbox")

    def test_get_dropbox_path_returns_none_when_unset(self, tmp_path: Path):
        config = self._make_config(tmp_path)
        assert config.get_dropbox_path() is None

    def test_get_data_dir(self, tmp_path: Path):
        config = self._make_config(tmp_path)
        config.save("/my/dropbox")
        assert config.get_data_dir() == Path("/my/dropbox/data")

    def test_get_receipts_dir(self, tmp_path: Path):
        config = self._make_config(tmp_path)
        config.save("/my/dropbox")
        assert config.get_receipts_dir() == Path("/my/dropbox/receipts")

    def test_ensure_dirs_creates_directories(self, tmp_path: Path):
        dropbox_path = tmp_path / "dropbox"
        config = self._make_config(tmp_path)
        config.save(str(dropbox_path))
        config.ensure_dirs()
        assert (dropbox_path / "data").is_dir()
        assert (dropbox_path / "receipts").is_dir()

    def test_platform_detection_returns_path(self):
        path = ConfigManager._get_config_dir()
        assert isinstance(path, Path)
        assert str(path) != ""

    def test_validate_storage_path_accepts_writable_directory(self, tmp_path: Path):
        valid, reason = ConfigManager.validate_storage_path(tmp_path)
        assert valid is True
        assert reason == ""
        assert (tmp_path / "data").is_dir()
        assert (tmp_path / "receipts").is_dir()

    def test_validate_storage_path_rejects_missing_directory(self, tmp_path: Path):
        valid, reason = ConfigManager.validate_storage_path(tmp_path / "missing")
        assert valid is False
        assert "does not exist" in reason
