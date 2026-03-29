# Requirements: PayPT - Local-First Expense Tracker

## 1. Overview
PayPT is a standalone, local-first desktop application designed for internal company expense tracking. It allows employees to upload receipt images, which are then processed by a local OCR engine to extract key expense details. Users can review, correct OCR results, manually input additional information, and save expense records. All data, including expense details and receipt files, is stored in a designated local Dropbox-synced folder using a "file-per-entry" strategy to prevent sync conflicts, eliminating the need for a centralized server or cloud APIs. The system is trust-based, with no authentication or admin roles.

## 2. Stakeholders
- **Users (Company Employees):** Individuals who submit expense reports. They interact directly with the application to upload receipts, enter data, and manage their expense history.

## 3. Functional Requirements

### FR-001: First-Launch Configuration
- **Title**: Configure Dropbox Storage Path on First Launch
- **Priority**: Must
- **Description**: On first launch (when no config exists), the system shall present a setup dialog allowing the user to select the Dropbox-synced directory where all data and receipts will be stored. The path is persisted in a local config file.
- **Acceptance Criteria**:
    - Given the application is launched for the first time (no config file exists),
    - When the setup dialog is displayed,
    - Then the user can browse and select a directory, and upon confirmation the path is saved to a local config file and `data/` and `receipts/` sub-folders are created if they don't exist.
- **Dependencies**: None

### FR-002: Upload/Select Receipt File
- **Title**: User Uploads Receipt File
- **Priority**: Must
- **Description**: The system shall allow users to select or drag-and-drop a receipt file (PDF, JPG, PNG) into the application.
- **Acceptance Criteria**:
    - Given the user has a receipt file,
    - When the user selects or drags the file into the application,
    - Then the file path is captured and displayed in the UI.
- **Dependencies**: FR-001

### FR-003: Support Multiple Receipt File Types
- **Title**: System Supports PDF, JPG, PNG Receipts
- **Priority**: Must
- **Description**: The system shall process receipt files in PDF, JPG, and PNG formats. Multi-page PDFs must be supported — all pages are OCR'd and combined.
- **Acceptance Criteria**:
    - Given a valid PDF (single or multi-page), JPG, or PNG receipt file,
    - When the file is uploaded,
    - Then the system accepts the file and proceeds to OCR.
- **Dependencies**: FR-002

### FR-004: Perform Local OCR
- **Title**: Perform Local OCR on Receipt Image
- **Priority**: Must
- **Description**: The system shall perform OCR locally using Tesseract on the uploaded receipt to extract Date, Amount, Currency, and Vendor. No external cloud APIs are used.
- **Acceptance Criteria**:
    - Given an uploaded receipt image,
    - When local OCR is performed,
    - Then the system attempts to extract transaction date, amount, currency, and vendor information and pre-fills the corresponding form fields.
- **Dependencies**: FR-002, FR-003

### FR-005: Extract Transaction Date via OCR
- **Title**: OCR Extracts Transaction Date
- **Priority**: Must
- **Description**: The system shall extract the transaction date from the receipt using local OCR and pre-fill the "Transaction Date" field.
- **Acceptance Criteria**:
    - Given a receipt with a visible transaction date,
    - When local OCR is performed,
    - Then the system pre-fills the "Transaction Date" field with the extracted date.
- **Dependencies**: FR-004

### FR-006: Extract Amount via OCR
- **Title**: OCR Extracts Transaction Amount
- **Priority**: Must
- **Description**: The system shall extract the transaction amount from the receipt using local OCR and pre-fill the "Amount" field.
- **Acceptance Criteria**:
    - Given a receipt with a visible transaction amount,
    - When local OCR is performed,
    - Then the system pre-fills the "Amount" field with the extracted decimal value.
- **Dependencies**: FR-004

### FR-007: Extract Currency via OCR
- **Title**: OCR Extracts Transaction Currency
- **Priority**: Must
- **Description**: The system shall extract the currency from the receipt using local OCR and pre-fill the "Currency" field.
- **Acceptance Criteria**:
    - Given a receipt with a visible currency symbol or ISO code,
    - When local OCR is performed,
    - Then the system pre-fills the "Currency" field with the extracted currency (ISO format preferred).
- **Dependencies**: FR-004

### FR-008: Extract Vendor via OCR
- **Title**: OCR Extracts Vendor Name
- **Priority**: Must
- **Description**: The system shall extract the vendor name from the receipt using local OCR and pre-fill the "Vendor" field.
- **Acceptance Criteria**:
    - Given a receipt with a visible vendor name,
    - When local OCR is performed,
    - Then the system pre-fills the "Vendor" field with the extracted string.
- **Dependencies**: FR-004

### FR-009: Display OCR Progress
- **Title**: Show OCR Processing Progress
- **Priority**: Must
- **Description**: The system shall display a progress bar during OCR processing to inform the user of ongoing activity.
- **Acceptance Criteria**:
    - Given an OCR operation is in progress,
    - When the OCR engine is actively processing,
    - Then a visual progress indicator is displayed in the UI.
- **Dependencies**: FR-004

### FR-010: Data Entry Form with OCR Correction
- **Title**: Present Data Entry Form with Editable OCR Fields
- **Priority**: Must
- **Description**: The system shall present a single-screen form where users can review and correct OCR-extracted data (Date, Amount, Currency, Vendor) and manually input Payer Name, Description, and Payment Method.
- **Acceptance Criteria**:
    - Given OCR processing is complete,
    - When the form is displayed,
    - Then all OCR-extracted fields are editable, and empty fields for Payer Name, Description, and Payment Method are available.
- **Dependencies**: FR-004

### FR-011: Input Payer Name
- **Title**: User Inputs Payer Name
- **Priority**: Must
- **Description**: The system shall allow the user to manually enter their name as the "Payer Name".
- **Acceptance Criteria**:
    - Given the data entry form is displayed,
    - When the user types into the "Payer Name" field,
    - Then the input is accepted as a string.
- **Dependencies**: FR-010

### FR-012: Input Item Description with Character Limit
- **Title**: User Inputs Item Description (Max 50 chars)
- **Priority**: Must
- **Description**: The system shall allow the user to enter a "Description" limited to 50 characters, with a live character counter showing "X/50".
- **Acceptance Criteria**:
    - Given the data entry form is displayed,
    - When the user types into the "Description" field,
    - Then input is restricted to 50 characters and a live counter shows current/max count.
- **Dependencies**: FR-010

### FR-013: Select Payment Method
- **Title**: User Selects Payment Method
- **Priority**: Must
- **Description**: The system shall allow the user to select the Payment Method from: `Company Credit Card`, `Bank Account`, `Personal Card`.
- **Acceptance Criteria**:
    - Given the data entry form is displayed,
    - When the user interacts with the Payment Method field,
    - Then a dropdown presents the three options for selection.
- **Dependencies**: FR-010

### FR-014: Validate Required Fields
- **Title**: Validate All Required Fields Are Filled
- **Priority**: Must
- **Description**: The system shall validate that all fields (Payer Name, Date, Amount, Currency, Vendor, Description, Payment Method) are filled and a receipt is attached before committing.
- **Acceptance Criteria**:
    - Given a user attempts to commit with empty required fields or no receipt,
    - When the commit action is triggered,
    - Then the system prevents commit and highlights the missing/invalid fields.
- **Dependencies**: FR-010

### FR-015: Commit Expense - Rename and Move Receipt
- **Title**: Rename and Store Receipt on Commit
- **Priority**: Must
- **Description**: On commit, the receipt file is renamed to `YYYY-MM-DD_[Vendor]_[PayerName].ext` and moved to `[DropboxPath]/receipts/`.
- **Acceptance Criteria**:
    - Given an expense is committed,
    - When the receipt is processed,
    - Then the file exists at `[DropboxPath]/receipts/YYYY-MM-DD_[Vendor]_[PayerName].ext`.
- **Dependencies**: FR-014, FR-001

### FR-016: Commit Expense - Save JSON Data
- **Title**: Save Expense as Individual JSON File
- **Priority**: Must
- **Description**: On commit, the expense data is saved as `{timestamp}_{vendor}_{payer_name}.json` in the `[DropboxPath]/data/` folder. The JSON contains all fields plus the receipt file path.
- **Acceptance Criteria**:
    - Given an expense is committed,
    - When the data is saved,
    - Then a uniquely named `.json` file exists in `[DropboxPath]/data/` containing all expense fields.
- **Dependencies**: FR-014, FR-001

### FR-017: Display History Table
- **Title**: Display Table of Past Expenses
- **Priority**: Must
- **Description**: The system shall display a history table aggregating all JSON files from the `data/` folder, showing all past submissions.
- **Acceptance Criteria**:
    - Given the application is open,
    - When the history view is visible,
    - Then a table listing all expense entries (from JSON files) is displayed with columns for Date, Payer, Vendor, Amount, Currency, Description, Payment Method.
- **Dependencies**: FR-016, FR-001

### FR-018: Filter History by Payer Name
- **Title**: Filter History by Payer Name
- **Priority**: Must
- **Description**: Users can filter the history table by payer name (text search).
- **Acceptance Criteria**:
    - Given the history table is displayed,
    - When the user types a payer name in the filter,
    - Then only matching expenses are shown.
- **Dependencies**: FR-017

### FR-019: Filter History by Date Range
- **Title**: Filter History by Date Range
- **Priority**: Must
- **Description**: Users can filter the history table by selecting a start and end date.
- **Acceptance Criteria**:
    - Given the history table is displayed,
    - When the user selects a date range,
    - Then only expenses within that range are shown.
- **Dependencies**: FR-017

### FR-020: Filter History by Vendor
- **Title**: Filter History by Vendor/Supplier
- **Priority**: Must
- **Description**: Users can filter the history table by vendor name (text search).
- **Acceptance Criteria**:
    - Given the history table is displayed,
    - When the user types a vendor name in the filter,
    - Then only matching expenses are shown.
- **Dependencies**: FR-017

### FR-021: Load Entry for Editing
- **Title**: Load Expense for Modification
- **Priority**: Must
- **Description**: Clicking a history entry loads its data into the form for editing.
- **Acceptance Criteria**:
    - Given an expense is selected in the history table,
    - When the user initiates Edit,
    - Then the form is populated with all fields of that expense.
- **Dependencies**: FR-017, FR-010

### FR-022: Update Expense Data
- **Title**: Update Existing Expense Record
- **Priority**: Must
- **Description**: Users can modify fields and save changes. If vendor/payer/date change, both JSON and receipt files are renamed accordingly.
- **Acceptance Criteria**:
    - Given an expense is loaded for editing and fields are modified,
    - When the user saves,
    - Then the JSON file is updated (or renamed if key fields changed) and the receipt file is renamed if needed.
- **Dependencies**: FR-021

### FR-023: Replace Receipt on Edit
- **Title**: Replace Receipt File During Edit
- **Priority**: Must
- **Description**: During editing, users can upload a new receipt which replaces the old one (old file is deleted).
- **Acceptance Criteria**:
    - Given an expense is being edited and a new receipt is provided,
    - When saved,
    - Then the old receipt is deleted and the new one is stored with correct naming.
- **Dependencies**: FR-021

### FR-024: Delete Expense Entry
- **Title**: Delete Expense Record
- **Priority**: Must
- **Description**: Users can delete an expense, which removes both the JSON data file and the receipt file.
- **Acceptance Criteria**:
    - Given an expense is selected,
    - When the user triggers Delete and confirms,
    - Then both the `.json` file and the receipt file are permanently removed, and the history table refreshes.
- **Dependencies**: FR-017

### FR-025: History Auto-Refresh
- **Title**: Auto-Refresh History After Changes
- **Priority**: Must
- **Description**: The history table refreshes immediately after any commit, update, or delete operation.
- **Acceptance Criteria**:
    - Given an expense is committed, updated, or deleted,
    - When the operation completes,
    - Then the history table reflects the current state immediately.
- **Dependencies**: FR-017

### FR-026: Duplicate Expense Warning
- **Title**: Warn on Potential Duplicate Submission
- **Priority**: Must
- **Description**: The system shall warn the user if an expense with the same date, vendor, and amount already exists when committing a new entry.
- **Acceptance Criteria**:
    - Given a new expense is being committed,
    - When an existing entry has the same date, vendor, and amount,
    - Then the system displays a warning dialog and asks the user to confirm or cancel.
- **Dependencies**: FR-016, FR-017

### FR-027: Dropbox Conflict File Detection
- **Title**: Flag Dropbox Sync Conflict Files
- **Priority**: Should
- **Description**: The system shall detect Dropbox "conflicted copy" files in the `data/` folder and flag them in the UI so the user is aware of sync issues.
- **Acceptance Criteria**:
    - Given a file matching Dropbox's conflict naming pattern exists in the `data/` folder,
    - When the history table is loaded,
    - Then a warning indicator is shown to the user listing the conflicted files.
- **Dependencies**: FR-017

### FR-028: OCR Image Pre-processing
- **Title**: Apply Image Enhancement Before OCR
- **Priority**: Must
- **Description**: The system shall apply image pre-processing techniques (contrast enhancement, binarization, de-skew) to receipt images before OCR to improve extraction accuracy. The optimal strategy shall be determined through testing with sample receipts.
- **Acceptance Criteria**:
    - Given a receipt image is uploaded,
    - When OCR is initiated,
    - Then image pre-processing is applied before Tesseract processes the image.
- **Dependencies**: FR-004

## 4. Non-Functional Requirements

### NFR-001: OCR Processing Speed
- **Title**: OCR Completes Quickly
- **Priority**: Must
- **Description**: OCR processing for a single-page receipt shall complete within 5 seconds. Multi-page PDFs may take proportionally longer (up to 5 seconds per page).
- **Acceptance Criteria**:
    - Given a single-page receipt image,
    - When OCR is initiated,
    - Then extraction completes within 5 seconds.

### NFR-002: Application Startup Time
- **Title**: Lightweight and Fast Startup
- **Priority**: Must
- **Description**: The application shall start and display the main UI within 3 seconds.
- **Acceptance Criteria**:
    - Given the application is launched,
    - When loading completes,
    - Then the main window is fully interactive within 3 seconds.

### NFR-003: Data Durability
- **Title**: Reliable File-per-Entry Storage
- **Priority**: Must
- **Description**: All data persists as individual files in the Dropbox-synced folder and survives application restarts, crashes, and system reboots.
- **Acceptance Criteria**:
    - Given an expense is committed,
    - When the application is restarted,
    - Then all previously saved expenses appear in the history table.

### NFR-004: Single-Screen UI
- **Title**: Unified Single-Screen Interface
- **Priority**: Must
- **Description**: All core workflows (upload, OCR, data entry, history, edit, delete) operate within one main window.
- **Acceptance Criteria**:
    - Given any user workflow,
    - When performing the workflow,
    - Then no additional windows are opened (except file dialogs and confirmation dialogs).

### NFR-005: Cross-Platform Compatibility
- **Title**: macOS and Windows Support
- **Priority**: Must
- **Description**: The application shall run on both macOS and Windows using Python and PyQt6.
- **Acceptance Criteria**:
    - Given the application code,
    - When run on macOS or Windows with Python 3.10+,
    - Then all features work identically.

## 5. Constraints

- **GUI Framework**: Python 3.10+ with PyQt6
- **Offline Operation**: 100% offline — no internet calls permitted
- **No Cloud APIs**: OCR must use local Tesseract only
- **Storage**: File-per-entry JSON in Dropbox-synced folder
- **No Authentication**: Trust-based, name typed per submission
- **Description Limit**: Max 50 characters
- **Receipt Formats**: PDF (single + multi-page), JPG, PNG
- **OCR Language**: English only (v1)
- **Initial Deployment**: Run from Python; executable packaging deferred

## 6. Assumptions

- The Dropbox folder is already set up and syncing on the user's machine
- Users have Python 3.10+ installed (for initial development phase)
- Tesseract OCR is installed on the system (bundled in future executable)
- Receipts are primarily in English
- Expected volume: ~50 expenses/month
- All users are internal company employees operating in good faith

## 7. Out of Scope

- Executable packaging (PyInstaller) — deferred
- CSV/Excel export — deferred
- Multi-language OCR — deferred
- Admin/finance roles and approval workflows
- External integrations (accounting software, payment gateways)
- User authentication and authorization
- GDPR compliance (internal tool only)
- High-volume scalability (>50 expenses/month)

## 8. Success Criteria

- Application runs 100% locally with zero internet calls
- OCR pre-fills at least 3 of 4 fields (Date, Amount, Currency, Vendor) for typical receipts
- OCR completes within 5 seconds for single-page receipts
- Application starts within 3 seconds
- Files follow naming conventions: `{timestamp}_{vendor}_{payer}.json` and `YYYY-MM-DD_[Vendor]_[Payer].ext`
- File-per-entry storage avoids Dropbox sync conflicts
- Edit and delete workflows correctly manage both JSON and receipt files
- History table supports filtering by payer, date range, and vendor
- All features accessible without login

## 9. Resolved Questions

- **OCR Failure Handling**: Fields left empty when OCR fails — user fills them manually.
- **Duplicate Detection**: Yes — warn if same date/vendor/amount exists (FR-026).
- **Date Format**: `YYYY-MM-DD` for both display and storage.
- **Image Pre-processing**: Yes — apply contrast/de-skew/binarization; optimal strategy to be determined via testing (FR-028).
- **Dropbox Conflict Files**: Flag them in the UI (FR-027).

## 10. Open Questions

- None at this time.
