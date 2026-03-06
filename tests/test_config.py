"""
Comprehensive tests for ConfigManager.

Tests cover:
- Config file creation and loading
- Directory management
- Error handling (invalid JSON, permissions, etc.)
- Edge cases (special characters, concurrent access, etc.)
"""
import pytest
import json
from pathlib import Path
import os
import tempfile
import threading
import time


pytestmark = pytest.mark.unit


class TestConfigManagerInitialization:
    """Tests for ConfigManager initialization."""

    def test_config_file_not_exists_creates_defaults(self, temp_dir, config_file):
        """Test that ConfigManager creates default config if file doesn't exist."""
        from src.config.config_manager import ConfigManager

        config = ConfigManager(config_file)

        assert config_file.exists()
        assert config.get_data_dir() == Path("./data")
        assert config.get_receipts_dir() == Path("./receipts")

    def test_config_loads_existing_file(self, temp_dir, config_file, valid_config_data):
        """Test that ConfigManager loads existing config correctly."""
        from src.config.config_manager import ConfigManager

        # Create config file with custom paths
        config_file.write_text(json.dumps(valid_config_data))

        config = ConfigManager(config_file)

        assert config.get_data_dir() == Path(valid_config_data["data_directory"])
        assert config.get_receipts_dir() == Path(valid_config_data["receipts_directory"])

    def test_config_creates_directories_on_init(self, temp_dir, config_file):
        """Test that ConfigManager creates data and receipts directories."""
        from src.config.config_manager import ConfigManager

        config = ConfigManager(config_file)
        data_dir = config.get_data_dir()
        receipts_dir = config.get_receipts_dir()

        assert data_dir.exists()
        assert data_dir.is_dir()
        assert receipts_dir.exists()
        assert receipts_dir.is_dir()


class TestConfigManagerInvalidJSON:
    """Tests for handling invalid or corrupt JSON files."""

    def test_config_invalid_json_handles_gracefully(self, temp_dir, config_file):
        """Test that invalid JSON is handled gracefully with defaults."""
        from src.config.config_manager import ConfigManager

        # Write invalid JSON
        config_file.write_text("{ invalid json }")

        config = ConfigManager(config_file)

        # Should fall back to defaults
        assert config.get_data_dir() == Path("./data")
        assert config.get_receipts_dir() == Path("./receipts")

    def test_config_empty_file_uses_defaults(self, temp_dir, config_file):
        """Test that empty config file uses defaults."""
        from src.config.config_manager import ConfigManager

        config_file.write_text("")

        config = ConfigManager(config_file)

        assert config.get_data_dir() == Path("./data")
        assert config.get_receipts_dir() == Path("./receipts")

    def test_config_missing_fields_uses_defaults(self, temp_dir, config_file):
        """Test that missing fields in config use defaults."""
        from src.config.config_manager import ConfigManager

        # Config with only data_directory
        partial_config = {"data_directory": "./custom_data"}
        config_file.write_text(json.dumps(partial_config))

        config = ConfigManager(config_file)

        assert config.get_data_dir() == Path("./custom_data")
        assert config.get_receipts_dir() == Path("./receipts")  # Default


class TestConfigManagerPathHandling:
    """Tests for path validation and handling."""

    def test_directory_paths_with_special_characters(self, temp_dir, config_file):
        """Test handling of paths with special characters."""
        from src.config.config_manager import ConfigManager

        special_path = temp_dir / "data with spaces & special-chars_123"
        config_data = {
            "data_directory": str(special_path),
            "receipts_directory": "./receipts"
        }
        config_file.write_text(json.dumps(config_data))

        config = ConfigManager(config_file)

        assert config.get_data_dir() == special_path
        assert special_path.exists()

    def test_relative_vs_absolute_paths(self, temp_dir, config_file):
        """Test that both relative and absolute paths work correctly."""
        from src.config.config_manager import ConfigManager

        absolute_path = temp_dir / "absolute_data"
        config_data = {
            "data_directory": str(absolute_path),
            "receipts_directory": "./relative_receipts"
        }
        config_file.write_text(json.dumps(config_data))

        config = ConfigManager(config_file)

        assert config.get_data_dir().is_absolute() or config.get_data_dir() == absolute_path
        assert config.get_receipts_dir() == Path("./relative_receipts")

    def test_directory_paths_with_unicode(self, temp_dir, config_file):
        """Test handling of paths with Unicode characters."""
        from src.config.config_manager import ConfigManager

        unicode_path = temp_dir / "données_données"
        config_data = {
            "data_directory": str(unicode_path),
            "receipts_directory": "./receipts"
        }
        config_file.write_text(json.dumps(config_data))

        config = ConfigManager(config_file)

        assert config.get_data_dir() == unicode_path
        assert unicode_path.exists()


class TestConfigManagerDirectoryCreation:
    """Tests for directory creation and permissions."""

    def test_directory_creation_nested_paths(self, temp_dir, config_file):
        """Test creation of nested directory paths."""
        from src.config.config_manager import ConfigManager

        nested_path = temp_dir / "level1" / "level2" / "level3"
        config_data = {
            "data_directory": str(nested_path),
            "receipts_directory": "./receipts"
        }
        config_file.write_text(json.dumps(config_data))

        config = ConfigManager(config_file)

        assert nested_path.exists()
        assert nested_path.is_dir()

    @pytest.mark.skipif(os.name == 'nt', reason="Permission tests don't work well on Windows")
    def test_directory_creation_permission_denied(self, temp_dir, config_file):
        """Test handling when directory creation fails due to permissions."""
        from src.config.config_manager import ConfigManager

        # Create a read-only directory
        readonly_dir = temp_dir / "readonly"
        readonly_dir.mkdir()
        readonly_dir.chmod(0o444)

        restricted_path = readonly_dir / "no_access"
        config_data = {
            "data_directory": str(restricted_path),
            "receipts_directory": "./receipts"
        }
        config_file.write_text(json.dumps(config_data))

        # Should handle gracefully (log error or raise specific exception)
        try:
            config = ConfigManager(config_file)
            # If no exception, check that it fell back or handled gracefully
        except PermissionError:
            # Expected behavior - permission denied
            pass
        finally:
            readonly_dir.chmod(0o755)


class TestConfigManagerSaveAndUpdate:
    """Tests for saving and updating configuration."""

    def test_set_directories_updates_config(self, temp_dir, config_file):
        """Test that set_directories updates the configuration."""
        from src.config.config_manager import ConfigManager

        config = ConfigManager(config_file)

        new_data_dir = temp_dir / "new_data"
        new_receipts_dir = temp_dir / "new_receipts"

        config.set_directories(str(new_data_dir), str(new_receipts_dir))

        assert config.get_data_dir() == new_data_dir
        assert config.get_receipts_dir() == new_receipts_dir
        assert new_data_dir.exists()
        assert new_receipts_dir.exists()

    def test_save_config_persists_to_file(self, temp_dir, config_file):
        """Test that save_config writes to file correctly."""
        from src.config.config_manager import ConfigManager

        config = ConfigManager(config_file)
        new_data_dir = temp_dir / "persistent_data"
        config.set_directories(str(new_data_dir), "./receipts")
        config.save_config()

        # Reload and verify
        config2 = ConfigManager(config_file)
        assert config2.get_data_dir() == new_data_dir

    def test_config_preserves_extra_fields(self, temp_dir, config_file):
        """Test that saving config preserves extra fields."""
        from src.config.config_manager import ConfigManager

        config_data = {
            "data_directory": "./data",
            "receipts_directory": "./receipts",
            "app_version": "1.0.0",
            "custom_field": "custom_value"
        }
        config_file.write_text(json.dumps(config_data))

        config = ConfigManager(config_file)
        config.save_config()

        # Read back and check custom field is preserved
        saved_data = json.loads(config_file.read_text())
        assert saved_data.get("custom_field") == "custom_value"


class TestConfigManagerConcurrentAccess:
    """Tests for concurrent access scenarios."""

    def test_config_concurrent_read_access(self, temp_dir, config_file, valid_config_data):
        """Test that multiple threads can read config simultaneously."""
        from src.config.config_manager import ConfigManager

        config_file.write_text(json.dumps(valid_config_data))

        results = []

        def read_config():
            config = ConfigManager(config_file)
            results.append(config.get_data_dir())

        threads = [threading.Thread(target=read_config) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # All reads should succeed
        assert len(results) == 10
        assert all(r == Path(valid_config_data["data_directory"]) for r in results)

    @pytest.mark.slow
    def test_config_concurrent_write_access(self, temp_dir, config_file):
        """Test handling of concurrent write operations."""
        from src.config.config_manager import ConfigManager

        config = ConfigManager(config_file)

        def update_config(suffix):
            time.sleep(0.01)  # Small delay to increase chance of collision
            new_dir = temp_dir / f"data_{suffix}"
            config.set_directories(str(new_dir), "./receipts")
            config.save_config()

        threads = [threading.Thread(target=update_config, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # File should exist and be valid JSON
        assert config_file.exists()
        saved_data = json.loads(config_file.read_text())
        assert "data_directory" in saved_data


class TestConfigManagerEdgeCases:
    """Tests for edge cases and error conditions."""

    def test_config_file_is_directory_not_file(self, temp_dir):
        """Test handling when config path points to a directory."""
        from src.config.config_manager import ConfigManager

        dir_as_config = temp_dir / "config_dir"
        dir_as_config.mkdir()

        # Should handle gracefully
        with pytest.raises((IsADirectoryError, OSError)):
            config = ConfigManager(dir_as_config)

    def test_config_version_migration(self, temp_dir, config_file):
        """Test config version migration (old format to new format)."""
        from src.config.config_manager import ConfigManager

        # Old format without version
        old_config = {
            "data_directory": "./data"
            # Missing receipts_directory and version
        }
        config_file.write_text(json.dumps(old_config))

        config = ConfigManager(config_file)

        # Should add missing fields with defaults
        assert config.get_receipts_dir() == Path("./receipts")

    def test_get_nonexistent_config_key(self, temp_dir, config_file):
        """Test getting a non-existent config key."""
        from src.config.config_manager import ConfigManager

        config = ConfigManager(config_file)

        # Should return None or default value
        result = config.get("nonexistent_key", default="default_value")
        assert result == "default_value"

    def test_config_very_long_paths(self, temp_dir, config_file):
        """Test handling of very long directory paths."""
        from src.config.config_manager import ConfigManager

        # Create a very long path (but within OS limits)
        long_path_parts = ["a" * 50 for _ in range(3)]  # 150 chars total
        long_path = temp_dir / "/".join(long_path_parts)

        config_data = {
            "data_directory": str(long_path),
            "receipts_directory": "./receipts"
        }
        config_file.write_text(json.dumps(config_data))

        config = ConfigManager(config_file)

        # Should handle long paths
        assert config.get_data_dir() == long_path
        assert long_path.exists()
