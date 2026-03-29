# Software Component Design: PayPT

## 1. System Overview

PayPT is a **modular monolith** desktop application. All logic runs in a single Python process with clear internal module boundaries. The architecture follows a **layered pattern**: UI → Services → Storage/OCR, with a shared data model. No network calls, no servers, no inter-process communication.

```
┌─────────────────────────────────────────┐
│              PyQt6 UI Layer             │
│  (MainWindow, ExpenseForm, HistoryTab)  │
├─────────────────────────────────────────┤
│            Service Layer                │
│  (ExpenseService, OCRService, Config)   │
├─────────────────────────────────────────┤
│           Infrastructure Layer          │
│  (StorageManager, OCREngine, FileUtils) │
└─────────────────────────────────────────┘
```

## 2. Component Inventory

### 2.1 `models` — Data Model
- **Type**: Module
- **Responsibility**: Define the Expense data structure and serialization to/from JSON
- **Owns**: Expense entity
- **Dependencies**: None
- **Key classes**:
  - `Expense` — dataclass with fields: `id` (UUID4, immutable identity), payer_name, date, amount, currency, vendor, description, payment_method, receipt_filename, json_filename, created_at, updated_at
  - `PaymentMethod` — enum (Company Credit Card, Bank Account, Personal Card)
  - Note: `id` is a UUID assigned on creation and never changes, even if the expense is edited and files are renamed. This is the stable identity for edit/delete operations.

### 2.2 `config` — Configuration Manager
- **Type**: Module
- **Responsibility**: Manage app configuration (Dropbox path) — load, save, validate, first-launch detection
- **Owns**: Config file (`config.json` in platform-specific app data directory)
- **Dependencies**: None
- **Key classes**:
  - `ConfigManager` — load/save config, check if first launch, get data/receipts paths
  - Config location: macOS `~/Library/Application Support/PayPT/`, Windows `%APPDATA%\PayPT\` (use `pathlib` + `sys.platform` detection, no extra dependency)

### 2.3 `ocr` — OCR Engine
- **Type**: Module
- **Responsibility**: Process receipt images through pre-processing pipeline and Tesseract OCR, extract structured fields (date, amount, currency, vendor)
- **Owns**: OCR processing logic, image pre-processing pipeline
- **Dependencies**: `models`
- **Key classes**:
  - `OCREngine` — orchestrates pre-processing + Tesseract + field extraction
  - `ImagePreprocessor` — Pillow-based pipeline: grayscale → auto-contrast → Otsu binarization → de-skew (no OpenCV in v1)
  - `FieldExtractor` — regex/heuristic parsing of OCR text into structured fields (dates, currency symbols/codes, decimal amounts, vendor name from header)

### 2.4 `storage` — Storage Manager
- **Type**: Module
- **Responsibility**: CRUD operations for expense JSON files and receipt files in the Dropbox-synced folder. File naming, moving, renaming, deletion. Duplicate detection. Conflict file detection.
- **Owns**: `data/` folder (JSON files), `receipts/` folder (receipt images)
- **Dependencies**: `models`, `config`
- **Key classes**:
  - `StorageManager` — save/load/update/delete expenses, list all expenses, check duplicates, detect Dropbox conflicts

### 2.5 `ui` — User Interface
- **Type**: Package (multiple modules)
- **Responsibility**: All PyQt6 UI components — main window layout, expense form, history table, setup dialog, progress indicators
- **Owns**: UI state, user interaction
- **Dependencies**: `models`, `config`, `ocr`, `storage`
- **Sub-modules**:
  - `main_window.py` — Main application window, layout with form + history side by side
  - `expense_form.py` — Upload area (drag-and-drop + file dialog), OCR-extracted fields (editable), manual input fields, Commit/Update/Clear buttons. Form states: NEW (empty, ready for new expense), EDITING (loaded from history, shows Update + Cancel instead of Commit)
  - `history_table.py` — Table view with filter bar: payer (substring, case-insensitive), vendor (substring, case-insensitive), date range (from/to date pickers). All filters combined with AND. Edit/Delete action buttons per row.
  - `setup_dialog.py` — First-launch dialog to browse and select Dropbox folder path
  - `dialogs.py` — Confirmation dialogs (delete confirm, duplicate warning, conflict file warning)

## 3. Internal API Contracts

Since this is a monolith, "APIs" are Python method signatures between layers.

### 3.1 ConfigManager
| Method | Signature | Description |
|--------|-----------|-------------|
| `load` | `() → Config` | Load config from disk or return defaults |
| `save` | `(Config) → None` | Persist config to disk |
| `is_first_launch` | `() → bool` | True if no config file exists |
| `get_data_dir` | `() → Path` | Returns `[dropbox_path]/data/` |
| `get_receipts_dir` | `() → Path` | Returns `[dropbox_path]/receipts/` |
| `ensure_dirs` | `() → None` | Create data/ and receipts/ if missing |

### 3.2 OCREngine
| Method | Signature | Description |
|--------|-----------|-------------|
| `process` | `(file_path: Path, progress_callback: Callable) → OCRResult` | Run full pipeline: preprocess → OCR → extract fields |

`OCRResult` contains: `date: str | None`, `amount: Decimal | None`, `currency: str | None`, `vendor: str | None`, `raw_text: str`, `confidence: float`

### 3.3 StorageManager
| Method | Signature | Description |
|--------|-----------|-------------|
| `save_expense` | `(Expense, receipt_source: Path) → Expense` | Save JSON + copy/rename receipt |
| `update_expense` | `(old: Expense, new: Expense, new_receipt: Path | None) → Expense` | Update JSON, rename files if needed |
| `delete_expense` | `(Expense) → None` | Delete JSON + receipt files |
| `load_all` | `() → list[Expense]` | Read all JSON files from data/ |
| `check_duplicate` | `(date, vendor, amount) → Expense | None` | Find matching expense |
| `detect_conflicts` | `() → list[str]` | List Dropbox conflict filenames |

### 3.4 UI → Service Flow
```
User drops receipt
  → ExpenseForm calls OCREngine.process(path, progress_cb)
  → OCREngine runs in QThread (non-blocking UI)
  → Results populate form fields
  → User fills remaining fields, clicks Commit
  → ExpenseForm validates all fields
  → ExpenseForm checks StorageManager.check_duplicate()
  → If duplicate: show warning dialog
  → StorageManager.save_expense(expense, receipt_path)
  → HistoryTable.refresh()
```

## 4. Data Model

### 4.1 Expense Entity
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "payer_name": "John Smith",
  "transaction_date": "2025-03-15",
  "amount": 42.50,
  "currency": "EUR",
  "vendor": "Office Supplies Co",
  "description": "Printer paper and toner",
  "payment_method": "Company Credit Card",
  "receipt_filename": "2025-03-15_Office-Supplies-Co_John-Smith.jpg",
  "created_at": "2025-03-15T14:30:00",
  "updated_at": "2025-03-15T14:30:00"
}
```

- **Storage**: Individual `.json` files in `[dropbox]/data/`
- **JSON filename**: `{timestamp}_{vendor}_{payer_name}.json` (timestamp = ISO format, sanitized)
- **Receipt filename**: `YYYY-MM-DD_[Vendor]_[PayerName].ext` (spaces → hyphens, special chars removed)
- **Access pattern**: Read-all on startup + history refresh, write-one on commit/update

### 4.2 Config Entity
```json
{
  "dropbox_path": "/Users/john/Dropbox/PayPT",
  "version": "1.0.0"
}
```
- **Storage**: `config.json` in platform-appropriate app data directory (e.g., `~/.config/paypt/` on macOS)

## 5. Component Interaction Diagram

```
┌──────────────────────────────────────────────────────┐
│                    MainWindow                         │
│  ┌─────────────────────┐  ┌────────────────────────┐ │
│  │    ExpenseForm       │  │    HistoryTable         │ │
│  │                      │  │                         │ │
│  │  [Drop Receipt]──────┼──┼──→ OCREngine            │ │
│  │  [OCR Fields]        │  │    ├─ ImagePreprocessor │ │
│  │  [Manual Fields]     │  │    ├─ Tesseract         │ │
│  │  [Commit/Update]─────┼──┼──→ StorageManager       │ │
│  │  [Clear]             │  │    ├─ save_expense()    │ │
│  │                      │  │    ├─ update_expense()  │ │
│  └─────────────────────┘  │    ├─ delete_expense()  │ │
│                            │    └─ load_all()        │ │
│  ┌─────────────────────┐  │                         │ │
│  │   SetupDialog        │  │  [Filters: payer,      │ │
│  │   (first launch)     │  │   date, vendor]        │ │
│  └─────────────────────┘  │  [Edit] [Delete]        │ │
│                            └────────────────────────┘ │
└──────────────────────────────────────────────────────┘
         │                           │
         ▼                           ▼
    ConfigManager              StorageManager
    (config.json)          (data/*.json + receipts/*)
```

## 6. Event/Message Contracts

No async events — this is a single-process desktop app. Communication is via:

- **Qt Signals/Slots** for UI ↔ background thread communication:
  - `ocr_started` — show progress bar
  - `ocr_progress(int)` — update progress bar percentage
  - `ocr_completed(OCRResult)` — populate form fields
  - `ocr_failed(str)` — show error message
  - `expense_saved` — trigger history refresh
  - `expense_updated` — trigger history refresh
  - `expense_deleted` — trigger history refresh

## 7. Technology Stack

| Layer | Technology | Justification |
|-------|-----------|---------------|
| GUI | PyQt6 | User requirement; mature, cross-platform |
| OCR | pytesseract + Pillow | Standard Tesseract Python wrapper |
| PDF | PyMuPDF (fitz) | Fast PDF→image conversion, handles multi-page |
| Image pre-processing | Pillow | Grayscale, auto-contrast, binarization, de-skew |
| Data serialization | json (stdlib) | Simple, human-readable, file-per-entry |
| Config storage | json (stdlib) | Lightweight, no external deps |
| Date handling | datetime (stdlib) | Standard, YYYY-MM-DD format |
| Threading | QThread | PyQt6-native, avoids GIL issues with UI |

## 8. Cross-Cutting Concerns

### Error Handling
- OCR failures: leave fields empty, no crash — user fills manually
- File I/O errors: show user-friendly error dialog with details
- Corrupt JSON files: skip with warning in history, don't crash the app

### Configuration
- Single `config.json` file in OS-appropriate app data directory
- First-launch wizard creates it

### File Naming Safety
- Sanitize all user input in filenames: remove special characters, replace spaces with hyphens, truncate long names
- Handle filename collisions by appending a counter suffix

### Threading
- OCR runs in a `QThread` to keep UI responsive
- Storage operations are fast enough for main thread (~50 files)

## 9. Critical Design Decisions

| # | Decision | Rationale |
|---|----------|-----------|
| 1 | Modular monolith, not MVC | Simple app doesn't need MVC overhead. Clean module boundaries suffice. |
| 2 | QThread for OCR only | OCR is the only slow operation. File I/O for ~50 entries is instant. |
| 3 | No ORM, plain JSON | File-per-entry requirement + ~50 records = stdlib json is perfect. No SQLite. |
| 4 | Config in app data dir, not project dir | Config contains local machine path — shouldn't sync via Dropbox. |
| 5 | Pillow-only for pre-processing in v1 | Pillow is already a dependency. OpenCV adds ~50MB. Pillow covers grayscale, contrast, binarization. De-skew via simple Pillow rotation if needed. |
| 7 | UUID as stable expense identity | Filenames change on edit (vendor/payer/date in name). UUID in JSON is the stable reference for edit/delete. |
| 8 | Filters combine with AND, substring match | Simple and predictable. AND combination narrows results. Substring match is more forgiving than exact. |
| 9 | Form has two states: NEW and EDITING | Clear UX distinction — Commit for new, Update+Cancel for editing. Clear resets to NEW. |
| 6 | Sanitized filenames with collision handling | Dropbox syncs filenames — must be filesystem-safe and unique across users. |

## 10. Risks and Open Questions

| # | Risk | Mitigation |
|---|------|------------|
| 1 | Tesseract accuracy varies by receipt quality | Image pre-processing pipeline + user can correct all fields |
| 2 | Multi-page PDF OCR could be slow | Progress bar per page, QThread keeps UI responsive |
| 3 | Two users editing same expense simultaneously via Dropbox | Low risk at ~50/month volume. Dropbox conflict detection (FR-027) flags issues. |
| 4 | Filename sanitization edge cases | Thorough sanitization + collision suffix handles most cases |

---

## Appendix A: Component Deep Dives

### A.1 `models` — Detailed Specification

#### Expense Dataclass
```python
@dataclass
class Expense:
    id: str                    # UUID4, assigned on creation, never changes
    payer_name: str
    transaction_date: str      # YYYY-MM-DD
    amount: Decimal
    currency: str              # ISO 4217 (EUR, USD, GBP...)
    vendor: str
    description: str           # max 50 chars
    payment_method: PaymentMethod
    receipt_filename: str      # name only, not full path
    json_filename: str         # name only, not full path
    created_at: str            # ISO 8601 datetime
    updated_at: str            # ISO 8601 datetime

    def to_dict(self) -> dict: ...
    @classmethod
    def from_dict(cls, data: dict) -> "Expense": ...
    @classmethod
    def from_json_file(cls, path: Path) -> "Expense": ...
```

#### PaymentMethod Enum
```python
class PaymentMethod(str, Enum):
    COMPANY_CREDIT_CARD = "Company Credit Card"
    BANK_ACCOUNT = "Bank Account"
    PERSONAL_CARD = "Personal Card"
```

#### OCRResult Dataclass
```python
@dataclass
class OCRResult:
    date: str | None           # YYYY-MM-DD or None
    amount: Decimal | None
    currency: str | None       # ISO code or None
    vendor: str | None
    raw_text: str              # full OCR output for debugging
    confidence: float          # 0.0-1.0 overall confidence
    page_count: int            # number of pages processed
```

---

### A.2 `config` — Detailed Specification

#### ConfigManager
```python
class ConfigManager:
    CONFIG_FILENAME = "config.json"

    @staticmethod
    def get_config_dir() -> Path:
        """Platform-specific app data directory.
        macOS:   ~/Library/Application Support/PayPT/
        Windows: %APPDATA%/PayPT/
        Linux:   ~/.config/PayPT/
        """

    def is_first_launch(self) -> bool:
        """True if config file doesn't exist."""

    def load(self) -> dict:
        """Load config. Returns defaults if file missing."""

    def save(self, dropbox_path: str) -> None:
        """Save config to disk. Creates dir if needed."""

    def get_dropbox_path(self) -> Path:
        """Returns configured Dropbox root path."""

    def get_data_dir(self) -> Path:
        """Returns [dropbox_path]/data/"""

    def get_receipts_dir(self) -> Path:
        """Returns [dropbox_path]/receipts/"""

    def ensure_dirs(self) -> None:
        """Create data/ and receipts/ dirs if they don't exist."""
```

#### Config JSON Schema
```json
{
    "dropbox_path": "/Users/john/Dropbox/PayPT",
    "version": "1.0.0"
}
```

---

### A.3 `ocr` — Detailed Specification

#### ImagePreprocessor
```python
class ImagePreprocessor:
    @staticmethod
    def preprocess(image: PIL.Image) -> PIL.Image:
        """Full pipeline: grayscale → auto-contrast → binarize → de-skew.
        Each step is a separate method for testability."""

    @staticmethod
    def to_grayscale(image: PIL.Image) -> PIL.Image: ...

    @staticmethod
    def enhance_contrast(image: PIL.Image) -> PIL.Image:
        """Auto-contrast using ImageOps.autocontrast."""

    @staticmethod
    def binarize(image: PIL.Image, threshold: int = 128) -> PIL.Image:
        """Otsu-like binarization using Pillow's point() method."""

    @staticmethod
    def deskew(image: PIL.Image) -> PIL.Image:
        """Simple rotation correction based on text line detection."""
```

#### FieldExtractor
```python
class FieldExtractor:
    """Extract structured fields from raw OCR text using regex + heuristics."""

    def extract_all(self, raw_text: str) -> OCRResult: ...

    def extract_date(self, text: str) -> str | None:
        """Match common date patterns: DD/MM/YYYY, MM/DD/YYYY, YYYY-MM-DD,
        DD-Mon-YYYY, etc. Normalize to YYYY-MM-DD."""

    def extract_amount(self, text: str) -> Decimal | None:
        """Find total/amount patterns. Look for keywords like 'Total',
        'Amount Due', 'Grand Total' near decimal numbers.
        Handle comma/dot separators (1,234.56 vs 1.234,56)."""

    def extract_currency(self, text: str) -> str | None:
        """Match currency symbols ($, €, £, ¥) or ISO codes (USD, EUR, GBP).
        Map symbols to ISO codes."""

    def extract_vendor(self, text: str) -> str | None:
        """Heuristic: first non-empty line of OCR text is usually the
        vendor/store name. Fall back to largest-font text if available."""
```

#### OCREngine
```python
class OCREngine:
    """Orchestrates the full OCR pipeline."""

    def __init__(self):
        self.preprocessor = ImagePreprocessor()
        self.extractor = FieldExtractor()

    def process_file(self, file_path: Path,
                     progress_callback: Callable[[int], None] | None = None
                     ) -> OCRResult:
        """Main entry point.
        1. Detect file type (image vs PDF)
        2. If PDF: convert each page to image via PyMuPDF
        3. Pre-process each image
        4. Run Tesseract on each image
        5. Concatenate text from all pages
        6. Extract fields from combined text
        7. Report progress per page via callback
        """

    def _process_image(self, image: PIL.Image) -> str:
        """Preprocess + Tesseract → raw text for one page."""

    def _pdf_to_images(self, pdf_path: Path) -> list[PIL.Image]:
        """Convert PDF pages to PIL Images using PyMuPDF (fitz)."""
```

---

### A.4 `storage` — Detailed Specification

#### File Naming Utilities
```python
def sanitize_filename(text: str) -> str:
    """Remove special chars, replace spaces with hyphens,
    lowercase, truncate to 50 chars."""

def generate_json_filename(expense: Expense) -> str:
    """Format: {timestamp}_{vendor}_{payer_name}.json
    timestamp = created_at as compact ISO (20250315T143000)
    Append _2, _3 etc. if collision detected."""

def generate_receipt_filename(expense: Expense, extension: str) -> str:
    """Format: YYYY-MM-DD_[Vendor]_[PayerName].ext
    Append _2, _3 etc. if collision detected."""
```

#### StorageManager
```python
class StorageManager:
    def __init__(self, config: ConfigManager):
        self.config = config

    def save_expense(self, expense: Expense, receipt_source: Path) -> Expense:
        """1. Generate JSON + receipt filenames
        2. Copy receipt to receipts/ with new name
        3. Write JSON to data/
        4. Return expense with filenames populated"""

    def update_expense(self, old_expense: Expense, new_expense: Expense,
                       new_receipt: Path | None = None) -> Expense:
        """1. If key fields changed (date/vendor/payer): generate new filenames
        2. Delete old JSON + receipt files
        3. Save new files (rename receipt if new one provided, else move old)
        4. Return updated expense"""

    def delete_expense(self, expense: Expense) -> None:
        """Delete JSON from data/ and receipt from receipts/.
        Silently handle missing files (may already be deleted via Dropbox)."""

    def load_all(self) -> list[Expense]:
        """Read all .json files from data/. Skip corrupted files with warning.
        Sort by transaction_date descending (newest first)."""

    def check_duplicate(self, date: str, vendor: str, amount: Decimal) -> Expense | None:
        """Scan loaded expenses for matching date + vendor + amount.
        Returns first match or None."""

    def detect_conflicts(self) -> list[str]:
        """Find files in data/ matching Dropbox conflict pattern:
        '* (conflicted copy *)' in filename."""

    def _find_by_id(self, expense_id: str) -> Path | None:
        """Find JSON file containing expense with given UUID."""
```

---

### A.5 `ui` — Detailed Specification

#### SetupDialog
```python
class SetupDialog(QDialog):
    """Shown on first launch. User selects Dropbox folder path.
    - Folder browser button → QFileDialog.getExistingDirectory()
    - Path display label
    - OK/Cancel buttons
    - Validates path exists and is writable before accepting"""
```

#### ExpenseForm (QWidget)
```python
class ExpenseForm(QWidget):
    """Left panel of the main window."""

    # Signals
    expense_saved = pyqtSignal()     # emitted after successful commit/update

    # Form states
    class FormState(Enum):
        NEW = "new"          # empty form, Commit button visible
        EDITING = "editing"  # loaded from history, Update+Cancel visible

    # Widgets:
    # - Drop zone (QLabel with drag-drop) + Browse button
    # - Progress bar (hidden until OCR starts)
    # - Date field (QDateEdit, YYYY-MM-DD)
    # - Amount field (QDoubleSpinBox or QLineEdit with decimal validation)
    # - Currency field (QLineEdit, uppercase)
    # - Vendor field (QLineEdit)
    # - Payer Name field (QLineEdit)
    # - Description field (QLineEdit, maxLength=50) + char counter label "X/50"
    # - Payment Method (QComboBox)
    # - Commit button (NEW state) / Update + Cancel buttons (EDITING state)
    # - Clear button (always visible)

    def load_expense(self, expense: Expense) -> None:
        """Populate form from existing expense. Switch to EDITING state."""

    def clear_form(self) -> None:
        """Reset all fields. Switch to NEW state."""

    def validate(self) -> list[str]:
        """Check all required fields. Return list of error messages (empty = valid)."""

    def _on_file_dropped(self, file_path: str) -> None:
        """Start OCR in background thread."""

    def _on_ocr_complete(self, result: OCRResult) -> None:
        """Populate fields from OCR result. Hide progress bar."""

    def _on_commit(self) -> None:
        """Validate → check duplicate → save → emit expense_saved → clear."""

    def _on_update(self) -> None:
        """Validate → save changes → emit expense_saved → clear."""
```

#### HistoryTable (QWidget)
```python
class HistoryTable(QWidget):
    """Right panel of the main window."""

    # Signals
    edit_requested = pyqtSignal(Expense)    # user clicked Edit on a row

    # Filter bar widgets:
    # - Payer name (QLineEdit, placeholder "Filter by payer...")
    # - Vendor (QLineEdit, placeholder "Filter by vendor...")
    # - Date from (QDateEdit, nullable)
    # - Date to (QDateEdit, nullable)
    # - Clear filters button

    # Table (QTableWidget):
    # Columns: Date | Payer | Vendor | Amount | Currency | Description | Payment | Actions
    # Actions column: Edit button + Delete button per row

    # Conflict warning bar (QLabel, yellow background, hidden unless conflicts exist)

    def refresh(self) -> None:
        """Reload all expenses from StorageManager.load_all().
        Apply current filters. Check for conflict files."""

    def _apply_filters(self, expenses: list[Expense]) -> list[Expense]:
        """AND combination: payer substring + vendor substring + date range."""

    def _on_edit_clicked(self, expense: Expense) -> None:
        """Emit edit_requested signal."""

    def _on_delete_clicked(self, expense: Expense) -> None:
        """Show confirmation dialog → StorageManager.delete_expense() → refresh."""
```

#### MainWindow
```python
class MainWindow(QMainWindow):
    """Single-window app. Horizontal split: ExpenseForm (left) + HistoryTable (right)."""

    def __init__(self, config: ConfigManager, storage: StorageManager, ocr: OCREngine):
        # Create ExpenseForm and HistoryTable
        # Connect signals:
        #   expense_form.expense_saved → history_table.refresh
        #   history_table.edit_requested → expense_form.load_expense
        # Initial history load

    def _check_conflicts_on_start(self) -> None:
        """Check for Dropbox conflict files and show warning if any."""
```

#### OCRWorker (QThread)
```python
class OCRWorker(QThread):
    """Background thread for OCR processing."""
    progress = pyqtSignal(int)           # 0-100
    completed = pyqtSignal(object)       # OCRResult
    failed = pyqtSignal(str)             # error message

    def __init__(self, ocr_engine: OCREngine, file_path: Path): ...
    def run(self) -> None:
        """Calls ocr_engine.process_file() with progress callback."""
```
