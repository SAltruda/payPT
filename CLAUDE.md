# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project: PayPT - Local-First Expense Tracker

A standalone desktop application for company expense tracking that operates entirely offline, using local OCR and Dropbox-synced file storage.

## Technology Stack

- **Language:** Python 3.10+
- **GUI Framework:** tkinter (built-in, no external dependencies)
- **OCR Engine:** pytesseract + Tesseract OCR binaries
- **Key Libraries:** Pillow (PIL), pdf2image, tkinterdnd2
- **Packaging:** PyInstaller (bundle Tesseract binaries with executable)
- **Deployment Targets:** Windows 10+ (64-bit), macOS 10.15+ (Catalina or later)

## Installation Configuration

- **Data Path:** User chooses directory for JSON expense files during installation (default: `./data/`)
- **Receipts Path:** User chooses directory for receipt files during installation (default: `./receipts/`)
- Paths should be stored in a config file (e.g., `config.json`) for runtime access
- Both paths should point to Dropbox-synced locations for multi-user sharing
- Receipt files are named: `YYYYMMDD_vendor_payer.ext` (e.g., `20231125_Starbucks_JohnDoe.pdf`)

## Project Structure

```
src/
  ocr/          - ReceiptProcessor class for OCR extraction
  storage/      - StorageManager for file-based persistence
  gui/          - tkinter UI with drag-drop, form, history table
  models/       - Expense dataclass and validation
  config/       - ConfigManager for settings persistence
data/           - Individual JSON files per expense entry (configurable)
receipts/       - Renamed receipt files (configurable)
config.json     - Application configuration file
```

See ARCHITECTURE.md for detailed component interfaces and implementation strategy.

## Critical Architecture Constraints

### Offline-First Requirements
- **100% local execution** - No internet connection required
- **No cloud APIs** - Use Tesseract OCR or similar local libraries only
- **No authentication** - Trust-based system where users type their name
- **Bundled dependencies** - OCR engine must be included in installer

### Storage Architecture
**Critical:** Use file-per-entry approach to prevent Dropbox sync conflicts:
- Each submission → individual JSON file in `data/` folder
- Filename format: `TIMESTAMP_PAYERNAME.json`
- Receipt files → `receipts/` folder with naming: `YYYYMMDD_[Vendor]_[PayerName].ext`
- **Do NOT use SQLite** - concurrent Dropbox access causes conflicts

## Data Schema

Each expense record contains:
- **ID** (UUID) - Auto-generated unique identifier
- **Payer Name** (String) - Manual input
- **Transaction Date** (Date) - OCR extracted, user validated
- **Amount** (Decimal) - OCR extracted, user validated
- **Currency** (String/ISO) - OCR extracted, user validated
- **Vendor** (String) - OCR extracted, user validated
- **Description** (String) - Manual input, **max 50 characters**
- **Payment Method** (Enum) - `Company Credit Card`, `Bank Account`, or `Personal Card`
- **Receipt Image** (File Path) - Reference to local file
- **Created At** (DateTime) - Timestamp when entry was first created (for audit trail)

## Workflow

### Creating Entries
1. User uploads receipt (PDF, JPG, PNG)
2. Local OCR extracts: Date, Amount, Currency, Vendor
3. User validates OCR data and enters: Name, Description (≤50 chars), Payment Method
4. Validation ensures all fields filled and receipt attached
5. System renames receipt → `YYYYMMDD_[Vendor]_[PayerName].ext`
6. System moves receipt to `receipts/` subfolder
7. System saves JSON to `data/` folder

### Editing Entries
- Users can modify existing expense records (JSON files in `data/`)
- Users can replace or update receipt files in `receipts/`
- When editing, maintain filename consistency for both JSON and receipt files
- History table should refresh to show updated data

## UI Requirements

- Single-screen interface
- Progress bar during OCR processing
- Live character counter for Description field (max 50)
- History table showing: Date, Vendor, Amount, Currency, Payer, Description (text only, no thumbnails)
- History table aggregates all JSON files from shared `data/` folder
- Click history row to load entry into form for editing

## Key Implementation Details

### OCR Processing
- Use background thread to keep UI responsive during 2-5 second processing
- Return OCRResult with optional fields and confidence scores
- Use regex patterns for date/amount/currency extraction
- Fuzzy matching for vendor names

### Storage Layer
- Load data and receipts directory paths from config file (set during installation)
- JSON filename: `{timestamp}_{vendor}_{payer_name}.json`
- Receipt filename: `{YYYYMMDD}_{vendor}_{payer_name}.{ext}`
- Support create, update, and delete operations on both JSON and receipt files
- Rollback on failure: delete JSON if receipt move fails
- Detect potential Dropbox conflicts via filename checking before save
- When updating entries, handle filename changes if vendor/payer/date fields modified

### GUI Components
- Single-screen layout with 4 sections: Upload, OCR Progress, Form, History
- Drag-drop support via tkinterdnd2
- Live character counter for Description field (50 max)
- History table shows text-only columns: Date, Vendor, Amount, Currency, Payer, Description
- History table aggregates all JSON files from `data/` folder
- Enable editing: clicking a history entry loads it into the form for modification
- Delete button to remove selected expense entry

### Data Model
- Use @dataclass for Expense with UUID id field
- PaymentMethod enum: Company Credit Card, Bank Account, Personal Card
- Implement to_json() and from_json() for serialization
- Validate description length ≤ 50 chars
- Include created_at datetime field for audit trail

### Error Handling
- OCR failures: Return empty fields with zero confidence scores
- Invalid file uploads: Show user-friendly error dialogs
- Storage failures: Rollback operations (delete JSON if receipt move fails)
- File validation: Check file types to prevent malicious uploads
- Dropbox conflicts: Detect via filename checking before save
See ARCHITECTURE.md for complete error handling strategy.

## Success Criteria

- Application runs without internet connectivity
- OCR pre-fills at least 3 of 4 fields (Date, Amount, Vendor, Currency)
- Files follow specified naming conventions
- File-per-entry storage prevents Dropbox conflicts
- All features accessible to all users (no roles)
