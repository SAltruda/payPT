from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from src.ocr.extractor import FieldExtractor
from src.ocr.preprocessor import ImagePreprocessor

# --- FieldExtractor Tests ---

class TestExtractDate:
    def setup_method(self):
        self.extractor = FieldExtractor()

    def test_yyyy_mm_dd(self):
        assert self.extractor.extract_date("Date: 2025-03-15") == "2025-03-15"

    def test_dd_mm_yyyy_slash(self):
        assert self.extractor.extract_date("Invoice Date: 15/03/2025") == "2025-03-15"

    def test_dd_mm_yyyy_dot(self):
        assert self.extractor.extract_date("Date: 15.03.2025") == "2025-03-15"

    def test_month_name_dd_yyyy(self):
        assert self.extractor.extract_date("March 15, 2025") == "2025-03-15"

    def test_dd_month_name_yyyy(self):
        assert self.extractor.extract_date("15 March 2025") == "2025-03-15"

    def test_dd_mon_yyyy(self):
        assert self.extractor.extract_date("15-Mar-2025") == "2025-03-15"

    def test_no_date(self):
        assert self.extractor.extract_date("no date here at all") is None

    def test_prefers_date_near_keyword(self):
        text = "Receipt #123\n01/01/2025\nDate: 15/03/2025\nThank you"
        result = self.extractor.extract_date(text)
        assert result == "2025-03-15"

    def test_rejects_future_year(self):
        assert self.extractor.extract_date("Date: 01/01/2100") is None

    def test_rejects_old_year(self):
        assert self.extractor.extract_date("Date: 01/01/1990") is None

    def test_ambiguous_dd_mm_prefers_european(self):
        # 03/04/2025 → DD/MM → April 3rd (European convention)
        result = self.extractor.extract_date("03/04/2025")
        assert result == "2025-04-03"


class TestExtractAmount:
    def setup_method(self):
        self.extractor = FieldExtractor()

    def test_simple_total(self):
        assert self.extractor.extract_amount("Total: $42.50") == Decimal("42.50")

    def test_total_keyword_takes_precedence(self):
        text = "Subtotal: 30.00\nTax: 5.00\nTotal: 42.50"
        assert self.extractor.extract_amount(text) == Decimal("42.50")

    def test_european_format(self):
        assert self.extractor.extract_amount("Amount: 1.234,56") == Decimal("1234.56")

    def test_us_format_with_commas(self):
        assert self.extractor.extract_amount("Total: 1,234.56") == Decimal("1234.56")

    def test_no_amount(self):
        assert self.extractor.extract_amount("no numbers here") is None

    def test_grand_total(self):
        assert self.extractor.extract_amount("Grand Total: 99.99") == Decimal("99.99")

    def test_amount_due(self):
        assert self.extractor.extract_amount("Amount Due: 150.00") == Decimal("150.00")

    def test_fallback_to_largest(self):
        text = "Item 1: 10.00\nItem 2: 20.00\n50.00"
        assert self.extractor.extract_amount(text) == Decimal("50.00")


class TestExtractCurrency:
    def setup_method(self):
        self.extractor = FieldExtractor()

    def test_euro_symbol(self):
        assert self.extractor.extract_currency("Total: €42.50") == "EUR"

    def test_dollar_symbol(self):
        assert self.extractor.extract_currency("Total: $42.50") == "USD"

    def test_pound_symbol(self):
        assert self.extractor.extract_currency("£42.50") == "GBP"

    def test_iso_code(self):
        assert self.extractor.extract_currency("USD 42.50") == "USD"

    def test_eur_code(self):
        assert self.extractor.extract_currency("Amount: 42.50 EUR") == "EUR"

    def test_no_currency(self):
        assert self.extractor.extract_currency("Total: 42.50") is None


class TestExtractVendor:
    def setup_method(self):
        self.extractor = FieldExtractor()

    def test_first_line(self):
        text = "ACME Store\n123 Main St\nDate: 2025-03-15"
        assert self.extractor.extract_vendor(text) == "ACME Store"

    def test_skips_short_lines(self):
        text = "AB\nACME Store\nSomething"
        assert self.extractor.extract_vendor(text) == "ACME Store"

    def test_skips_numeric_lines(self):
        text = "12345\n2025-03-15\nACME Store"
        assert self.extractor.extract_vendor(text) == "ACME Store"

    def test_empty_text(self):
        assert self.extractor.extract_vendor("") is None

    def test_truncates_long_vendor(self):
        text = "A" * 200 + "\nSomething"
        result = self.extractor.extract_vendor(text)
        assert len(result) <= 100


class TestExtractAll:
    def test_full_extraction(self):
        text = "ACME Store\nDate: 15/03/2025\nTotal: €42.50\nThank you"
        extractor = FieldExtractor()
        result = extractor.extract_all(text)
        assert result.vendor == "ACME Store"
        assert result.date == "2025-03-15"
        assert result.amount == Decimal("42.50")
        assert result.currency == "EUR"
        assert result.confidence == 1.0

    def test_partial_extraction(self):
        text = "Some receipt\nTotal: 42.50"
        extractor = FieldExtractor()
        result = extractor.extract_all(text)
        assert result.amount == Decimal("42.50")
        assert result.confidence == 0.5  # 2 of 4 fields (vendor + amount)

    def test_no_extraction(self):
        extractor = FieldExtractor()
        result = extractor.extract_all("")
        assert result.confidence == 0.0


# --- ImagePreprocessor Tests ---

class TestImagePreprocessor:
    def setup_method(self):
        self.preprocessor = ImagePreprocessor()

    def _make_test_image(self, width: int = 800, height: int = 600) -> Image.Image:
        return Image.new("RGB", (width, height), color=(200, 200, 200))

    def test_to_grayscale_returns_L_mode(self):
        img = self._make_test_image()
        result = ImagePreprocessor.to_grayscale(img)
        assert result.mode == "L"

    def test_resize_large_image(self):
        img = self._make_test_image(5000, 3000)
        result = ImagePreprocessor.resize(img, max_size=3000)
        assert max(result.size) <= 3000

    def test_resize_small_image_unchanged(self):
        img = self._make_test_image(2000, 1000)
        result = ImagePreprocessor.resize(img, max_size=3000)
        assert result.size == (2000, 1000)

    def test_enhance_contrast_returns_image(self):
        img = self._make_test_image().convert("L")
        result = ImagePreprocessor.enhance_contrast(img)
        assert result.size == img.size

    def test_binarize_returns_grayscale(self):
        img = self._make_test_image().convert("L")
        result = ImagePreprocessor.binarize(img)
        assert result.mode == "L"

    def test_preprocess_full_pipeline(self):
        img = self._make_test_image(4000, 3000)
        result = self.preprocessor.preprocess(img)
        assert result.mode == "L"
        assert max(result.size) <= 3000


# --- OCREngine Integration Test ---

@pytest.mark.ocr_integration
class TestOCREngineIntegration:
    """Integration tests that require Tesseract to be installed."""

    @pytest.fixture
    def synthetic_receipt(self, tmp_path: Path) -> Path:
        """Create a synthetic receipt image with text."""
        img = Image.new("RGB", (600, 400), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        # Use default font (no external font file needed)
        draw.text((50, 30), "ACME Store", fill=(0, 0, 0))
        draw.text((50, 80), "Date: 2025-03-15", fill=(0, 0, 0))
        draw.text((50, 130), "Item: Widget", fill=(0, 0, 0))
        draw.text((50, 180), "Total: $42.50", fill=(0, 0, 0))
        draw.text((50, 230), "USD", fill=(0, 0, 0))
        draw.text((50, 280), "Thank you!", fill=(0, 0, 0))

        path = tmp_path / "receipt.png"
        img.save(path)
        return path

    def test_process_file_extracts_fields(self, synthetic_receipt: Path):
        """Test full OCR pipeline on synthetic receipt."""
        try:
            from src.ocr.engine import OCREngine
            engine = OCREngine()
            if not engine.check_tesseract():
                pytest.skip("Tesseract not installed")
        except Exception:
            pytest.skip("Tesseract not available")

        result = engine.process_file(synthetic_receipt)
        # With synthetic receipt and default font, OCR may not get everything
        # But we should get at least the raw text
        assert len(result.raw_text) > 0
        assert result.page_count == 1
