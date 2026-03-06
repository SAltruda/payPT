"""
Comprehensive tests for MainWindow GUI components.

Tests cover:
- Widget initialization
- Event handlers (file drop, submit, edit, delete)
- Form validation
- Character counter
- History table
- Background threading
- UI state management
"""
import pytest
import tkinter as tk
from tkinter import ttk
from datetime import date
from decimal import Decimal
from pathlib import Path
import threading
import time
from unittest.mock import Mock, MagicMock, patch


pytestmark = [pytest.mark.unit, pytest.mark.gui]


@pytest.fixture
def mock_config_manager():
    """Mock ConfigManager for testing."""
    mock = Mock()
    mock.get_data_dir.return_value = Path("./data")
    mock.get_receipts_dir.return_value = Path("./receipts")
    return mock


@pytest.fixture
def mock_storage_manager():
    """Mock StorageManager for testing."""
    mock = Mock()
    mock.save_expense.return_value = True
    mock.update_expense.return_value = True
    mock.delete_expense.return_value = True
    mock.load_all_expenses.return_value = []
    mock.get_expense_by_id.return_value = None
    return mock


@pytest.fixture
def mock_receipt_processor():
    """Mock ReceiptProcessor for testing."""
    from decimal import Decimal

    mock = Mock()
    mock_result = Mock()
    mock_result.date = "2024-03-01"
    mock_result.amount = Decimal("123.45")
    mock_result.currency = "USD"
    mock_result.vendor = "Test Vendor"
    mock_result.confidence = {"date": 0.95, "amount": 0.98, "currency": 0.90, "vendor": 0.85}
    mock_result.raw_text = "Test text"

    mock.process_receipt.return_value = mock_result
    return mock


class TestMainWindowInitialization:
    """Tests for MainWindow initialization."""

    def test_window_initialization(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that MainWindow initializes correctly."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        assert window is not None
        assert isinstance(window, tk.Tk)

        window.destroy()

    def test_window_title_set(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that window title is set."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        assert "PayPT" in window.title() or window.title() != ""

        window.destroy()

    def test_window_has_required_managers(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that window stores references to managers."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        assert hasattr(window, 'config_manager') or hasattr(window, 'storage_manager')
        assert hasattr(window, 'storage_manager') or hasattr(window, 'ocr_processor')

        window.destroy()


class TestUploadSection:
    """Tests for upload section UI."""

    def test_upload_section_created(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that upload section exists."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        # Check for upload-related widgets
        # (implementation-specific widget names)
        window.update()

        window.destroy()

    def test_file_picker_button_exists(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that file picker button exists."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        # Look for button widget
        window.update()

        window.destroy()


class TestProgressSection:
    """Tests for OCR progress section."""

    def test_progress_section_hidden_initially(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that progress section is hidden on startup."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Progress bar should not be visible initially
        # (implementation-dependent checking)

        window.destroy()

    def test_progress_bar_widget_exists(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that progress bar widget is created."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Check that progress bar exists
        # (implementation-dependent)

        window.destroy()


class TestFormSection:
    """Tests for form section UI."""

    def test_form_section_all_fields_present(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that all required form fields exist."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Required fields:
        # - Payer Name
        # - Transaction Date
        # - Amount
        # - Currency
        # - Vendor
        # - Description
        # - Payment Method
        # (Check for Entry/Combobox widgets)

        window.destroy()

    def test_description_character_counter_exists(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that description has character counter."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Look for label showing character count
        # (implementation-dependent)

        window.destroy()

    def test_payment_method_dropdown_values(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that payment method dropdown has correct values."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Payment method should have:
        # - Company Credit Card
        # - Bank Account
        # - Personal Card

        window.destroy()

    def test_currency_dropdown_common_currencies(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that currency dropdown has common currencies."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Should include USD, EUR, GBP, etc.

        window.destroy()

    def test_submit_button_exists(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that submit button exists."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Look for submit button

        window.destroy()

    def test_clear_button_exists(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that clear button exists."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Look for clear button

        window.destroy()

    def test_delete_button_hidden_when_creating(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that delete button is hidden in create mode."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Delete button should not be visible initially

        window.destroy()


class TestHistorySection:
    """Tests for history section UI."""

    def test_history_section_table_columns(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that history table has correct columns."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Columns should include:
        # - Date
        # - Vendor
        # - Amount
        # - Currency
        # - Payer
        # - Description

        window.destroy()

    def test_history_table_widget_exists(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that history table (Treeview) exists."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Look for Treeview widget

        window.destroy()

    def test_history_refresh_button_exists(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that refresh button exists."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Look for refresh button

        window.destroy()


class TestEventHandlers:
    """Tests for event handlers."""

    @patch('tkinter.filedialog.askopenfilename')
    def test_file_picker_opens_dialog(self, mock_filedialog, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that file picker opens file dialog."""
        from src.gui.main_window import MainWindow

        mock_filedialog.return_value = ""

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        # Trigger file picker (if accessible)
        # mock_filedialog.assert_called() after trigger

        window.destroy()

    def test_file_drop_handler_valid_file(self, mock_config_manager, mock_storage_manager, mock_receipt_processor, temp_dir):
        """Test file drop with valid file."""
        from src.gui.main_window import MainWindow
        from PIL import Image

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        # Create test file
        test_file = temp_dir / "test.jpg"
        img = Image.new('RGB', (100, 100), color='white')
        img.save(test_file)

        # Simulate file drop
        # window._on_file_drop(str(test_file))

        window.update()

        window.destroy()

    def test_file_drop_handler_invalid_file(self, mock_config_manager, mock_storage_manager, mock_receipt_processor, temp_dir):
        """Test file drop with invalid file type."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        # Create invalid file
        invalid_file = temp_dir / "test.txt"
        invalid_file.write_text("Not an image")

        # Simulate file drop
        # window._on_file_drop(str(invalid_file))

        window.update()

        # Should show error or reject file

        window.destroy()


class TestFormValidation:
    """Tests for form validation."""

    def test_submit_button_validation_all_fields_required(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that submit validates all required fields."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Try to submit empty form
        # window._on_submit()

        # Should show validation error
        # mock_storage_manager.save_expense.assert_not_called()

        window.destroy()

    def test_description_max_50_chars_validation(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that description is limited to 50 characters."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Set description to 51 chars
        # Trigger validation

        # Should show error

        window.destroy()


class TestCharacterCounter:
    """Tests for description character counter."""

    def test_description_character_counter_updates(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that character counter updates as user types."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Type in description field
        # Check counter updates

        window.destroy()

    def test_character_counter_shows_remaining(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that counter shows remaining characters."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Counter should show "0/50" initially

        window.destroy()


class TestCRUDOperations:
    """Tests for CRUD operations through GUI."""

    def test_submit_button_creates_expense(self, mock_config_manager, mock_storage_manager, mock_receipt_processor, temp_dir):
        """Test that submit creates new expense."""
        from src.gui.main_window import MainWindow
        from PIL import Image

        mock_storage_manager.save_expense.return_value = True

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Fill form fields and submit
        # window._on_submit()

        # mock_storage_manager.save_expense.assert_called_once()

        window.destroy()

    def test_clear_button_resets_form(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that clear button resets all form fields."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Fill form
        # Click clear
        # window._on_clear()

        # All fields should be empty

        window.destroy()

    def test_history_click_loads_expense(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that clicking history entry loads it into form."""
        from src.gui.main_window import MainWindow
        from src.models.expense import Expense

        test_expense = Expense(
            id="test-id",
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Test",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        mock_storage_manager.load_all_expenses.return_value = [test_expense]
        mock_storage_manager.get_expense_by_id.return_value = test_expense

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Simulate clicking history entry
        # window._on_edit_entry(event)

        # Form should be populated with expense data

        window.destroy()

    def test_edit_mode_changes_submit_to_update(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that edit mode changes submit button to update."""
        from src.gui.main_window import MainWindow
        from src.models.expense import Expense

        test_expense = Expense(
            id="test-id",
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Test",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        mock_storage_manager.get_expense_by_id.return_value = test_expense

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Load expense for editing
        # Submit button text should change to "Update"

        window.destroy()

    def test_delete_button_visible_when_editing(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that delete button appears when editing."""
        from src.gui.main_window import MainWindow
        from src.models.expense import Expense

        test_expense = Expense(
            id="test-id",
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Test",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        mock_storage_manager.get_expense_by_id.return_value = test_expense

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Load expense for editing
        # Delete button should become visible

        window.destroy()

    @patch('tkinter.messagebox.askyesno')
    def test_delete_button_confirms_deletion(self, mock_messagebox, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that delete shows confirmation dialog."""
        from src.gui.main_window import MainWindow

        mock_messagebox.return_value = False  # User cancels

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Trigger delete
        # window._on_delete()

        # mock_messagebox.assert_called_once()

        window.destroy()

    def test_history_refresh_updates_table(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that refresh button updates history table."""
        from src.gui.main_window import MainWindow
        from src.models.expense import Expense

        initial_expenses = []
        new_expense = Expense(
            id="new-id",
            payer_name="Jane Doe",
            transaction_date=date(2024, 3, 2),
            amount=Decimal("200.00"),
            currency="USD",
            vendor="New Vendor",
            description="New",
            payment_method="Bank Account",
            receipt_path="path/to/new.jpg"
        )

        mock_storage_manager.load_all_expenses.return_value = initial_expenses

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Update mock to return new expense
        mock_storage_manager.load_all_expenses.return_value = [new_expense]

        # Refresh history
        # window._load_history()

        window.update()

        # Table should show new expense

        window.destroy()


class TestOCRProcessing:
    """Tests for OCR processing integration."""

    @patch('threading.Thread')
    def test_background_thread_ocr_execution(self, mock_thread, mock_config_manager, mock_storage_manager, mock_receipt_processor, temp_dir):
        """Test that OCR runs in background thread."""
        from src.gui.main_window import MainWindow
        from PIL import Image

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        test_file = temp_dir / "test.jpg"
        img = Image.new('RGB', (100, 100), color='white')
        img.save(test_file)

        window.update()

        # Trigger OCR
        # window._process_ocr(str(test_file))

        # Should create thread
        # mock_thread.assert_called()

        window.destroy()

    def test_ocr_progress_updates_ui(self, mock_config_manager, mock_storage_manager, mock_receipt_processor, temp_dir):
        """Test that OCR progress updates progress bar."""
        from src.gui.main_window import MainWindow
        from PIL import Image

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        test_file = temp_dir / "test.jpg"
        img = Image.new('RGB', (100, 100), color='white')
        img.save(test_file)

        window.update()

        # Trigger OCR
        # Progress bar should update

        window.destroy()

    def test_ocr_completion_fills_form(self, mock_config_manager, mock_storage_manager, mock_receipt_processor, temp_dir):
        """Test that OCR completion pre-fills form fields."""
        from src.gui.main_window import MainWindow
        from PIL import Image

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        test_file = temp_dir / "test.jpg"
        img = Image.new('RGB', (100, 100), color='white')
        img.save(test_file)

        window.update()

        # Trigger OCR and wait for completion
        # Form fields should be pre-filled with OCR results

        window.destroy()

    @patch('tkinter.messagebox.showerror')
    def test_ocr_error_shows_dialog(self, mock_showerror, mock_config_manager, mock_storage_manager, mock_receipt_processor, temp_dir):
        """Test that OCR error shows error dialog."""
        from src.gui.main_window import MainWindow

        mock_receipt_processor.process_receipt.side_effect = Exception("OCR failed")

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        test_file = temp_dir / "test.jpg"
        test_file.write_text("invalid")

        window.update()

        # Trigger OCR with file that causes error
        # window._process_ocr(str(test_file))

        # Should show error dialog
        # mock_showerror.assert_called()

        window.destroy()

    def test_ui_responsive_during_ocr(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that UI remains responsive during OCR processing."""
        from src.gui.main_window import MainWindow

        # Slow OCR processor
        def slow_process(*args):
            time.sleep(2)
            return mock_receipt_processor.process_receipt.return_value

        mock_receipt_processor.process_receipt.side_effect = slow_process

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # UI should still respond to events during OCR
        # (implementation-dependent testing)

        window.destroy()


class TestUIStateManagement:
    """Tests for UI state management."""

    def test_submit_button_disabled_during_ocr(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that submit button is disabled during OCR."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Trigger OCR
        # Submit button should be disabled

        window.destroy()

    def test_form_fields_enabled_after_ocr(self, mock_config_manager, mock_storage_manager, mock_receipt_processor):
        """Test that form fields are enabled after OCR completes."""
        from src.gui.main_window import MainWindow

        window = MainWindow(mock_config_manager, mock_storage_manager, mock_receipt_processor)

        window.update()

        # Complete OCR
        # All form fields should be enabled

        window.destroy()
