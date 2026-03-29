"""Run OCR pipeline against all test images and compare with expected values."""
import sys
sys.path.insert(0, "/Users/samuele/Documents/PayPT")

from pathlib import Path
from src.ocr.engine import OCREngine
from src.ocr.extractor import FieldExtractor

EXPECTED = {
    "TEST1.png": {"date": "2023-10-26", "amount": "3097.50", "currency": "USD", "vendor": "SampleCo Solutions"},
    "TEST2.png": {"date": "2023-10-20", "amount": "6150.75", "currency": "USD", "vendor": "Apex Supplies Ltd."},
    "TEST3.png": {"date": "2023-11-10", "amount": "4525.00", "currency": "USD", "vendor": "Zenith Marketing Services"},
    "TEST4.png": {"date": "2023-12-01", "amount": "12980.50", "currency": "USD", "vendor": "Skyline Logistics"},
    "TEST5.png": {"date": "2023-11-05", "amount": "1979.50", "currency": "USD", "vendor": "Global Consultants Inc."},
    "TEST6.png": {"date": "2024-01-24", "amount": "1800.00", "currency": "USD", "vendor": "Aurora Graphics"},
}

engine = OCREngine()
test_dir = Path("/Users/samuele/Documents/PayPT/testOCR")

total_fields = 0
correct_fields = 0

for filename, expected in EXPECTED.items():
    filepath = test_dir / filename
    print(f"\n{'='*60}")
    print(f"  {filename}")
    print(f"{'='*60}")

    result = engine.process_file(filepath)

    # Show raw OCR text (first 500 chars)
    print(f"\n--- Raw OCR text (first 500 chars) ---")
    print(result.raw_text[:500])
    print("...")

    # Compare fields
    fields = {
        "date": result.date,
        "amount": str(result.amount) if result.amount else None,
        "currency": result.currency,
        "vendor": result.vendor,
    }

    print(f"\n--- Field Comparison ---")
    for field_name, extracted in fields.items():
        exp = expected[field_name]
        match = False
        if extracted and exp:
            # Flexible matching
            if field_name == "vendor":
                match = exp.lower()[:15] in (extracted or "").lower() or (extracted or "").lower()[:15] in exp.lower()
            elif field_name == "amount":
                match = extracted == exp
            else:
                match = extracted == exp

        status = "OK" if match else "MISS"
        total_fields += 1
        if match:
            correct_fields += 1
        print(f"  {field_name:10s}: expected={exp:30s}  got={str(extracted):30s}  [{status}]")

print(f"\n{'='*60}")
print(f"  TOTAL: {correct_fields}/{total_fields} fields correct ({100*correct_fields/total_fields:.0f}%)")
print(f"{'='*60}")
