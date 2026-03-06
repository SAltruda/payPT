"""Receipt OCR processing for PayPT."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from difflib import SequenceMatcher, get_close_matches
from pathlib import Path
from typing import Any
import logging
import re

from PIL import Image, ImageOps
import pytesseract

try:
    from pdf2image import convert_from_path
except Exception:  # pragma: no cover - optional runtime dependency
    convert_from_path = None

try:
    import pypdfium2 as pdfium
except Exception:  # pragma: no cover - optional runtime dependency
    pdfium = None

try:
    import cv2
    import numpy as np
except Exception:  # pragma: no cover - optional runtime dependency
    cv2 = None
    np = None


LOGGER = logging.getLogger(__name__)


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf"}
OCR_CONFIG = "--oem 3 --psm 6"

SYMBOL_TO_CURRENCY = {
    "$": "USD",
    "€": "EUR",
    "£": "GBP",
}

KNOWN_CURRENCIES = {
    "USD",
    "EUR",
    "GBP",
    "CHF",
    "AUD",
    "CAD",
    "JPY",
    "CNY",
}

COMMON_VENDORS = [
    "Walmart",
    "Starbucks",
    "Amazon",
    "Costco",
    "Target",
    "McDonalds",
    "Subway",
    "Shell",
    "Uber",
    "Lyft",
    "Tesco",
    "Carrefour",
    "Aldi",
    "Lidl",
    "Cafe",
    "Tech Store",
    "Apple",
    "Microsoft",
    "Best Buy",
]

DATE_PATTERNS: tuple[tuple[str, float], ...] = (
    (r"\b(?P<y>\d{4})[-/.](?P<m>0?[1-9]|1[0-2])[-/.](?P<d>0?[1-9]|[12]\d|3[01])\b", 0.95),
    (r"\b(?P<a>0?[1-9]|[12]\d|3[01])[/-](?P<b>0?[1-9]|1[0-2])[/-](?P<y>\d{4})\b", 0.85),
    (r"\b(?P<a>0?[1-9]|1[0-2])[/-](?P<b>0?[1-9]|[12]\d|3[01])[/-](?P<y>\d{4})\b", 0.85),
    (
        r"\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|"
        r"jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|"
        r"nov(?:ember)?|dec(?:ember)?)\s+\d{1,2},?\s+\d{4}\b",
        0.8,
    ),
)

AMOUNT_PATTERN = re.compile(
    r"(?P<prefix>[$€£]|(?:USD|EUR|GBP|CHF|AUD|CAD|JPY|CNY)\b)?\s*"
    r"(?P<number>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})|\d+(?:[.,]\d{2})?)"
    r"\s*(?P<suffix>[$€£]|\b(?:USD|EUR|GBP|CHF|AUD|CAD|JPY|CNY)\b)?",
    re.IGNORECASE,
)


@dataclass(slots=True)
class OCRResult:
    """Structured OCR extraction output."""

    date: str | None = None
    amount: Decimal | None = None
    currency: str | None = None
    vendor: str | None = None
    confidence: dict[str, float] = field(
        default_factory=lambda: {"date": 0.0, "amount": 0.0, "currency": 0.0, "vendor": 0.0}
    )
    raw_text: str = ""


class ReceiptProcessor:
    """Extract structured receipt fields from local files using Tesseract OCR."""

    def __init__(self, tesseract_path: str | None = None, poppler_path: str | None = None) -> None:
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        self.poppler_path = poppler_path

    def process_receipt(self, file_path: str | Path) -> OCRResult:
        """Process a receipt file and return structured extraction results."""
        path = Path(file_path)
        if not path.exists() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            return OCRResult()

        try:
            image = self._load_image(path)
            if image is None:
                return OCRResult()

            processed = self._preprocess_image(image)
            raw_text, base_ocr_conf = self._run_best_ocr(processed)

            if not raw_text.strip():
                return OCRResult(raw_text="")

            date_value, date_signal = self._extract_date(raw_text)
            amount_value, amount_signal, amount_context = self._extract_amount(raw_text)
            currency_value, currency_signal = self._extract_currency(raw_text, amount_context)
            vendor_value, vendor_signal = self._extract_vendor(raw_text)

            confidence = self._build_confidence(
                base_ocr_conf=base_ocr_conf,
                date_signal=date_signal,
                amount_signal=amount_signal,
                currency_signal=currency_signal,
                vendor_signal=vendor_signal,
                has_date=date_value is not None,
                has_amount=amount_value is not None,
                has_currency=currency_value is not None,
                has_vendor=vendor_value is not None,
            )

            return OCRResult(
                date=date_value,
                amount=amount_value,
                currency=currency_value,
                vendor=vendor_value,
                confidence=confidence,
                raw_text=raw_text.strip(),
            )
        except Exception as exc:  # pragma: no cover - defensive catch for runtime instability
            LOGGER.warning("Receipt OCR processing failed for %s: %s", path, exc)
            return OCRResult()

    def _load_image(self, path: Path) -> Image.Image | None:
        """Load supported image/PDF input and return the first page as PIL image."""
        if path.suffix.lower() == ".pdf":
            return self._load_pdf_page(path)

        try:
            with Image.open(path) as img:
                return ImageOps.exif_transpose(img).convert("RGB")
        except Exception as exc:
            LOGGER.info("Failed to load image %s: %s", path, exc)
            return None

    def _load_pdf_page(self, path: Path) -> Image.Image | None:
        """Convert first PDF page to image via pdf2image/pdfium, with Pillow fallback."""
        if convert_from_path is not None:
            try:
                pages = convert_from_path(
                    str(path),
                    dpi=300,
                    first_page=1,
                    last_page=1,
                    poppler_path=self.poppler_path,
                )
                if pages:
                    return pages[0].convert("RGB")
            except Exception as exc:
                LOGGER.info("pdf2image conversion failed for %s: %s", path, exc)

        if pdfium is not None:
            try:
                document = pdfium.PdfDocument(str(path))
                try:
                    if len(document) > 0:
                        page = document.get_page(0)
                        try:
                            bitmap = page.render(scale=300 / 72.0)
                            return bitmap.to_pil().convert("RGB")
                        finally:
                            page.close()
                finally:
                    document.close()
            except Exception as exc:
                LOGGER.info("pypdfium2 conversion failed for %s: %s", path, exc)

        try:
            with Image.open(path) as img:
                return ImageOps.exif_transpose(img).convert("RGB")
        except Exception:
            return None

    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """Apply grayscale conversion and thresholding for OCR readability."""
        gray = ImageOps.grayscale(image)

        if cv2 is not None and np is not None:
            try:
                arr = np.array(gray)
                arr = cv2.GaussianBlur(arr, (3, 3), 0)
                _, binary = cv2.threshold(arr, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                return Image.fromarray(binary)
            except Exception as exc:
                LOGGER.debug("OpenCV preprocessing fallback to PIL: %s", exc)

        # PIL fallback thresholding.
        histogram = gray.histogram()
        total = sum(histogram)
        weighted = sum(idx * count for idx, count in enumerate(histogram))
        threshold = int(weighted / total) if total else 180
        threshold = max(90, min(200, threshold))
        return gray.point(lambda px: 255 if px > threshold else 0, mode="1").convert("L")

    def _run_best_ocr(self, image: Image.Image) -> tuple[str, float]:
        """Try OCR across orthogonal rotations and keep the most reliable output."""
        best_text = ""
        best_conf = 0.0
        best_score = -1.0

        for angle in (0, 90, 180, 270):
            candidate = image if angle == 0 else image.rotate(angle, expand=True, fillcolor=255)
            text, conf = self._run_ocr(candidate)
            normalized = self._normalize_whitespace(text)
            score = (conf * 0.75) + (min(len(normalized), 200) / 200.0 * 0.25)
            if score > best_score:
                best_text = normalized
                best_conf = conf
                best_score = score

        return best_text, max(0.0, min(1.0, best_conf))

    def _run_ocr(self, image: Image.Image) -> tuple[str, float]:
        """Run pytesseract text and confidence extraction."""
        try:
            text = pytesseract.image_to_string(image, config=OCR_CONFIG) or ""
            conf_data: dict[str, list[Any]] = pytesseract.image_to_data(
                image,
                config=OCR_CONFIG,
                output_type=pytesseract.Output.DICT,
            )
        except pytesseract.TesseractNotFoundError:
            LOGGER.warning("Tesseract binary not found. Returning empty OCR result.")
            return "", 0.0
        except Exception as exc:
            LOGGER.info("Tesseract OCR call failed: %s", exc)
            return "", 0.0

        conf_values: list[float] = []
        for raw_conf in conf_data.get("conf", []):
            try:
                value = float(raw_conf)
            except (TypeError, ValueError):
                continue
            if value >= 0:
                conf_values.append(value)

        avg_conf = (sum(conf_values) / len(conf_values) / 100.0) if conf_values else 0.0
        return text, max(0.0, min(1.0, avg_conf))

    def _extract_date(self, text: str) -> tuple[str | None, float]:
        """Extract date in supported formats and normalize to YYYY-MM-DD."""
        lowered = text.lower()
        for pattern, signal in DATE_PATTERNS:
            regex = re.compile(pattern, re.IGNORECASE)
            match = regex.search(text)
            if not match:
                continue

            try:
                if "y" in match.groupdict() and "m" in match.groupdict() and "d" in match.groupdict():
                    year = int(match.group("y"))
                    month = int(match.group("m"))
                    day = int(match.group("d"))
                    return f"{year:04d}-{month:02d}-{day:02d}", signal

                if "a" in match.groupdict() and "b" in match.groupdict():
                    a = int(match.group("a"))
                    b = int(match.group("b"))
                    year = int(match.group("y"))

                    # Heuristic for ambiguous slashed dates:
                    # prefer DD/MM with common EU signals, otherwise MM/DD.
                    eu_hint = any(token in lowered for token in ("eur", "gbp", "chf", "€", "£", "vat"))
                    if a > 12:
                        day, month = a, b
                    elif b > 12:
                        month, day = a, b
                    elif eu_hint:
                        day, month = a, b
                    else:
                        month, day = a, b

                    return f"{year:04d}-{month:02d}-{day:02d}", signal

                # Written month format.
                parsed = self._parse_written_month(match.group(0))
                if parsed:
                    return parsed, signal
            except ValueError:
                continue

        return None, 0.0

    def _parse_written_month(self, value: str) -> str | None:
        month_map = {
            "jan": 1,
            "feb": 2,
            "mar": 3,
            "apr": 4,
            "may": 5,
            "jun": 6,
            "jul": 7,
            "aug": 8,
            "sep": 9,
            "oct": 10,
            "nov": 11,
            "dec": 12,
        }
        match = re.search(
            r"(?P<month>[A-Za-z]+)\s+(?P<day>\d{1,2}),?\s+(?P<year>\d{4})",
            value,
            re.IGNORECASE,
        )
        if not match:
            return None
        month_key = match.group("month")[:3].lower()
        month = month_map.get(month_key)
        if month is None:
            return None

        day = int(match.group("day"))
        year = int(match.group("year"))
        if not (1 <= day <= 31):
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"

    def _extract_amount(self, text: str) -> tuple[Decimal | None, float, dict[str, str | None]]:
        """Extract best amount candidate with preference for TOTAL-like lines."""
        best_value: Decimal | None = None
        best_signal = 0.0
        best_context: dict[str, str | None] = {"symbol": None, "code": None}

        for line in self._text_lines(text):
            lowered = line.lower()
            line_has_total = bool(re.search(r"\b(grand\s*total|total|amount\s*due)\b", lowered))
            line_has_subtotal = bool(re.search(r"\b(subtotal|tax|tip|vat|service)\b", lowered))

            for match in AMOUNT_PATTERN.finditer(line):
                number_text = match.group("number")
                parsed = self._parse_decimal(number_text)
                if parsed is None:
                    continue

                prefix = (match.group("prefix") or "").upper()
                suffix = (match.group("suffix") or "").upper()
                symbol = None
                code = None
                for token in (prefix, suffix):
                    if token in SYMBOL_TO_CURRENCY:
                        symbol = token
                    elif token in KNOWN_CURRENCIES:
                        code = token

                signal = 0.45
                if line_has_total:
                    signal += 0.4
                if line_has_subtotal and not line_has_total:
                    signal -= 0.2
                if symbol or code:
                    signal += 0.15
                if re.search(r"[.,]\d{2}\b", number_text):
                    signal += 0.1

                signal = max(0.0, min(1.0, signal))

                if best_value is None:
                    best_value = parsed
                    best_signal = signal
                    best_context = {"symbol": symbol, "code": code}
                    continue

                if signal > best_signal + 1e-9:
                    best_value = parsed
                    best_signal = signal
                    best_context = {"symbol": symbol, "code": code}
                    continue

                # Tie-breaker: prefer larger amount.
                if abs(signal - best_signal) <= 0.05 and parsed > best_value:
                    best_value = parsed
                    best_signal = signal
                    best_context = {"symbol": symbol, "code": code}

        return best_value, best_signal if best_value is not None else 0.0, best_context

    def _parse_decimal(self, token: str) -> Decimal | None:
        value = token.strip()
        if not value:
            return None

        comma_pos = value.rfind(",")
        dot_pos = value.rfind(".")

        if comma_pos != -1 and dot_pos != -1:
            decimal_sep = "," if comma_pos > dot_pos else "."
            thousands_sep = "." if decimal_sep == "," else ","
            normalized = value.replace(thousands_sep, "").replace(decimal_sep, ".")
        elif comma_pos != -1:
            # If trailing group has 2 digits, comma is decimal, else thousands separator.
            trailing = value[comma_pos + 1 :]
            if len(trailing) == 2 and trailing.isdigit():
                normalized = value.replace(".", "").replace(",", ".")
            else:
                normalized = value.replace(",", "")
        elif dot_pos != -1:
            trailing = value[dot_pos + 1 :]
            if len(trailing) == 2 and trailing.isdigit():
                normalized = value.replace(",", "")
            else:
                normalized = value.replace(".", "")
        else:
            normalized = value

        try:
            decimal_value = Decimal(normalized)
        except (InvalidOperation, ValueError):
            return None
        if decimal_value <= 0:
            return None
        return decimal_value.quantize(Decimal("0.01"))

    def _extract_currency(
        self,
        text: str,
        amount_context: dict[str, str | None],
    ) -> tuple[str | None, float]:
        """Extract currency from amount context first, then full OCR text."""
        symbol = amount_context.get("symbol")
        code = amount_context.get("code")
        if symbol in SYMBOL_TO_CURRENCY:
            return SYMBOL_TO_CURRENCY[symbol], 0.95
        if code in KNOWN_CURRENCIES:
            return code, 0.9

        for symbol_token, iso in SYMBOL_TO_CURRENCY.items():
            if symbol_token in text:
                return iso, 0.8

        iso_match = re.search(r"\b(USD|EUR|GBP|CHF|AUD|CAD|JPY|CNY)\b", text, re.IGNORECASE)
        if iso_match:
            return iso_match.group(1).upper(), 0.85

        return None, 0.0

    def _extract_vendor(self, text: str) -> tuple[str | None, float]:
        """Extract vendor from first meaningful line with fuzzy vendor fallback."""
        lines = self._text_lines(text)
        if not lines:
            return None, 0.0

        for line in lines:
            cleaned = self._clean_vendor_candidate(line)
            if not cleaned:
                continue

            fuzzy = self._fuzzy_vendor(cleaned)
            if fuzzy:
                ratio = SequenceMatcher(None, cleaned.lower(), fuzzy.lower()).ratio()
                return fuzzy, max(0.7, ratio)
            return cleaned, 0.75

        # Final fallback: fuzzy match against combined text.
        combined = " ".join(lines)
        fallback = self._fuzzy_vendor(combined)
        if fallback:
            return fallback, 0.6

        return None, 0.0

    def _clean_vendor_candidate(self, line: str) -> str | None:
        cleaned = re.sub(r"\s+", " ", line).strip(" -:|")
        if not cleaned:
            return None

        lowered = cleaned.lower()
        if len(cleaned) < 2:
            return None
        if re.fullmatch(r"[\d\s/.,:-]+", cleaned):
            return None
        if re.search(r"\b(total|subtotal|tax|amount|date|invoice|receipt|thank)\b", lowered):
            return None
        if re.search(r"^\d{1,5}\b", cleaned):
            return None

        return cleaned[:80]

    def _fuzzy_vendor(self, value: str) -> str | None:
        normalized = re.sub(r"[^a-z0-9]", "", value.lower())
        if not normalized:
            return None

        vendor_norm_map = {re.sub(r"[^a-z0-9]", "", v.lower()): v for v in COMMON_VENDORS}
        direct = get_close_matches(normalized, list(vendor_norm_map.keys()), n=1, cutoff=0.72)
        if direct:
            return vendor_norm_map[direct[0]]

        # Token-wise fuzzy fallback for OCR split artifacts, e.g. "Starb ucks".
        compact_tokens = "".join(re.findall(r"[a-z0-9]+", value.lower()))
        token_match = get_close_matches(compact_tokens, list(vendor_norm_map.keys()), n=1, cutoff=0.72)
        if token_match:
            return vendor_norm_map[token_match[0]]

        return None

    def _build_confidence(
        self,
        *,
        base_ocr_conf: float,
        date_signal: float,
        amount_signal: float,
        currency_signal: float,
        vendor_signal: float,
        has_date: bool,
        has_amount: bool,
        has_currency: bool,
        has_vendor: bool,
    ) -> dict[str, float]:
        """Blend OCR reliability with per-field extraction signal into [0, 1]."""

        def blend(signal: float, present: bool) -> float:
            if not present:
                return 0.0
            score = (0.35 * base_ocr_conf) + (0.65 * signal)
            return round(max(0.0, min(1.0, score)), 3)

        return {
            "date": blend(date_signal, has_date),
            "amount": blend(amount_signal, has_amount),
            "currency": blend(currency_signal, has_currency),
            "vendor": blend(vendor_signal, has_vendor),
        }

    def _text_lines(self, text: str) -> list[str]:
        return [line.strip() for line in text.splitlines() if line and line.strip()]

    def _normalize_whitespace(self, text: str) -> str:
        if not text:
            return ""
        return "\n".join(line.strip() for line in text.splitlines() if line.strip())
