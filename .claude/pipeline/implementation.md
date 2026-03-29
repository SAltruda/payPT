# Implementation Plan: PayPT

## 1. Overview

Build a local-first desktop expense tracker in Python/PyQt6 with Tesseract OCR, file-per-entry JSON storage in a Dropbox-synced folder. Implementation follows a bottom-up approach: data model → infrastructure (config, storage, OCR) → UI → integration → polish.

**Key constraint**: Run from Python for now. No packaging step. Tesseract must be pre-installed on the system.

## 2. Technology Stack (Confirmed)

| Component | Technology | Version |
|-----------|-----------|---------|
| Language | Python | 3.10+ |
| GUI | PyQt6 | ≥6.6.0 |
| OCR | pytesseract | ≥0.3.10 |
| Image processing | Pillow | ≥10.0.0 |
| PDF rendering | PyMuPDF (fitz) | ≥1.24.0 |
| Data format | JSON (stdlib) | — |
| Threading | QThread (PyQt6) | — |
| Logging | logging (stdlib) | — |

## 3. Project / Directory Structure

```
PayPT/
├── main.py                        # Entry point
├── requirements.txt               # pip dependencies
├── pyproject.toml                 # Project metadata
├── .gitignore
├── paypt_requirements.txt         # Original spec (keep)
├── src/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── expense.py             # Expense, PaymentMethod, OCRResult
│   ├── config/
│   │   ├── __init__.py
│   │   └── config_manager.py      # ConfigManager
│   ├── ocr/
│   │   ├── __init__.py
│   │   ├── engine.py              # OCREngine
│   │   ├── preprocessor.py        # ImagePreprocessor
│   │   └── extractor.py           # FieldExtractor
│   ├── storage/
│   │   ├── __init__.py
│   │   └── storage_manager.py     # StorageManager
│   └── ui/
│       ├── __init__.py
│       ├── main_window.py         # MainWindow
│       ├── expense_form.py        # ExpenseForm + OCRWorker
│       ├── history_table.py       # HistoryTable + filters
│       ├── setup_dialog.py        # SetupDialog (first-launch)
│       └── dialogs.py             # Confirmation/warning dialogs
├── tests/
│   ├── __init__.py
│   ├── fixtures/                  # Test receipt images
│   │   └── sample_receipt.png     # Generated synthetic receipt for testing
│   ├── test_models.py
│   ├── test_config.py
│   ├── test_storage.py
│   └── test_ocr.py
└── .claude/
    └── pipeline/                  # Design artifacts (not shipped)
```

## 4. Phases and Milestones

---

### Phase 1: Project Scaffolding + Data Models + Config

- **Goal**: Runnable project with data model and config management that can detect first launch and persist settings.
- **Prerequisites**: None
- **Estimated effort**: S (Small)

**Expanded tasks**:

#### 1.1 Project scaffolding (~15 min)
- [ ] Create `requirements.txt` with: `PyQt6>=6.6.0`, `pytesseract>=0.3.10`, `Pillow>=10.0.0`, `PyMuPDF>=1.24.0`
- [ ] Create `pyproject.toml` with project metadata, python ≥3.10
- [ ] Create `.gitignore`: `__pycache__/`, `*.py[cod]`, `*.egg-info/`, `dist/`, `build/`, `venv/`, `.venv/`, `.DS_Store`, `config.json`
- [ ] Create all `__init__.py` files: `src/`, `src/models/`, `src/config/`, `src/ocr/`, `src/storage/`, `src/ui/`, `tests/`
- [ ] Create minimal `main.py` — imports and prints "PayPT starting" (placeholder)

#### 1.2 Expense model (~30 min)
- [ ] Create `src/models/expense.py`
- [ ] Implement `PaymentMethod(str, Enum)` with 3 values: `COMPANY_CREDIT_CARD = "Company Credit Card"`, `BANK_ACCOUNT = "Bank Account"`, `PERSONAL_CARD = "Personal Card"`
- [ ] Implement `OCRResult` dataclass: `date: str | None`, `amount: Decimal | None`, `currency: str | None`, `vendor: str | None`, `raw_text: str`, `confidence: float`, `page_count: int`
- [ ] Implement `Expense` dataclass with fields: `id: str` (UUID4), `payer_name: str`, `transaction_date: str` (YYYY-MM-DD), `amount: Decimal`, `currency: str`, `vendor: str`, `description: str`, `payment_method: PaymentMethod`, `receipt_filename: str`, `json_filename: str`, `created_at: str` (ISO 8601), `updated_at: str` (ISO 8601)
- [ ] Implement `Expense.to_dict() → dict` — serialize with `str(amount)` for Decimal, `payment_method.value` for enum
- [ ] Implement `Expense.from_dict(data: dict) → Expense` — deserialize with `Decimal(data["amount"])`, `PaymentMethod(data["payment_method"])`
- [ ] Implement `Expense.from_json_file(path: Path) → Expense` — read file, parse JSON, call `from_dict()`

#### 1.3 Config manager (~30 min)
- [ ] Create `src/config/config_manager.py`
- [ ] Implement `ConfigManager.get_config_dir() → Path` — `sys.platform` check: `darwin` → `~/Library/Application Support/PayPT/`, `win32` → `%APPDATA%/PayPT/`, else → `~/.config/PayPT/`
- [ ] Implement `ConfigManager.get_config_path() → Path` — `get_config_dir() / "config.json"`
- [ ] Implement `ConfigManager.is_first_launch() → bool` — `not get_config_path().exists()`
- [ ] Implement `ConfigManager.load() → dict` — read JSON, return `{"dropbox_path": "...", "version": "1.0.0"}`. Return defaults if file missing.
- [ ] Implement `ConfigManager.save(dropbox_path: str) → None` — create dir with `mkdir(parents=True, exist_ok=True)`, write JSON
- [ ] Implement `ConfigManager.get_dropbox_path() → Path` — load config, return `Path(config["dropbox_path"])`
- [ ] Implement `ConfigManager.get_data_dir() → Path` — `get_dropbox_path() / "data"`
- [ ] Implement `ConfigManager.get_receipts_dir() → Path` — `get_dropbox_path() / "receipts"`
- [ ] Implement `ConfigManager.ensure_dirs() → None` — create `data/` and `receipts/` with `mkdir(parents=True, exist_ok=True)`

#### 1.4 Unit tests (~20 min)
- [ ] Create `tests/test_models.py`:
  - Test `Expense.to_dict()` produces expected keys and types
  - Test `Expense.from_dict(expense.to_dict())` round-trip identity
  - Test `from_dict()` with `Decimal` amount round-trip (no float precision loss)
  - Test `PaymentMethod` enum has exactly 3 members
  - Test `Expense.from_json_file()` with a temp file
  - Test `OCRResult` with None fields
- [ ] Create `tests/test_config.py`:
  - Test `is_first_launch()` returns True when no config
  - Test `save()` creates config dir and file
  - Test `is_first_launch()` returns False after save
  - Test `load()` returns saved values
  - Test `get_data_dir()` / `get_receipts_dir()` return correct sub-paths
  - Test `ensure_dirs()` creates directories
  - Use `tmp_path` fixture for isolation

**Definition of Done**:
- [ ] All tests pass with `python -m pytest tests/test_models.py tests/test_config.py -v`
- [ ] `Expense` round-trip preserves Decimal precision
- [ ] `ConfigManager` works on current OS (macOS)

---

### Phase 2: Storage Manager

- **Goal**: Full CRUD for expenses — save, load, update, delete JSON files + receipt file management with correct naming.
- **Prerequisites**: Phase 1 (models + config)
- **Estimated effort**: M (Medium)

**Expanded tasks**:

#### 2.1 File naming utilities (~30 min)
- [ ] Implement `sanitize_filename(text: str) → str` in `src/storage/storage_manager.py`:
  - Strip leading/trailing whitespace
  - Replace spaces with hyphens
  - Remove characters not in `[a-zA-Z0-9_-]`
  - Collapse multiple hyphens to one
  - Truncate to 50 chars
  - Lowercase
- [ ] Implement `generate_json_filename(expense: Expense) → str`:
  - Format: `{compact_timestamp}_{vendor}_{payer}.json`
  - `compact_timestamp` = `created_at` as `YYYYMMDDTHHMMSS`
  - Sanitize vendor and payer
  - If file exists in data/, append `_2`, `_3` etc.
- [ ] Implement `generate_receipt_filename(expense: Expense, extension: str) → str`:
  - Format: `{date}_{vendor}_{payer}.{ext}`
  - `date` = `transaction_date` as `YYYY-MM-DD`
  - Sanitize vendor and payer
  - If file exists in receipts/, append `_2`, `_3` etc.
- [ ] Implement `_validate_path(path: Path, base_dir: Path) → bool`:
  - Resolve both paths, check `path` starts with `base_dir`
  - Blocks `../` traversal

#### 2.2 CRUD operations (~1 hour)
- [ ] Implement `StorageManager.__init__(self, config: ConfigManager)` — store config, call `ensure_dirs()`
- [ ] Implement `save_expense(expense: Expense, receipt_source: Path) → Expense`:
  1. Generate receipt filename from expense + source extension
  2. Copy receipt to `receipts/` with new name (receipt-first write order)
  3. Set `expense.receipt_filename` and `expense.json_filename`
  4. Write JSON to `data/`
  5. Return expense with filenames set
- [ ] Implement `load_all() → list[Expense]`:
  1. List all `.json` files in `data/`
  2. For each: try `Expense.from_json_file()`, catch `JSONDecodeError` and `KeyError`, log warning, skip
  3. Sort by `transaction_date` descending (newest first)
  4. Return list
- [ ] Implement `update_expense(old: Expense, new: Expense, new_receipt: Path | None) → Expense`:
  1. Check if key fields changed (date, vendor, payer_name)
  2. If changed: generate new filenames, rename/move receipt, delete old JSON, write new JSON
  3. If not changed: overwrite existing JSON in place
  4. If `new_receipt` provided: delete old receipt, copy new one with correct name
  5. Update `updated_at` timestamp
  6. Return updated expense
- [ ] Implement `delete_expense(expense: Expense) → None`:
  1. Delete JSON file from `data/` (handle FileNotFoundError silently)
  2. Delete receipt file from `receipts/` (handle FileNotFoundError silently)
- [ ] Implement `check_duplicate(date: str, vendor: str, amount: Decimal) → Expense | None`:
  1. Call `load_all()`
  2. Find first expense where `transaction_date == date` AND `vendor.lower() == vendor.lower()` AND `amount == amount`
  3. Return match or None
- [ ] Implement `detect_conflicts() → list[str]`:
  1. List all files in `data/`
  2. Filter by `"conflicted copy"` in filename (case-insensitive)
  3. Return list of filenames

#### 2.3 Unit tests (~45 min)
- [ ] Create `tests/test_storage.py` using `tmp_path` fixture:
  - Test `sanitize_filename()`: spaces → hyphens, special chars removed, truncation, empty string
  - Test `generate_json_filename()`: correct format, sanitized components
  - Test `generate_receipt_filename()`: correct format, extension preserved
  - Test filename collision: save two expenses with same vendor/payer/date → `_2` suffix
  - Test `save_expense()`: creates both files, JSON content matches, receipt exists
  - Test `load_all()`: returns saved expenses in date order
  - Test `load_all()` with corrupt JSON: skips bad file, returns good ones
  - Test `update_expense()` with unchanged fields: JSON updated in place
  - Test `update_expense()` with changed vendor: both files renamed
  - Test `update_expense()` with new receipt: old receipt deleted, new one saved
  - Test `delete_expense()`: both files removed
  - Test `delete_expense()` with already-missing files: no crash
  - Test `check_duplicate()`: finds match, returns None when no match
  - Test `detect_conflicts()`: finds files with "conflicted copy" in name
  - Test path validation: `../` attempt blocked

**Definition of Done**:
- [ ] All tests pass with `python -m pytest tests/test_storage.py -v`
- [ ] Save creates `data/*.json` + `receipts/*` with correct naming convention
- [ ] Corrupt JSON files don't crash `load_all()`

---

### Phase 3: OCR Engine

- **Goal**: Process receipt images (JPG, PNG, PDF including multi-page) through pre-processing pipeline and Tesseract, extracting date, amount, currency, and vendor.
- **Prerequisites**: Phase 1 (models — OCRResult)
- **Estimated effort**: M (Medium)

**Expanded tasks**:

#### 3.1 Image preprocessor (~45 min)
- [ ] Create `src/ocr/preprocessor.py`
- [ ] Implement `ImagePreprocessor.to_grayscale(image: Image) → Image`:
  - `image.convert("L")`
- [ ] Implement `ImagePreprocessor.enhance_contrast(image: Image) → Image`:
  - `ImageOps.autocontrast(image, cutoff=2)`
- [ ] Implement `ImagePreprocessor.binarize(image: Image, threshold: int = 128) → Image`:
  - `image.point(lambda x: 255 if x > threshold else 0, mode='1')`
  - Convert back to `"L"` mode for Tesseract compatibility
- [ ] Implement `ImagePreprocessor.resize(image: Image, max_size: int = 3000) → Image`:
  - If longest side > `max_size`, resize proportionally with `Image.LANCZOS`
  - Otherwise return unchanged
- [ ] Implement `ImagePreprocessor.deskew(image: Image) → Image`:
  - Simple approach: use Pillow to detect text angle via projection profile
  - If angle detection is unreliable, skip rotation (return as-is)
  - This is the weakest step — acceptable to be imperfect in v1
- [ ] Implement `ImagePreprocessor.preprocess(image: Image) → Image`:
  - Pipeline: `resize → to_grayscale → enhance_contrast → binarize`
  - Skip deskew for v1 unless reliable (can be added later)

#### 3.2 Field extractor (~1.5 hours)
- [ ] Create `src/ocr/extractor.py`
- [ ] Implement `FieldExtractor.extract_date(text: str) → str | None`:
  - Define regex patterns for: `YYYY-MM-DD`, `DD/MM/YYYY`, `MM/DD/YYYY`, `DD-MM-YYYY`, `DD.MM.YYYY`, `DD Mon YYYY`, `Mon DD, YYYY`
  - Search for date-related keywords: "Date", "Transaction", "Paid", "Invoice"
  - If keyword found, prefer date nearest to that keyword
  - If no keyword, try all patterns and take the first match
  - For DD/MM vs MM/DD ambiguity: prefer DD/MM (European convention)
  - Normalize output to `YYYY-MM-DD`
  - Validate: reject dates in the future or before 2000
- [ ] Implement `FieldExtractor.extract_amount(text: str) → Decimal | None`:
  - Look for keywords: "Total", "Amount", "Grand Total", "Amount Due", "Sum", "Balance Due"
  - Near keywords, match decimal patterns: `1,234.56` or `1.234,56` or `1234.56`
  - Handle both `.` and `,` as decimal separators
  - Take the largest amount found near a "total" keyword (avoid subtotals)
  - If no keyword match, take the largest decimal number in the text
  - Return as `Decimal` for precision
- [ ] Implement `FieldExtractor.extract_currency(text: str) → str | None`:
  - Symbol map: `{"$": "USD", "€": "EUR", "£": "GBP", "¥": "JPY", "CHF": "CHF"}`
  - Also match ISO codes directly: `USD`, `EUR`, `GBP`, `JPY`, `CHF`, `CAD`, `AUD`
  - Search near amount patterns (typically adjacent)
  - Return ISO code
- [ ] Implement `FieldExtractor.extract_vendor(text: str) → str | None`:
  - Heuristic: first non-empty, non-numeric line of the OCR text
  - Strip whitespace, limit to 100 chars
  - Skip lines that are just numbers, dates, or very short (< 3 chars)
- [ ] Implement `FieldExtractor.extract_all(raw_text: str) → OCRResult`:
  - Call all extractors
  - Compute `confidence`: count how many of the 4 fields were extracted / 4
  - Return `OCRResult` with all fields + `raw_text` + `confidence`

#### 3.3 OCR engine (~45 min)
- [ ] Create `src/ocr/engine.py`
- [ ] Implement `OCREngine.__init__()`:
  - Create `ImagePreprocessor` and `FieldExtractor` instances
  - Check Tesseract availability: `pytesseract.get_tesseract_version()` — raise clear error if not found
- [ ] Implement `OCREngine._pdf_to_images(pdf_path: Path) → list[Image]`:
  - Open PDF with `fitz.open(pdf_path)`
  - For each page: `page.get_pixmap(dpi=300)` → convert to PIL Image
  - Return list of images
- [ ] Implement `OCREngine._process_image(image: Image) → str`:
  - `preprocessor.preprocess(image)`
  - `pytesseract.image_to_string(processed, config="--psm 3 --oem 3")`
  - Return raw text
- [ ] Implement `OCREngine.process_file(file_path: Path, progress_callback: Callable[[int], None] | None = None) → OCRResult`:
  1. Detect file type by extension (`.pdf` vs `.jpg`/`.png`)
  2. If PDF: `_pdf_to_images()` → list of images
  3. If image: `[Image.open(file_path)]` → single-element list
  4. For each image (i of n):
     - `_process_image(image)` → text
     - If `progress_callback`: call with `int((i+1) / n * 100)`
  5. Concatenate all page texts with `\n---PAGE BREAK---\n`
  6. `extractor.extract_all(combined_text)` → OCRResult
  7. Set `page_count = len(images)`
  8. Return OCRResult

#### 3.4 Test fixtures + tests (~30 min)
- [ ] Create `tests/fixtures/` directory
- [ ] Create a synthetic test receipt image using Pillow in a test helper:
  - White background, draw text: store name, date, items, total, currency
  - Save as `tests/fixtures/sample_receipt.png`
  - This avoids committing real receipt images
- [ ] Create `tests/test_ocr.py`:
  - **FieldExtractor tests** (no Tesseract needed):
    - `extract_date("Invoice Date: 15/03/2025")` → `"2025-03-15"`
    - `extract_date("2025-03-15")` → `"2025-03-15"`
    - `extract_date("March 15, 2025")` → `"2025-03-15"`
    - `extract_date("no date here")` → `None`
    - `extract_amount("Total: $42.50")` → `Decimal("42.50")`
    - `extract_amount("Subtotal: 30.00\nTotal: 42.50")` → `Decimal("42.50")` (largest near "total")
    - `extract_amount("Amount: 1.234,56")` → `Decimal("1234.56")` (European format)
    - `extract_currency("Total: €42.50")` → `"EUR"`
    - `extract_currency("USD 42.50")` → `"USD"`
    - `extract_vendor("ACME Store\n123 Main St\nDate: ...")` → `"ACME Store"`
  - **ImagePreprocessor tests**:
    - `to_grayscale()` output mode is `"L"`
    - `resize()` with 5000px image → output ≤ 3000px
    - `resize()` with 2000px image → unchanged
    - `preprocess()` output is grayscale and ≤ 3000px
  - **OCREngine integration test** (requires Tesseract):
    - Process synthetic receipt → verify at least 2/4 fields extracted
    - Mark with `@pytest.mark.skipif` if Tesseract not installed

**Definition of Done**:
- [ ] All FieldExtractor tests pass (these don't need Tesseract)
- [ ] ImagePreprocessor tests pass
- [ ] Integration test extracts at least 2 fields from synthetic receipt
- [ ] `python -m pytest tests/test_ocr.py -v` all green

---

### Phase 4A: UI — Application Bootstrap + Setup Dialog

- **Goal**: Working application startup: logging, Tesseract check, first-launch setup dialog, main window skeleton.
- **Prerequisites**: Phase 1 (config)
- **Estimated effort**: S (Small)

**Expanded tasks**:

#### 4A.1 Application bootstrap — `main.py` (~30 min)
- [ ] Implement startup sequence in `main.py`:
  ```
  1. Set up logging (RotatingFileHandler to app data dir)
  2. Create QApplication
  3. Create ConfigManager
  4. Check Tesseract: try pytesseract.get_tesseract_version()
     - If missing: show QMessageBox.critical with install instructions, exit
  5. If config.is_first_launch():
     - Show SetupDialog (modal)
     - If user cancels: exit
     - If user confirms: config.save(path), config.ensure_dirs()
  6. Validate dropbox path exists
     - If missing: show error dialog with option to reconfigure
  7. Create StorageManager, OCREngine
  8. Create and show MainWindow
  9. sys.exit(app.exec())
  ```
- [ ] Configure logging: `logging.basicConfig()` + `RotatingFileHandler(paypt.log, maxBytes=1MB, backupCount=5)`
- [ ] Set app metadata: `app.setApplicationName("PayPT")`, window icon (optional)

#### 4A.2 Setup dialog (~30 min)
- [ ] Create `src/ui/setup_dialog.py`
- [ ] Implement `SetupDialog(QDialog)`:
  - Title: "PayPT — First Launch Setup"
  - Label: "Select the shared Dropbox folder for expense data:"
  - Path display (QLineEdit, read-only)
  - Browse button → `QFileDialog.getExistingDirectory()`
  - OK / Cancel buttons (`QDialogButtonBox`)
  - OK disabled until a valid path is selected
  - Validation: path exists and is writable (try creating a temp file)
  - Returns selected path via `self.selected_path`

#### 4A.3 Main window skeleton (~20 min)
- [ ] Create `src/ui/main_window.py`
- [ ] Implement `MainWindow(QMainWindow)`:
  - Window title: "PayPT — Expense Tracker"
  - Minimum size: 1000×600
  - Central widget: `QSplitter(Qt.Horizontal)`
  - Left panel: placeholder `QLabel("Form goes here")`
  - Right panel: placeholder `QLabel("History goes here")`
  - Status bar at bottom

**Definition of Done**:
- [ ] `python main.py` starts the application
- [ ] Missing Tesseract shows error dialog and exits cleanly
- [ ] First launch shows SetupDialog
- [ ] After selecting a path, main window appears with splitter layout
- [ ] Second launch skips SetupDialog
- [ ] `paypt.log` exists with startup entries

---

### Phase 4B: UI — Expense Form + OCR Integration

- **Goal**: Complete expense form with receipt upload (drag-drop + browse), OCR processing in background thread, form fields, validation, and commit to storage.
- **Prerequisites**: Phase 4A (main window), Phase 2 (storage), Phase 3 (OCR)
- **Estimated effort**: L (Large)

**Expanded tasks**:

#### 4B.1 OCR background worker (~20 min)
- [ ] Implement `OCRWorker(QThread)` in `src/ui/expense_form.py`:
  - `__init__(self, ocr_engine: OCREngine, file_path: Path)`
  - Signals: `progress = pyqtSignal(int)`, `completed = pyqtSignal(object)`, `failed = pyqtSignal(str)`
  - `run()`: call `ocr_engine.process_file(file_path, self.progress.emit)`, emit `completed(result)` or `failed(str(error))`

#### 4B.2 Drop zone + file selection (~30 min)
- [ ] Implement drop zone in `ExpenseForm`:
  - `QLabel` styled as a drop area (dashed border, "Drop receipt here or click Browse")
  - `setAcceptDrops(True)` on the label
  - `dragEnterEvent(event)`: accept if `event.mimeData().hasUrls()` and first URL ends with `.pdf`, `.jpg`, `.jpeg`, `.png`
  - `dropEvent(event)`: extract file path from URL, call `_start_ocr(path)`
  - Browse button: `QFileDialog.getOpenFileName()` with filter `"Receipts (*.pdf *.jpg *.jpeg *.png)"`
  - Display selected filename in the drop zone label

#### 4B.3 OCR progress + form field population (~20 min)
- [ ] Add `QProgressBar` below drop zone (hidden by default)
- [ ] `_start_ocr(path)`:
  1. Store `self._receipt_path = path`
  2. Show progress bar, set to 0
  3. Disable drop zone and Browse button
  4. Create `OCRWorker`, connect signals, start thread
- [ ] `_on_ocr_progress(value: int)`: update progress bar
- [ ] `_on_ocr_complete(result: OCRResult)`:
  1. Hide progress bar
  2. Re-enable drop zone and Browse
  3. Populate fields from result (only non-None values)
  4. Log extracted fields at INFO level
- [ ] `_on_ocr_failed(error: str)`:
  1. Hide progress bar
  2. Re-enable drop zone and Browse
  3. Show error in status bar, log ERROR
  4. Leave fields empty (user fills manually)

#### 4B.4 Form fields (~30 min)
- [ ] Create form layout (QFormLayout) in `ExpenseForm`:
  - **Transaction Date**: `QDateEdit` with calendar popup, format `yyyy-MM-dd`, default today
  - **Amount**: `QLineEdit` with `QDoubleValidator(0.01, 999999.99, 2)`
  - **Currency**: `QLineEdit`, uppercase, max 3 chars, placeholder "EUR"
  - **Vendor**: `QLineEdit`, placeholder "Store/company name"
  - **Payer Name**: `QLineEdit`, placeholder "Your name"
  - **Description**: `QLineEdit`, maxLength=50, placeholder "Brief description"
  - **Description counter**: `QLabel("0/50")` — connected to `textChanged` signal, updates on every keystroke
  - **Payment Method**: `QComboBox` with 3 items from `PaymentMethod` enum

#### 4B.5 Validation + commit (~30 min)
- [ ] Implement `validate() → list[str]`:
  - Check each field is non-empty
  - Check receipt is attached (`self._receipt_path` is set)
  - Check amount is valid positive decimal
  - Check date is not empty
  - Return list of error messages
  - On invalid: highlight empty fields with red border (stylesheet)
- [ ] Implement `_on_commit()`:
  1. `errors = validate()` — if errors, show them and return
  2. Build `Expense` object from form fields (generate UUID, set timestamps)
  3. `storage.check_duplicate(date, vendor, amount)` — if match, show duplicate warning dialog
  4. If duplicate warning: user confirms or cancels
  5. `storage.save_expense(expense, receipt_path)`
  6. Emit `expense_saved` signal
  7. `clear_form()`
  8. Log save at INFO level
- [ ] Implement `clear_form()`:
  - Reset all fields to empty/defaults
  - Clear `self._receipt_path`
  - Reset drop zone label
  - Switch to NEW state (Commit button visible)

#### 4B.6 Dialogs (~15 min)
- [ ] Create `src/ui/dialogs.py`
- [ ] Implement `DuplicateWarningDialog(QMessageBox)`:
  - Icon: Warning
  - Text: "A similar expense already exists (same date, vendor, amount). Submit anyway?"
  - Buttons: Yes / No
- [ ] Implement `show_error_dialog(parent, title, message)`: convenience function wrapping `QMessageBox.critical`

#### 4B.7 Integration into MainWindow (~15 min)
- [ ] Replace left panel placeholder with `ExpenseForm` widget
- [ ] Pass `storage_manager` and `ocr_engine` to `ExpenseForm.__init__()`
- [ ] Connect `expense_form.expense_saved` to a placeholder refresh (will be wired to HistoryTable in Phase 5)

**Definition of Done**:
- [ ] Drag-and-drop a JPG/PNG receipt triggers OCR with progress bar
- [ ] Browse button opens file dialog with correct filters
- [ ] OCR results fill Date, Amount, Currency, Vendor fields (empty if extraction failed)
- [ ] All form fields are editable
- [ ] Description counter shows "X/50" and blocks at 50 chars
- [ ] Commit validates all fields — missing fields get red border
- [ ] Commit with empty receipt shows validation error
- [ ] Duplicate warning appears when matching expense exists
- [ ] Successful commit creates JSON + receipt files in Dropbox folder
- [ ] Form clears after successful commit

---

### Phase 5: UI — History Table + Filtering

- **Goal**: Right panel showing all expenses with filtering by payer, vendor, date range. Delete per row.
- **Prerequisites**: Phase 4B (expense form wired)
- **Estimated effort**: M (Medium)

**Expanded tasks**:

#### 5.1 History table widget (~45 min)
- [ ] Create `src/ui/history_table.py`
- [ ] Implement `HistoryTable(QWidget)`:
  - Vertical layout: filter bar (top) + table (middle) + conflict warning bar (bottom, hidden)
  - `QTableWidget` with columns: Date, Payer, Vendor, Amount, Currency, Description, Payment, Actions
  - Column sizing: Date=100, Payer=120, Vendor=150, Amount=80, Currency=60, Description=stretch, Payment=140, Actions=120
  - Rows are read-only (no inline editing)
  - Sort by Date descending by default
  - Alternating row colors for readability

#### 5.2 Filter bar (~30 min)
- [ ] Add filter bar (QHBoxLayout):
  - **Payer**: `QLineEdit`, placeholder "Filter payer...", clearable
  - **Vendor**: `QLineEdit`, placeholder "Filter vendor...", clearable
  - **Date From**: `QDateEdit` with clear button (nullable — use checkbox "From:" or special "no date" state)
  - **Date To**: `QDateEdit` with clear button (nullable)
  - **Clear Filters** button
  - **Refresh** button (manual refresh for Dropbox sync scenarios)
- [ ] Connect all filter widgets to `_on_filter_changed()` — auto-refresh on every change
- [ ] Implement `_apply_filters(expenses: list[Expense]) → list[Expense]`:
  - Payer: `filter_text.lower() in expense.payer_name.lower()` (skip if empty)
  - Vendor: `filter_text.lower() in expense.vendor.lower()` (skip if empty)
  - Date from: `expense.transaction_date >= from_date` (skip if not set)
  - Date to: `expense.transaction_date <= to_date` (skip if not set)
  - Combine all active filters with AND

#### 5.3 Data loading + display (~20 min)
- [ ] Implement `refresh()`:
  1. `expenses = storage_manager.load_all()`
  2. `filtered = _apply_filters(expenses)`
  3. Clear table rows
  4. Populate table: one row per expense, with Edit + Delete buttons in Actions column
  5. `conflicts = storage_manager.detect_conflicts()`
  6. Show/hide conflict warning bar
  7. Store expense objects in row data (for Edit/Delete handlers)

#### 5.4 Delete action (~15 min)
- [ ] Add `DeleteConfirmDialog` to `src/ui/dialogs.py`:
  - "Are you sure you want to delete this expense? This will remove both the data file and receipt."
  - Buttons: Delete / Cancel
- [ ] Implement `_on_delete_clicked(expense)`:
  1. Show `DeleteConfirmDialog`
  2. If confirmed: `storage_manager.delete_expense(expense)`
  3. `refresh()`
  4. Log deletion at INFO level

#### 5.5 Conflict warning bar (~10 min)
- [ ] Add `QLabel` at bottom of HistoryTable with yellow background
- [ ] Text: "⚠ Dropbox sync conflicts detected: {count} file(s). Check the data folder."
- [ ] Show only when `detect_conflicts()` returns non-empty list

#### 5.6 Integration into MainWindow (~15 min)
- [ ] Replace right panel placeholder with `HistoryTable` widget
- [ ] Pass `storage_manager` to `HistoryTable.__init__()`
- [ ] Connect `expense_form.expense_saved → history_table.refresh`
- [ ] Call `history_table.refresh()` on startup
- [ ] Add `edit_requested = pyqtSignal(object)` to HistoryTable (wired in Phase 6)

**Definition of Done**:
- [ ] History table shows all expenses on startup
- [ ] Each filter works individually (payer, vendor, date range)
- [ ] Combined filters narrow results with AND
- [ ] Clear Filters shows all expenses
- [ ] Refresh button reloads from disk
- [ ] Delete shows confirmation, removes files, refreshes table
- [ ] New commit appears in history immediately
- [ ] Conflict warning bar shows when conflict files exist

---

### Phase 6: Edit/Update Workflow

- **Goal**: Complete edit flow — click Edit in history, load into form, modify, save with file renames. Receipt replacement.
- **Prerequisites**: Phase 5 (history table with Edit button)
- **Estimated effort**: M (Medium)

**Expanded tasks**:

#### 6.1 Form state management (~30 min)
- [ ] Add `FormState` enum to `ExpenseForm`: `NEW`, `EDITING`
- [ ] Add instance variables: `self._state = FormState.NEW`, `self._editing_expense: Expense | None = None`
- [ ] Add button container with:
  - `self._commit_btn` (shown in NEW state)
  - `self._update_btn` (shown in EDITING state)
  - `self._cancel_btn` (shown in EDITING state)
  - `self._clear_btn` (always shown)
- [ ] Implement `_set_state(state: FormState)`:
  - NEW: show Commit + Clear, hide Update + Cancel
  - EDITING: show Update + Cancel + Clear, hide Commit

#### 6.2 Load expense for editing (~20 min)
- [ ] Implement `load_expense(expense: Expense)`:
  1. Set `self._editing_expense = expense`
  2. Populate all form fields from expense
  3. Set date picker to `expense.transaction_date`
  4. Set amount, currency, vendor, payer, description, payment method
  5. Set drop zone label to show current receipt filename
  6. Set `self._receipt_path = receipts_dir / expense.receipt_filename` (existing receipt)
  7. `_set_state(FormState.EDITING)`

#### 6.3 Update + Cancel actions (~30 min)
- [ ] Implement `_on_update()`:
  1. `errors = validate()` — if errors, show and return
  2. Build new `Expense` from form fields, keeping `id` and `created_at` from `self._editing_expense`
  3. Set `updated_at` to now
  4. Determine if receipt changed: `new_receipt = self._receipt_path if different from original else None`
  5. `storage.update_expense(self._editing_expense, new_expense, new_receipt)`
  6. Emit `expense_saved` signal
  7. `clear_form()`
  8. Log update at INFO level
- [ ] Implement `_on_cancel()`:
  - `clear_form()` — resets to NEW state
- [ ] During EDITING, allow new receipt upload (drop or browse) → sets `self._receipt_path` to new file, marks receipt as changed

#### 6.4 Wire Edit signal (~10 min)
- [ ] In `HistoryTable`: implement `_on_edit_clicked(expense)` → emit `edit_requested(expense)` signal
- [ ] In `MainWindow`: connect `history_table.edit_requested → expense_form.load_expense`

**Definition of Done**:
- [ ] Click Edit on history row → form populates with all fields
- [ ] Form shows Update + Cancel (Commit hidden)
- [ ] Cancel clears form, returns to NEW state
- [ ] Update saves changes, JSON content updated
- [ ] Changing vendor/payer/date → both JSON and receipt files renamed
- [ ] Uploading new receipt during edit → old receipt deleted, new one stored
- [ ] History refreshes after update
- [ ] Can edit one expense, then submit a new one without state leaks
- [ ] UUID `id` and `created_at` preserved across edits

---

### Phase 7: Polish + End-to-End Testing

- **Goal**: Bug fixes, UI polish, comprehensive manual testing.
- **Prerequisites**: Phase 6 (all features complete)
- **Estimated effort**: S (Small)

**Expanded tasks**:

#### 7.1 UI polish (~30 min)
- [ ] Set window title with version: "PayPT v1.0.0 — Expense Tracker"
- [ ] Set minimum window size: 1000×600
- [ ] Set splitter default sizes: 40% form, 60% history
- [ ] Add basic stylesheet: consistent font sizes, padding, border-radius on buttons
- [ ] Style validation errors: red border on invalid fields, reset on edit
- [ ] Style conflict warning bar: yellow background, black text, padding
- [ ] Ensure tab order is logical: receipt → date → amount → currency → vendor → payer → description → payment → commit

#### 7.2 End-to-end test scenarios (~1 hour)
- [ ] **T1 — First launch**: Delete config, run app → SetupDialog appears → select folder → main window with empty history
- [ ] **T2 — Submit expense**: Drop JPG receipt → OCR runs → fill remaining fields → Commit → appears in history → JSON + receipt files created with correct names
- [ ] **T3 — Submit with PDF**: Drop multi-page PDF → OCR processes all pages → fields populated
- [ ] **T4 — Validation**: Try Commit with empty fields → red highlights, blocked
- [ ] **T5 — Duplicate warning**: Submit same date/vendor/amount → warning dialog appears
- [ ] **T6 — Edit expense**: Click Edit → form populates → change vendor → Update → files renamed, history updated
- [ ] **T7 — Replace receipt**: Edit expense → upload new receipt → Update → old receipt deleted, new one stored
- [ ] **T8 — Delete expense**: Click Delete → confirm → JSON + receipt removed, history updated
- [ ] **T9 — Filters**: Add 3+ expenses → filter by payer → only matching shown → filter by date range → combined AND → clear filters → all shown
- [ ] **T10 — Corrupt JSON**: Manually create a broken JSON in data/ → app loads, skips it with warning
- [ ] **T11 — Missing Tesseract**: Temporarily rename tesseract binary → app shows error dialog
- [ ] **T12 — Missing Dropbox folder**: Change config to nonexistent path → app shows reconfigure dialog
- [ ] **T13 — Dropbox conflicts**: Create file with "conflicted copy" in data/ → yellow warning bar appears

#### 7.3 Bug fixing (~variable)
- [ ] Fix all bugs found during E2E testing
- [ ] Verify logging output in `paypt.log` covers all operations

**Definition of Done**:
- [ ] All 13 test scenarios pass
- [ ] No crashes during any workflow
- [ ] Logging captures all operations at correct levels
- [ ] UI looks clean and professional on macOS
- [ ] Tab order is logical
- [ ] App starts within 3 seconds

## 5. Integration Order

```
Phase 1: Models + Config (no dependencies)
    ↓
Phase 2: Storage Manager (depends on Phase 1)
    ↓
Phase 3: OCR Engine (depends on Phase 1)
    ↓
Phase 4A: App Bootstrap + Setup Dialog (depends on Phase 1)
    ↓
Phase 4B: Expense Form + OCR (depends on Phase 2, 3, 4A)
    ↓
Phase 5: History Table + Filtering (depends on Phase 4B)
    ↓
Phase 6: Edit/Update Workflow (depends on Phase 5)
    ↓
Phase 7: Polish + E2E Testing (depends on Phase 6)
```

**Critical path**: Phase 1 → Phase 2 → Phase 4B is the longest dependency chain. Phase 3 (OCR) can be built right after Phase 1 but must be ready before Phase 4B.

## 6. Database Migration Plan

**Not applicable.** File-per-entry JSON storage. No migrations needed.

Future schema changes: iterate all `data/*.json` files and add/rename/remove fields.

## 7. Testing Strategy

### Unit Tests (Automated)
| Module | Test File | What's Tested |
|--------|-----------|--------------|
| models | `test_models.py` | Serialization, enum values, edge cases |
| config | `test_config.py` | Platform paths, save/load, first launch |
| storage | `test_storage.py` | CRUD, naming, sanitization, collisions, duplicates, conflicts |
| ocr | `test_ocr.py` | Field extraction (regex), preprocessor properties, integration |

### Manual E2E Tests (Phase 7)
13 scenarios covering all features and error conditions.

### Coverage Target
- Unit test coverage: >80% for `models`, `config`, `storage`, `ocr` modules
- UI code: manual testing (PyQt6 widget testing is fragile)

## 8. Coding Conventions and Patterns

### Error Handling
- OCR failures: return `None` for unextracted fields, never raise
- File I/O: catch `OSError`/`PermissionError`, log ERROR, show user dialog
- Corrupt JSON: catch `json.JSONDecodeError` in `load_all()`, log WARNING, skip file

### Logging
- `logging.getLogger(__name__)` in each module
- Levels: INFO (operations), WARNING (OCR failures, corrupt files), ERROR (I/O failures), DEBUG (raw OCR text, regex matches)
- RotatingFileHandler: 5 × 1MB

### Naming
- Files: `snake_case.py`
- Classes: `PascalCase`
- Functions/methods: `snake_case`
- Constants: `UPPER_SNAKE_CASE`

### Type Hints
- All public method signatures with type hints
- `from __future__ import annotations` for forward references

### Imports
- stdlib → third-party → local, separated by blank lines
- Absolute imports: `from src.models.expense import Expense`

## 9. Deployment Plan

### Current (Development)
```bash
pip install -r requirements.txt
# macOS: brew install tesseract
# Windows: choco install tesseract
python main.py
```

### Future (Deferred)
- PyInstaller with bundled Tesseract
- `.app` (macOS) / `.exe` (Windows)

## 10. Known Risks and Mitigations

| # | Risk | Mitigation |
|---|------|------------|
| 1 | Tesseract accuracy on varied receipts | Pre-processing + user correction. Test with real receipts in Phase 3. |
| 2 | DD/MM vs MM/DD ambiguity | Default DD/MM. User validates. Keyword proximity helps. |
| 3 | PyQt6 drag-and-drop varies by OS | Test macOS first. Browse button as fallback. |
| 4 | Large receipt images slow OCR | Resize to 3000px max. Progress bar keeps UI responsive. |
| 5 | Tesseract not installed | Check on startup, show clear install instructions. |
| 6 | Deskew unreliable with Pillow only | Skip deskew in v1. Add OpenCV later if needed. |

## 11. Open Decisions

None — all decisions resolved in requirements and architecture phases.
