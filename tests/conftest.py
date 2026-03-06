"""
Pytest configuration and shared fixtures for PayPT tests.
"""
import pytest
import tempfile
import shutil
from pathlib import Path
from datetime import date, datetime
from decimal import Decimal
import json


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def data_dir(temp_dir):
    """Create a temporary data directory."""
    data_path = temp_dir / "data"
    data_path.mkdir(exist_ok=True)
    return data_path


@pytest.fixture
def receipts_dir(temp_dir):
    """Create a temporary receipts directory."""
    receipts_path = temp_dir / "receipts"
    receipts_path.mkdir(exist_ok=True)
    return receipts_path


@pytest.fixture
def config_file(temp_dir):
    """Create a temporary config file path."""
    return temp_dir / "config.json"


@pytest.fixture
def sample_expense_data():
    """Sample expense data for testing."""
    return {
        "id": "test-uuid-1234",
        "payer_name": "John Doe",
        "transaction_date": "2024-03-01",
        "amount": "123.45",
        "currency": "USD",
        "vendor": "Test Vendor",
        "description": "Test expense",
        "payment_method": "Company Credit Card",
        "receipt_path": "receipts/2024-03-01_TestVendor_JohnDoe.jpg",
        "created_at": "2024-03-01T10:30:00"
    }


@pytest.fixture
def sample_receipt_image(temp_dir):
    """Create a sample receipt image file for testing."""
    from PIL import Image

    # Create a simple test image
    img = Image.new('RGB', (800, 1200), color='white')
    receipt_path = temp_dir / "test_receipt.jpg"
    img.save(receipt_path)
    return receipt_path


@pytest.fixture
def sample_receipt_pdf(temp_dir):
    """Create a sample PDF receipt file for testing."""
    # For now, just create a dummy file
    # In real tests, we'd use reportlab or similar to create actual PDFs
    pdf_path = temp_dir / "test_receipt.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n%mock pdf content")
    return pdf_path


@pytest.fixture
def mock_ocr_result():
    """Mock OCR result for testing."""
    from decimal import Decimal
    return {
        "date": "2024-03-01",
        "amount": Decimal("123.45"),
        "currency": "USD",
        "vendor": "Test Vendor",
        "confidence": {
            "date": 0.95,
            "amount": 0.98,
            "currency": 0.90,
            "vendor": 0.85
        },
        "raw_text": "Test Vendor\n2024-03-01\nTotal: $123.45"
    }


@pytest.fixture
def corrupt_json_file(temp_dir):
    """Create a corrupt JSON file for testing error handling."""
    corrupt_path = temp_dir / "corrupt.json"
    corrupt_path.write_text("{ invalid json content }")
    return corrupt_path


@pytest.fixture
def valid_config_data():
    """Valid configuration data."""
    return {
        "data_directory": "./data",
        "receipts_directory": "./receipts",
        "app_version": "1.0.0"
    }
