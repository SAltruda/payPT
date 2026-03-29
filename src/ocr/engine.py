from __future__ import annotations

import logging
from collections.abc import Callable
from pathlib import Path

import fitz  # PyMuPDF
import pytesseract
from PIL import Image

from src.models.expense import OCRResult
from src.ocr.extractor import FieldExtractor
from src.ocr.preprocessor import ImagePreprocessor

logger = logging.getLogger(__name__)


class OCREngine:
    """Orchestrates the full OCR pipeline: file → images → preprocess → Tesseract → extract fields."""

    TESSERACT_CONFIG = "--psm 3 --oem 3"
    PDF_DPI = 300

    def __init__(self) -> None:
        self.preprocessor = ImagePreprocessor()
        self.extractor = FieldExtractor()

    @staticmethod
    def check_tesseract() -> bool:
        """Check if Tesseract is available. Returns True if found."""
        try:
            pytesseract.get_tesseract_version()
            return True
        except pytesseract.TesseractNotFoundError:
            return False

    def process_file(
        self,
        file_path: Path,
        progress_callback: Callable[[int], None] | None = None,
    ) -> OCRResult:
        """Process a receipt file and extract fields.

        Args:
            file_path: Path to PDF, JPG, or PNG file.
            progress_callback: Optional callback with progress percentage (0-100).
        """
        logger.info("Processing file: %s", file_path.name)
        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            images = self._pdf_to_images(file_path)
        elif suffix in (".jpg", ".jpeg", ".png"):
            images = [Image.open(file_path)]
        else:
            raise ValueError(f"Unsupported file type: {suffix}")

        total_pages = len(images)
        all_text = []

        for i, image in enumerate(images):
            page_text = self._process_image(image)
            all_text.append(page_text)

            if progress_callback:
                progress_callback(int((i + 1) / total_pages * 100))

            logger.debug("Page %d/%d processed (%d chars)", i + 1, total_pages, len(page_text))

        combined_text = "\n---PAGE BREAK---\n".join(all_text)
        result = self.extractor.extract_all(combined_text)
        result.page_count = total_pages

        logger.info(
            "OCR complete: %d pages, confidence=%.0f%%, fields=%s",
            total_pages,
            result.confidence * 100,
            {
                "date": result.date,
                "amount": str(result.amount) if result.amount else None,
                "currency": result.currency,
                "vendor": result.vendor,
            },
        )

        return result

    def _process_image(self, image: Image.Image) -> str:
        """Preprocess image and run Tesseract OCR."""
        processed = self.preprocessor.preprocess(image)
        text = pytesseract.image_to_string(processed, config=self.TESSERACT_CONFIG)
        return text

    def _pdf_to_images(self, pdf_path: Path) -> list[Image.Image]:
        """Convert PDF pages to PIL Images at 300 DPI."""
        images = []
        doc = fitz.open(str(pdf_path))
        try:
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                pix = page.get_pixmap(dpi=self.PDF_DPI)
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                images.append(img)
                logger.debug("PDF page %d rendered at %d DPI (%dx%d)", page_num + 1, self.PDF_DPI, pix.width, pix.height)
        finally:
            doc.close()
        return images
