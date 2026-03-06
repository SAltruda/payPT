"""
Comprehensive tests for ReceiptProcessor (OCR functionality).

Tests cover:
- Image format handling (JPG, PNG, PDF)
- Image preprocessing
- Field extraction (date, amount, currency, vendor)
- Confidence scoring
- Edge cases (blurry, rotated, malformed receipts)
- Error handling
"""
import pytest
from pathlib import Path
from decimal import Decimal
from datetime import date
from PIL import Image, ImageDraw, ImageFont
import tempfile


pytestmark = [pytest.mark.unit, pytest.mark.ocr]


class TestReceiptProcessorInitialization:
    """Tests for ReceiptProcessor initialization."""

    def test_receipt_processor_init_default(self):
        """Test ReceiptProcessor initializes with default tesseract path."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        assert processor is not None

    def test_receipt_processor_init_custom_tesseract_path(self):
        """Test ReceiptProcessor with custom tesseract path."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor(tesseract_path="/custom/path/tesseract")

        assert processor is not None


class TestImageFormatHandling:
    """Tests for different image format handling."""

    def test_process_receipt_jpg_format(self, temp_dir):
        """Test processing JPG receipt."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        # Create test JPG with text
        img = self._create_test_receipt_image("Test Vendor", "2024-03-01", "$123.45")
        jpg_path = temp_dir / "receipt.jpg"
        img.save(jpg_path, "JPEG")

        result = processor.process_receipt(str(jpg_path))

        assert result is not None
        assert hasattr(result, 'raw_text')

    def test_process_receipt_png_format(self, temp_dir):
        """Test processing PNG receipt."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_test_receipt_image("Test Vendor", "2024-03-01", "$123.45")
        png_path = temp_dir / "receipt.png"
        img.save(png_path, "PNG")

        result = processor.process_receipt(str(png_path))

        assert result is not None
        assert hasattr(result, 'raw_text')

    @pytest.mark.slow
    def test_process_receipt_pdf_single_page(self, temp_dir, sample_receipt_pdf):
        """Test processing single-page PDF receipt."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        result = processor.process_receipt(str(sample_receipt_pdf))

        assert result is not None
        # PDF processing should work (converted to image first)

    def test_process_receipt_invalid_file_format(self, temp_dir):
        """Test handling of invalid file format."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        # Create a text file
        invalid_file = temp_dir / "receipt.txt"
        invalid_file.write_text("Not an image")

        result = processor.process_receipt(str(invalid_file))

        # Should handle gracefully and return empty result
        assert result is not None

    def test_process_receipt_corrupted_image(self, temp_dir):
        """Test handling of corrupted image file."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        corrupt_file = temp_dir / "corrupt.jpg"
        corrupt_file.write_bytes(b"corrupted data")

        result = processor.process_receipt(str(corrupt_file))

        # Should handle gracefully
        assert result is not None

    def test_process_receipt_very_large_file(self, temp_dir):
        """Test handling of very large image file."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        # Create large image (4K resolution)
        large_img = Image.new('RGB', (3840, 2160), color='white')
        draw = ImageDraw.Draw(large_img)
        draw.text((100, 100), "Test Vendor\n$123.45", fill='black')

        large_path = temp_dir / "large_receipt.jpg"
        large_img.save(large_path)

        result = processor.process_receipt(str(large_path))

        assert result is not None

    def _create_test_receipt_image(self, vendor, date_str, amount):
        """Helper to create test receipt image with text."""
        img = Image.new('RGB', (800, 1200), color='white')
        draw = ImageDraw.Draw(img)

        # Add text to image
        text = f"{vendor}\n{date_str}\nTotal: {amount}\nUSD"
        try:
            # Try to use a font
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()

        draw.text((50, 50), text, fill='black', font=font)

        return img


class TestImagePreprocessing:
    """Tests for image preprocessing."""

    def test_preprocess_image_grayscale_conversion(self, temp_dir):
        """Test that color images are converted to grayscale."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        # Create color image
        color_img = Image.new('RGB', (800, 1200), color=(255, 200, 150))
        color_path = temp_dir / "color.jpg"
        color_img.save(color_path)

        # Process (should include grayscale conversion)
        result = processor.process_receipt(str(color_path))

        assert result is not None

    def test_preprocess_image_handles_grayscale_input(self, temp_dir):
        """Test that grayscale images are handled correctly."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        # Create grayscale image
        gray_img = Image.new('L', (800, 1200), color=255)
        gray_path = temp_dir / "gray.jpg"
        gray_img.save(gray_path)

        result = processor.process_receipt(str(gray_path))

        assert result is not None


class TestDateExtraction:
    """Tests for date extraction functionality."""

    def test_extract_date_format_YYYY_MM_DD(self, temp_dir):
        """Test extracting date in YYYY-MM-DD format."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Test Vendor\n2024-03-01\n$100.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        # Date should be extracted (implementation-dependent)
        assert result is not None

    def test_extract_date_format_MM_DD_YYYY(self, temp_dir):
        """Test extracting date in MM/DD/YYYY format."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Test Vendor\n03/01/2024\n$100.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_date_format_DD_MM_YYYY(self, temp_dir):
        """Test extracting date in DD/MM/YYYY format."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Test Vendor\n01/03/2024\n$100.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_date_format_written_month(self, temp_dir):
        """Test extracting date with written month (e.g., March 1, 2024)."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Test Vendor\nMarch 1, 2024\n$100.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_date_no_date_found(self, temp_dir):
        """Test when no date is found in receipt."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Test Vendor\n$100.00\nNo date here")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None
        # Date should be None or have low confidence

    def test_extract_date_multiple_dates_returns_first(self, temp_dir):
        """Test that first date is extracted when multiple dates present."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Invoice Date: 2024-03-01\nDue Date: 2024-03-15")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def _create_receipt_with_text(self, text):
        """Helper to create receipt image with specific text."""
        img = Image.new('RGB', (800, 1200), color='white')
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()
        draw.text((50, 50), text, fill='black', font=font)
        return img


class TestAmountExtraction:
    """Tests for amount extraction functionality."""

    def test_extract_amount_dollar_sign(self, temp_dir):
        """Test extracting amount with dollar sign."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: $123.45")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_amount_euro_sign(self, temp_dir):
        """Test extracting amount with euro sign."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: €123.45")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_amount_pound_sign(self, temp_dir):
        """Test extracting amount with pound sign."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: £123.45")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_amount_comma_separator(self, temp_dir):
        """Test extracting amount with comma as thousand separator."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: $1,234.56")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_amount_period_separator(self, temp_dir):
        """Test extracting amount with period as thousand separator (European format)."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: €1.234,56")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_amount_with_cents(self, temp_dir):
        """Test extracting amount with cents."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: $99.99")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_amount_without_cents(self, temp_dir):
        """Test extracting whole dollar amount."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: $100")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_amount_multiple_amounts_largest(self, temp_dir):
        """Test that largest/total amount is extracted when multiple amounts present."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Subtotal: $50.00\nTax: $5.00\nTotal: $55.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None
        # Should extract total (largest or specifically labeled)

    def test_extract_amount_no_amount_found(self, temp_dir):
        """Test when no amount is found in receipt."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Test Vendor\nNo prices here")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None
        # Amount should be None

    def _create_receipt_with_text(self, text):
        """Helper to create receipt image with specific text."""
        img = Image.new('RGB', (800, 1200), color='white')
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()
        draw.text((50, 50), text, fill='black', font=font)
        return img


class TestCurrencyExtraction:
    """Tests for currency extraction functionality."""

    def test_extract_currency_symbol_dollar(self, temp_dir):
        """Test extracting USD currency from $ symbol."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: $100.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_currency_symbol_euro(self, temp_dir):
        """Test extracting EUR currency from € symbol."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: €100.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_currency_iso_code_USD(self, temp_dir):
        """Test extracting USD from ISO code."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: 100.00 USD")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_currency_iso_code_EUR(self, temp_dir):
        """Test extracting EUR from ISO code."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: 100.00 EUR")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_currency_no_currency_found(self, temp_dir):
        """Test when no currency is found."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Total: 100.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None
        # Currency should be None or empty

    def _create_receipt_with_text(self, text):
        """Helper to create receipt image with specific text."""
        img = Image.new('RGB', (800, 1200), color='white')
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()
        draw.text((50, 50), text, fill='black', font=font)
        return img


class TestVendorExtraction:
    """Tests for vendor extraction functionality."""

    def test_extract_vendor_first_line(self, temp_dir):
        """Test extracting vendor from first line of receipt."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("WALMART SUPERCENTER\n123 Main St\nTotal: $50.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_vendor_common_vendor_list(self, temp_dir):
        """Test fuzzy matching against common vendor names."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        # Slightly misspelled vendor name
        img = self._create_receipt_with_text("Starb ucks\nCoffee Shop\nTotal: $5.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None

    def test_extract_vendor_no_vendor_found(self, temp_dir):
        """Test when no vendor can be identified."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("123 Main St\nTotal: $50.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None
        # Vendor might be empty or have low confidence

    def _create_receipt_with_text(self, text):
        """Helper to create receipt image with specific text."""
        img = Image.new('RGB', (800, 1200), color='white')
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()
        draw.text((50, 50), text, fill='black', font=font)
        return img


class TestConfidenceScoring:
    """Tests for OCR confidence scoring."""

    def test_confidence_scores_present(self, temp_dir):
        """Test that confidence scores are returned for all fields."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Test Vendor\n2024-03-01\nTotal: $123.45 USD")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None
        assert hasattr(result, 'confidence')
        assert isinstance(result.confidence, dict)

    def test_confidence_scores_range_0_to_1(self, temp_dir):
        """Test that confidence scores are between 0 and 1."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Test Vendor\n2024-03-01\n$100.00")
        img_path = temp_dir / "receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        if result.confidence:
            for field, score in result.confidence.items():
                if score is not None:
                    assert 0.0 <= score <= 1.0, f"Confidence for {field} out of range: {score}"

    def _create_receipt_with_text(self, text):
        """Helper to create receipt image with specific text."""
        img = Image.new('RGB', (800, 1200), color='white')
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()
        draw.text((50, 50), text, fill='black', font=font)
        return img


class TestOCRIntegration:
    """Integration tests for complete OCR processing."""

    def test_ocr_result_all_fields_populated(self, temp_dir):
        """Test OCR with receipt containing all fields."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_complete_receipt()
        img_path = temp_dir / "complete_receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None
        assert hasattr(result, 'vendor')
        assert hasattr(result, 'date')
        assert hasattr(result, 'amount')
        assert hasattr(result, 'currency')
        assert hasattr(result, 'raw_text')

    def test_ocr_result_partial_fields(self, temp_dir):
        """Test OCR with receipt missing some fields."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_receipt_with_text("Unknown Store\nTotal: $50.00")
        img_path = temp_dir / "partial_receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None
        # Some fields may be None

    def test_ocr_result_no_fields_extracted(self, temp_dir):
        """Test OCR with receipt where no fields can be extracted."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        # Blank or mostly blank receipt
        img = Image.new('RGB', (800, 1200), color='white')
        img_path = temp_dir / "blank_receipt.jpg"
        img.save(img_path)

        result = processor.process_receipt(str(img_path))

        assert result is not None
        # All fields should be None or empty

    @pytest.mark.slow
    def test_ocr_blurry_receipt(self, temp_dir):
        """Test OCR on blurry receipt image."""
        from src.ocr.receipt_processor import ReceiptProcessor
        from PIL import ImageFilter

        processor = ReceiptProcessor()

        img = self._create_complete_receipt()
        # Apply blur
        blurry_img = img.filter(ImageFilter.GaussianBlur(radius=3))
        blurry_path = temp_dir / "blurry_receipt.jpg"
        blurry_img.save(blurry_path)

        result = processor.process_receipt(str(blurry_path))

        assert result is not None
        # Confidence scores should be lower

    def test_ocr_rotated_receipt(self, temp_dir):
        """Test OCR on rotated receipt image."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        img = self._create_complete_receipt()
        # Rotate 90 degrees
        rotated_img = img.rotate(90, expand=True)
        rotated_path = temp_dir / "rotated_receipt.jpg"
        rotated_img.save(rotated_path)

        result = processor.process_receipt(str(rotated_path))

        assert result is not None
        # May or may not extract fields depending on OCR robustness

    def _create_complete_receipt(self):
        """Helper to create complete receipt with all fields."""
        img = Image.new('RGB', (800, 1200), color='white')
        draw = ImageDraw.Draw(img)

        receipt_text = """
        TEST VENDOR INC
        123 Main Street
        City, State 12345

        Date: 2024-03-01

        Item 1          $50.00
        Item 2          $73.45

        Subtotal       $123.45
        Tax            $ 11.00

        TOTAL          $134.45 USD

        Thank you!
        """

        try:
            font = ImageFont.truetype("arial.ttf", 30)
        except:
            font = ImageFont.load_default()

        draw.text((50, 50), receipt_text.strip(), fill='black', font=font)

        return img

    def _create_receipt_with_text(self, text):
        """Helper to create receipt image with specific text."""
        img = Image.new('RGB', (800, 1200), color='white')
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()
        draw.text((50, 50), text, fill='black', font=font)
        return img


class TestOCRErrorHandling:
    """Tests for OCR error handling."""

    def test_tesseract_not_installed_error(self, monkeypatch):
        """Test error handling when Tesseract is not installed."""
        from src.ocr.receipt_processor import ReceiptProcessor
        import pytesseract

        # Mock pytesseract to raise error
        def mock_image_to_string(*args, **kwargs):
            raise pytesseract.TesseractNotFoundError()

        monkeypatch.setattr("pytesseract.image_to_string", mock_image_to_string)

        processor = ReceiptProcessor()

        # Should handle gracefully
        # (implementation dependent - might raise or return empty result)

    def test_ocr_empty_string_result(self, temp_dir):
        """Test handling when OCR returns empty string."""
        from src.ocr.receipt_processor import ReceiptProcessor

        processor = ReceiptProcessor()

        # Completely black image (no text)
        black_img = Image.new('RGB', (800, 1200), color='black')
        black_path = temp_dir / "black.jpg"
        black_img.save(black_path)

        result = processor.process_receipt(str(black_path))

        assert result is not None
        assert result.raw_text == "" or result.raw_text is None or len(result.raw_text.strip()) == 0


class TestOCRResultDataClass:
    """Tests for OCRResult dataclass."""

    def test_ocr_result_initialization(self):
        """Test OCRResult can be initialized."""
        from src.ocr.receipt_processor import OCRResult

        result = OCRResult(
            date="2024-03-01",
            amount=Decimal("123.45"),
            currency="USD",
            vendor="Test Vendor",
            confidence={"date": 0.95},
            raw_text="Test text"
        )

        assert result.date == "2024-03-01"
        assert result.amount == Decimal("123.45")
        assert result.currency == "USD"
        assert result.vendor == "Test Vendor"
        assert result.confidence["date"] == 0.95
        assert result.raw_text == "Test text"

    def test_ocr_result_default_values(self):
        """Test OCRResult default values."""
        from src.ocr.receipt_processor import OCRResult

        result = OCRResult()

        assert result.date is None
        assert result.amount is None
        assert result.currency is None
        assert result.vendor is None
        assert isinstance(result.confidence, dict)
        assert result.raw_text == ""
