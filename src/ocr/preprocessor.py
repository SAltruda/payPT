from __future__ import annotations

import logging

from PIL import Image, ImageOps

logger = logging.getLogger(__name__)


class ImagePreprocessor:
    """Pillow-based image pre-processing pipeline for OCR."""

    MAX_SIZE = 3000
    BINARIZE_THRESHOLD = 128

    @staticmethod
    def resize(image: Image.Image, max_size: int = 3000) -> Image.Image:
        """Resize so longest side is at most max_size pixels."""
        w, h = image.size
        longest = max(w, h)
        if longest <= max_size:
            return image
        scale = max_size / longest
        new_w = int(w * scale)
        new_h = int(h * scale)
        resized = image.resize((new_w, new_h), Image.LANCZOS)
        logger.debug("Resized %dx%d → %dx%d", w, h, new_w, new_h)
        return resized

    @staticmethod
    def to_grayscale(image: Image.Image) -> Image.Image:
        """Convert image to grayscale."""
        return image.convert("L")

    @staticmethod
    def enhance_contrast(image: Image.Image) -> Image.Image:
        """Apply auto-contrast to improve text visibility."""
        return ImageOps.autocontrast(image, cutoff=2)

    @staticmethod
    def binarize(image: Image.Image, threshold: int = 128) -> Image.Image:
        """Binarize image using a threshold. Returns grayscale mode for Tesseract."""
        binary = image.point(lambda x: 255 if x > threshold else 0)
        return binary.convert("L")

    def preprocess(self, image: Image.Image) -> Image.Image:
        """Full pipeline: resize → grayscale → contrast → binarize."""
        image = self.resize(image, self.MAX_SIZE)
        image = self.to_grayscale(image)
        image = self.enhance_contrast(image)
        image = self.binarize(image, self.BINARIZE_THRESHOLD)
        return image
