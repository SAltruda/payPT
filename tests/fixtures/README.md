# Test Fixtures

This directory contains test fixtures including sample receipts, JSON files, and configuration files for comprehensive testing.

## Directory Structure

- `receipts/` - Sample receipt images (JPG, PNG, PDF) for OCR testing
- `json/` - Sample JSON expense files for storage testing
- `config/` - Sample configuration files

## Sample Receipts

The receipt samples cover various scenarios:
- Clean, high-quality receipts
- Blurry receipts
- Rotated receipts
- Different currencies (USD, EUR, GBP)
- Different vendors
- PDF receipts

## Usage

These fixtures are automatically available via pytest fixtures defined in `conftest.py`.

Use the fixtures in your tests:
```python
def test_example(sample_receipt_image):
    # Use the fixture
    assert sample_receipt_image.exists()
```
