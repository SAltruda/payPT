# PayPT Testing Guide

Comprehensive guide for running and writing tests for the PayPT application.

## Quick Start

### Install Test Dependencies

```bash
pip install -r requirements.txt
pip install -r tests/requirements.txt
```

### Run All Tests

```bash
pytest
```

### Run with Coverage

```bash
pytest --cov=src --cov-report=html --cov-report=term-missing
```

View HTML coverage report:
```bash
# Open htmlcov/index.html in browser
```

## Test Structure

```
tests/
├── __init__.py              # Test package init
├── conftest.py              # Shared fixtures
├── test_config.py           # ConfigManager tests
├── test_models.py           # Expense/PaymentMethod tests
├── test_storage.py          # StorageManager tests
├── test_ocr.py              # ReceiptProcessor tests
├── test_gui.py              # MainWindow GUI tests
├── test_main.py             # Entry point tests
└── fixtures/                # Test data
    ├── receipts/            # Sample receipt images
    ├── json/                # Sample JSON files
    └── config/              # Sample configs
```

## Running Specific Tests

### By File

```bash
pytest tests/test_config.py
pytest tests/test_models.py
pytest tests/test_storage.py
pytest tests/test_ocr.py
pytest tests/test_gui.py
pytest tests/test_main.py
```

### By Marker

```bash
# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# GUI tests only
pytest -m gui

# OCR tests only
pytest -m ocr

# Exclude slow tests
pytest -m "not slow"
```

### By Test Name Pattern

```bash
# Run all validation tests
pytest -k validation

# Run all tests for ConfigManager
pytest -k ConfigManager

# Run specific test
pytest tests/test_models.py::TestExpenseValidation::test_validate_all_fields_present
```

## Test Markers

Tests are organized using pytest markers:

- `@pytest.mark.unit` - Fast unit tests
- `@pytest.mark.integration` - Integration tests
- `@pytest.mark.gui` - GUI component tests
- `@pytest.mark.ocr` - OCR-related tests
- `@pytest.mark.slow` - Slow running tests (>2 seconds)

## Coverage Goals

| Component | Target Coverage | Current |
|-----------|----------------|---------|
| ConfigManager | 85%+ | TBD |
| Models | 90%+ | TBD |
| StorageManager | 85%+ | TBD |
| ReceiptProcessor | 75%+ | TBD |
| MainWindow (GUI) | 70%+ | TBD |
| Entry Point | 60%+ | TBD |

**Overall Target: 80%+ coverage**

## Parallel Testing

Run tests in parallel for faster execution:

```bash
# Run on 4 CPU cores
pytest -n 4

# Run on all available cores
pytest -n auto
```

## Continuous Integration

Tests run automatically on:
- Push to `main` or `develop` branches
- Pull requests to `main` or `develop`

CI Pipeline includes:
1. **Unit Tests** - All platforms (Ubuntu, Windows, macOS)
2. **Integration Tests** - Ubuntu only
3. **Slow Tests** - Main branch pushes only

See `.github/workflows/tests.yml` for configuration.

## Writing New Tests

### Test File Naming

- Test files: `test_*.py`
- Test classes: `Test*`
- Test functions: `test_*`

### Example Test

```python
import pytest
from src.models.expense import Expense

pytestmark = pytest.mark.unit

class TestExpenseValidation:
    """Tests for Expense validation."""

    def test_validate_all_fields_present(self):
        """Test validation passes with all required fields."""
        expense = Expense(
            payer_name="John Doe",
            transaction_date=date(2024, 3, 1),
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            description="Valid description",
            payment_method="Company Credit Card",
            receipt_path="path/to/receipt.jpg"
        )

        is_valid, error_msg = expense.validate()

        assert is_valid is True
        assert error_msg == ""
```

### Using Fixtures

```python
def test_save_expense(data_dir, receipts_dir, sample_receipt_image):
    """Test using fixtures from conftest.py."""
    storage = StorageManager(data_dir, receipts_dir)
    # Use sample_receipt_image fixture
    result = storage.save_expense(expense, sample_receipt_image)
    assert result is True
```

### Mocking

```python
from unittest.mock import Mock, patch

@patch('src.ocr.receipt_processor.pytesseract')
def test_ocr_with_mock(mock_pytesseract):
    """Test with mocked OCR."""
    mock_pytesseract.image_to_string.return_value = "Test text"
    # Test logic here
```

## Test Data

### Fixtures

Available fixtures (see `conftest.py`):
- `temp_dir` - Temporary directory
- `data_dir` - Temporary data directory
- `receipts_dir` - Temporary receipts directory
- `config_file` - Temporary config file path
- `sample_expense_data` - Sample expense dictionary
- `sample_receipt_image` - Sample JPG receipt
- `sample_receipt_pdf` - Sample PDF receipt
- `mock_ocr_result` - Mock OCR result
- `corrupt_json_file` - Corrupt JSON file
- `valid_config_data` - Valid config dictionary

### Sample Files

Located in `tests/fixtures/`:
- **Receipts**: Various quality/format receipts for OCR testing
- **JSON**: Sample and corrupt expense JSON files
- **Config**: Valid and edge case configuration files

## Debugging Tests

### Verbose Output

```bash
pytest -v
```

### Show Print Statements

```bash
pytest -s
```

### Drop to Debugger on Failure

```bash
pytest --pdb
```

### Run Last Failed Tests

```bash
pytest --lf
```

### Show Slowest Tests

```bash
pytest --durations=10
```

## Code Quality Checks

### Linting

```bash
flake8 src tests
```

### Code Formatting

```bash
# Check formatting
black --check src tests

# Auto-format
black src tests
```

### Import Sorting

```bash
# Check imports
isort --check src tests

# Auto-sort
isort src tests
```

## Performance Testing

### Benchmark Tests

```bash
# Run with timing
pytest --durations=0
```

### Memory Profiling

```bash
pip install pytest-memprof
pytest --memprof
```

## Troubleshooting

### Tesseract Not Found

Install Tesseract OCR:
- **Ubuntu**: `sudo apt-get install tesseract-ocr`
- **macOS**: `brew install tesseract`
- **Windows**: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)

### tkinter Issues

GUI tests require tkinter:
- **Ubuntu**: `sudo apt-get install python3-tk`
- **macOS**: Included with Python
- **Windows**: Included with Python

### Import Errors

Ensure you're in the project root:
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

Or install in development mode:
```bash
pip install -e .
```

## Best Practices

1. **Write tests first** - TDD approach when possible
2. **One assertion per test** - Keep tests focused
3. **Use descriptive names** - Test names should explain what they test
4. **Clean up resources** - Use fixtures for setup/teardown
5. **Avoid test interdependencies** - Each test should run independently
6. **Mock external dependencies** - Don't rely on external services
7. **Test edge cases** - Empty strings, None, negative numbers, etc.
8. **Keep tests fast** - Mark slow tests with `@pytest.mark.slow`

## CI/CD Integration

### Running Locally Like CI

```bash
# Simulate CI environment
pytest -v --cov=src --cov-report=xml --cov-report=term-missing
```

### Pre-commit Hooks

Install pre-commit hooks:
```bash
pip install pre-commit
pre-commit install
```

## Resources

- [pytest documentation](https://docs.pytest.org/)
- [pytest-cov documentation](https://pytest-cov.readthedocs.io/)
- [Python testing best practices](https://docs.python-guide.org/writing/tests/)
