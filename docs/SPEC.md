# Specification: Local-First Expense Tracker

## 1. Project Overview

A Python desktop application for expense tracking. The system operates entirely locally, using Tesseract OCR for receipt scanning and plain JSON files for storage. Data lives in a user-chosen folder (typically Dropbox/Google Drive/OneDrive) for team sharing without a centralized server.

## 2. Core Architecture

- **Deployment:** Python application (clone + run). Desktop bundles deferred to a future release.
- **Offline-first:** 100% of logic runs without an internet connection.
- **No cloud APIs:** OCR is performed locally via Tesseract. No external API calls.
- **No authentication:** Trust-based entry. Users identify themselves by typing their name.
- **Storage:** All data and receipt files saved to a user-configured local directory.

## 3. Data Schema

Each expense record contains:

| Field | Type | Source |
|-------|------|--------|
| Payer Name | String | Manual input |
| Transaction Date | Date | OCR-extracted, user-validated |
| Amount | Decimal | OCR-extracted, user-validated |
| Currency | String (ISO) | OCR-extracted, user-validated |
| Vendor | String | OCR-extracted, user-validated |
| Description | String (max 50 chars) | Manual input |
| Payment Method | Enum | Selection: Company Credit Card, Bank Account, Personal Card |
| Category | String | Selection from 11 predefined + custom |
| Receipt Image | File path | Reference to local file |

## 4. Functional Workflow

### Adding an expense
1. User uploads a receipt (PDF, JPG, PNG) via drag-and-drop or file picker
2. Tesseract OCR extracts date, amount, currency, vendor
3. User reviews extracted data and enters payer name, description, payment method, category
4. System validates all required fields and receipt attachment
5. On submit: receipt is renamed and moved to `receipts/`, JSON record is created in `data/`

### Editing / Deleting
1. User selects an entry from the history table
2. Entry loads into the form for modification
3. On update: files are renamed if key fields changed, receipt replaced if a new one is uploaded
4. On delete: both JSON and receipt files are removed

## 5. Technical Details

### 5.1 Storage (File-per-Entry)

Each expense is stored as an individual JSON file to prevent sync conflicts when multiple users share a folder via Dropbox.

- JSON filename: `{timestamp}_{vendor}_{payer}.json`
- Receipt filename: `YYYY-MM-DD_{vendor}_{payer}.ext`
- The UI aggregates all JSON files into a single history view

### 5.2 OCR Engine

- Tesseract OCR (external system dependency)
- Startup validation checks for Tesseract and shows install instructions if missing
- OCR is assistive: manual entry is always available as fallback

### 5.3 UI

- PyQt6 desktop interface with tabbed sidebar navigation
- Progress bar during OCR processing
- Character counter on the description field (max 50)
- History table with global search, advanced filters, and sorting
- CSV/Excel export of filtered results
- Monthly/yearly summary reports
- Dark mode toggle (persisted)
- Receipt preview (inline image/PDF viewing)

## 6. Implemented Features (v0.1.0)

- [x] Runs locally without internet
- [x] OCR extracts 3-4 fields (date, amount, currency, vendor) from receipts
- [x] Correct file naming: `{timestamp}_{vendor}_{payer}.json` and `YYYY-MM-DD_{vendor}_{payer}.ext`
- [x] File-per-entry storage avoids sync conflicts
- [x] No login or admin roles
- [x] Full CRUD (create, edit, delete)
- [x] Advanced filtering and global search
- [x] CSV and Excel export
- [x] Monthly/yearly summary reports
- [x] Receipt preview
- [x] Category system (11 predefined + custom)
- [x] Dark mode
- [x] Duplicate detection
- [x] Sync conflict detection
