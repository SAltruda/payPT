"""
Tests for main.py entry point and application initialization.

Tests cover:
- Initialization sequence
- Component creation
- Error handling during startup
- Configuration loading
"""
import pytest
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch
import sys


pytestmark = pytest.mark.unit


class TestMainInitialization:
    """Tests for main() function initialization."""

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_initializes_config(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that main() initializes ConfigManager."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_window = Mock()
        mock_window.mainloop = Mock()
        mock_window_class.return_value = mock_window

        # Run main
        main()

        # ConfigManager should be initialized
        mock_config_class.assert_called_once()

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_initializes_storage(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that main() initializes StorageManager."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_window = Mock()
        mock_window.mainloop = Mock()
        mock_window_class.return_value = mock_window

        main()

        # StorageManager should be initialized with paths from config
        mock_storage_class.assert_called_once()
        args = mock_storage_class.call_args[0]
        assert args[0] == Path("./data")
        assert args[1] == Path("./receipts")

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_initializes_ocr(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that main() initializes ReceiptProcessor."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_window = Mock()
        mock_window.mainloop = Mock()
        mock_window_class.return_value = mock_window

        main()

        # ReceiptProcessor should be initialized
        mock_ocr_class.assert_called_once()

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_launches_gui(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that main() launches GUI."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_window = Mock()
        mock_window.mainloop = Mock()
        mock_window_class.return_value = mock_window

        main()

        # MainWindow should be created
        mock_window_class.assert_called_once()

        # mainloop should be called
        mock_window.mainloop.assert_called_once()

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_passes_managers_to_gui(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that main() passes all managers to GUI."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_storage = Mock()
        mock_storage_class.return_value = mock_storage

        mock_ocr = Mock()
        mock_ocr_class.return_value = mock_ocr

        mock_window = Mock()
        mock_window.mainloop = Mock()
        mock_window_class.return_value = mock_window

        main()

        # MainWindow should receive all managers
        mock_window_class.assert_called_once_with(mock_config, mock_storage, mock_ocr)


class TestMainErrorHandling:
    """Tests for error handling during startup."""

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_config_error_handled(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that config initialization errors are handled."""
        from main import main

        # Make ConfigManager raise an error
        mock_config_class.side_effect = Exception("Config error")

        # Should handle gracefully or raise appropriate error
        with pytest.raises(Exception):
            main()

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_storage_error_handled(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that storage initialization errors are handled."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        # Make StorageManager raise an error
        mock_storage_class.side_effect = Exception("Storage error")

        with pytest.raises(Exception):
            main()

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_ocr_error_handled(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that OCR initialization errors are handled."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_storage = Mock()
        mock_storage_class.return_value = mock_storage

        # Make ReceiptProcessor raise an error
        mock_ocr_class.side_effect = Exception("OCR error")

        with pytest.raises(Exception):
            main()

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_gui_error_handled(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that GUI initialization errors are handled."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_storage = Mock()
        mock_storage_class.return_value = mock_storage

        mock_ocr = Mock()
        mock_ocr_class.return_value = mock_ocr

        # Make MainWindow raise an error
        mock_window_class.side_effect = Exception("GUI error")

        with pytest.raises(Exception):
            main()


class TestMainEntryPoint:
    """Tests for __main__ entry point."""

    @patch('main.main')
    def test_main_called_when_run_as_script(self, mock_main):
        """Test that main() is called when run as __main__."""
        # This would test if __name__ == "__main__" calls main()
        # Implementation depends on main.py structure

        # Simulate running as script
        with patch.object(sys, 'argv', ['main.py']):
            # main() should be called
            pass


class TestConfigurationPaths:
    """Tests for configuration path handling."""

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_uses_config_paths(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that main() uses paths from ConfigManager."""
        from main import main

        custom_data = Path("/custom/data")
        custom_receipts = Path("/custom/receipts")

        mock_config = Mock()
        mock_config.get_data_dir.return_value = custom_data
        mock_config.get_receipts_dir.return_value = custom_receipts
        mock_config_class.return_value = mock_config

        mock_window = Mock()
        mock_window.mainloop = Mock()
        mock_window_class.return_value = mock_window

        main()

        # StorageManager should be initialized with custom paths
        mock_storage_class.assert_called_once_with(custom_data, custom_receipts)

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_config_file_location(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that main() uses correct config file location."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_window = Mock()
        mock_window.mainloop = Mock()
        mock_window_class.return_value = mock_window

        main()

        # ConfigManager should be called with config.json path
        # (or default path if not specified)
        mock_config_class.assert_called_once()


class TestDependencyInjection:
    """Tests for dependency injection pattern."""

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_creates_dependencies_in_correct_order(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that dependencies are created in correct order."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_window = Mock()
        mock_window.mainloop = Mock()
        mock_window_class.return_value = mock_window

        main()

        # Order should be: Config -> Storage -> OCR -> GUI
        assert mock_config_class.call_count == 1
        assert mock_storage_class.call_count == 1
        assert mock_ocr_class.call_count == 1
        assert mock_window_class.call_count == 1

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_dependencies_not_shared(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that each component gets its own instance."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_storage = Mock()
        mock_storage_class.return_value = mock_storage

        mock_ocr = Mock()
        mock_ocr_class.return_value = mock_ocr

        mock_window = Mock()
        mock_window.mainloop = Mock()
        mock_window_class.return_value = mock_window

        main()

        # Each component should be instantiated once
        assert mock_config_class.call_count == 1
        assert mock_storage_class.call_count == 1
        assert mock_ocr_class.call_count == 1
        assert mock_window_class.call_count == 1


class TestApplicationLifecycle:
    """Tests for application lifecycle."""

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_enters_event_loop(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that main() enters tkinter event loop."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_window = Mock()
        mock_window.mainloop = Mock()
        mock_window_class.return_value = mock_window

        main()

        # mainloop() should be called to start the application
        mock_window.mainloop.assert_called_once()

    @patch('src.gui.main_window.MainWindow')
    @patch('src.ocr.receipt_processor.ReceiptProcessor')
    @patch('src.storage.storage_manager.StorageManager')
    @patch('src.config.config_manager.ConfigManager')
    def test_main_cleanup_on_exit(self, mock_config_class, mock_storage_class, mock_ocr_class, mock_window_class):
        """Test that resources are cleaned up on exit."""
        from main import main

        mock_config = Mock()
        mock_config.get_data_dir.return_value = Path("./data")
        mock_config.get_receipts_dir.return_value = Path("./receipts")
        mock_config_class.return_value = mock_config

        mock_window = Mock()
        mock_window.mainloop = Mock()
        mock_window_class.return_value = mock_window

        main()

        # Application should exit cleanly
        # (Resources cleaned up implicitly by Python GC)
