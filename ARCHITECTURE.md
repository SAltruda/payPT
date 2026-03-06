# PayPT System Architecture

## Technology Stack

### Core
- **Language:** Python 3.10+
- **GUI Framework:** tkinter (built-in, no external dependencies)
- **OCR Engine:** pytesseract + Tesseract OCR binaries
- **Deployment Targets:** Windows 10+ (64-bit), macOS 10.15+ (Catalina or later)


### Key Libraries
- `pytesseract` - Tesseract OCR wrapper
- `Pillow (PIL)` - Image processing
- `pdf2image` - PDF to image conversion
- `tkinterdnd2` - Drag-and-drop support



## Component Architecture

**Directory Structure:**
```
src/
  ocr/          - OCR processing
  storage/      - File-based persistence
  gui/          - User interface
  models/       - Data models
  config/       - Configuration management
```

### 1. OCR Processor (`src/ocr/`)
**Responsibility:** Extract structured data from receipt images

**Interface:**
```python
class ReceiptProcessor:
    def process_receipt(self, file_path: str) -> OCRResult

@dataclass
class OCRResult:
    date: Optional[str]
    amount: Optional[Decimal]
    currency: Optional[str]
    vendor: Optional[str]
    confidence: Dict[str, float]
    raw_text: str
```

**Implementation Strategy:**
- Use pytesseract for text extraction
- Regex patterns for field extraction (date, amount, currency)
- Fuzzy matching for vendor names
- Confidence scoring for each field

### 2. Storage Manager (`src/storage/`)
**Responsibility:** Persist data to file system, manage Dropbox sync conflicts

**Interface:**
```python
class StorageManager:
    def __init__(self, data_dir: Path, receipts_dir: Path)
    def save_expense(self, expense: Expense, receipt_path: Path) -> bool
    def update_expense(self, expense: Expense, new_receipt_path: Optional[Path] = None) -> bool
    def delete_expense(self, expense_id: str) -> bool
    def load_all_expenses(self) -> List[Expense]
    def get_expense_by_id(self, expense_id: str) -> Optional[Expense]
```

**Methods:**
- `save_expense()`: Create new expense entry (JSON + receipt file)
- `update_expense()`: Modify existing entry, optionally replace receipt. Handles file renaming if vendor/payer/date changed
- `delete_expense()`: Remove both JSON and receipt files for given expense ID
- `load_all_expenses()`: Aggregate all JSON files from data directory
- `get_expense_by_id()`: Retrieve single expense by UUID

**File Naming:**
- JSON: `{timestamp}_{vendor}_{payer_name}.json`
- Receipt: `{YYYYMMDD}_{vendor}_{payer_name}.{ext}`

### 3. GUI Application (`src/gui/`)
**Responsibility:** User interface and workflow orchestration

**Main Window Sections:**
1. **Upload Section:** Drag-drop area + file picker button
2. **OCR Progress:** Progress bar with status text
3. **Form Section:** All input fields with validation
4. **History Section:** Scrollable table of past expenses

**Workflow:**
1. User uploads receipt → Trigger OCR
2. OCR completes → Pre-fill form fields
3. User validates/edits → Enable submit
4. Submit → Save JSON + move receipt → Refresh history
5. Click history entry → Load into form for editing
6. Update → Modify JSON, handle file renaming if needed → Refresh history
7. Delete → Remove JSON and receipt files → Refresh history

### 4. Data Model (`src/models/`)
**Responsibility:** Define data structure and validation

```python
@dataclass
class Expense:
    id: str                          # UUID
    payer_name: str
    transaction_date: date
    amount: Decimal
    currency: str                    # ISO code
    vendor: str
    description: str                 # Max 50 chars
    payment_method: PaymentMethod    # Enum
    receipt_path: str
    created_at: datetime

    def to_json(self) -> dict
    @classmethod
    def from_json(cls, data: dict) -> 'Expense'
```

### 5. Configuration Manager (`src/config/`)
**Responsibility:** Load and persist application settings

**Interface:**
```python
class ConfigManager:
    def __init__(self, config_path: Path = "./config.json")
    def get_data_dir(self) -> Path
    def get_receipts_dir(self) -> Path
    def set_directories(self, data_dir: Path, receipts_dir: Path) -> None
    def load_config(self) -> dict
    def save_config(self, config: dict) -> None
```

**Configuration File Format (config.json):**
```json
{
  "data_directory": "./data",
  "receipts_directory": "./receipts",
  "app_version": "1.0.0"
}
```

**Usage:**
- Load config on application startup
- Installer sets directories during first-time setup
- Defaults to `./data/` and `./receipts/` if config file doesn't exist

## Key Architectural Decisions

### 1. Why tkinter over PyQt/Electron?
- **Zero external runtime dependencies** (built into Python)
- Smaller bundle size
- Simpler deployment
- Sufficient for single-screen CRUD interface

### 2. File-per-Entry Storage
- **Prevents Dropbox sync conflicts** (no concurrent writes to same file)
- Natural audit trail
- Easy to debug/inspect
- Scales to thousands of entries

### 3. No Database
- Requirements specify avoiding SQLite sync issues
- File-based approach is simpler and more transparent
- Aggregation cost is negligible for typical usage

### 4. Bundled Tesseract
- PyInstaller can bundle Tesseract binaries
- Ensures consistent OCR behavior across installs
- No user-side dependency management

## Error Handling Strategy

1. **OCR Failures:** Return empty fields with zero confidence
2. **Invalid Files:** Show user-friendly error dialog
3. **Storage Failures:** Rollback (delete JSON if receipt move fails)
4. **Dropbox Conflicts:** Detection via filename checking before save

## Performance Considerations

- OCR processing: 2-5 seconds typical (show progress)
- History loading: <1 second for 1000 entries (text-only table)
- Background thread for OCR to keep UI responsive
- File I/O operations are fast (no database overhead)

## Security Notes

- No authentication (trust-based by design)
- No encryption (local file system security)
- No sensitive data validation (user responsibility)
- Validate file types to prevent malicious uploads
