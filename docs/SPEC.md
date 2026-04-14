# Specification: Local-First Expense Tracker

## 1. Project Overview

A Python desktop application for expense tracking. The system operates entirely locally, using Tesseract OCR for receipt scanning and plain JSON files for storage. Data lives in a user-chosen synced folder (Dropbox, Google Drive, OneDrive, iCloud Drive, or a plain local directory) for optional team sharing without a centralized server.

## 2. Core Architecture

- **Deployment:** Installable Python package (`pip install .` exposes a `paypt` launcher). The `scripts/setup.sh` / `scripts/setup.bat` helpers wrap this for new users. Platform-native desktop bundles are deferred to a future release.
- **Offline-first:** 100% of logic runs without an internet connection.
- **No cloud APIs:** OCR is performed locally via Tesseract. No external API calls.
- **No authentication:** Trust-based entry. Users identify themselves by typing their name.
- **Storage:** All data and receipt files saved to a user-configured local directory (typically inside a cloud-synced folder).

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

Each expense is stored as an individual JSON file to prevent sync conflicts when multiple users share a folder via a sync provider (Dropbox, Google Drive, OneDrive, iCloud Drive, etc.).

- JSON filename: `{timestamp}_{vendor}_{payer}.json`
- Receipt filename: `YYYY-MM-DD_{vendor}_{payer}.ext`
- The UI aggregates all JSON files into a single history view

### 5.2 OCR Engine

- Tesseract OCR is a **mandatory external system dependency**. PayPT validates Tesseract availability during startup and exits with an install-instructions dialog if it is missing.
- Once the app has launched, OCR is *assistive within the expense form*: if extraction returns low-confidence or empty fields for a given receipt, the user can always fill them in manually.

### 5.3 UI

- PyQt6 desktop interface with a vertical navigation rail on the left (rotated labels) switching between two primary views: **New Expense** and **History**.
- **New Expense** view: receipt upload area (drag-and-drop or file picker) with inline receipt preview, progress bar during OCR, and an expense form with a 50-character description counter.
- **History** view: table of all expenses with global search, expandable "Advanced Filters" panel (payer, vendor, date range, amount range, currency, category, payment method), sorting, row-level Edit/Delete actions, CSV/Excel export, and a Summary Report dialog (monthly/yearly breakdowns by category, payer, vendor, payment method).
- Dark mode toggle in the View menu (persisted in user config).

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
