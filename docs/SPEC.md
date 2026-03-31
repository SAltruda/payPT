# Specification: Local-First Expense Tracker (Dropbox Integrated)

## 1. Project Overview
Develop a standalone desktop application for internal company expense tracking. The system must operate entirely locally, using local resources for OCR and data management. Data is persisted to a shared Dropbox folder to allow for "distributed" storage without a centralized server.

## 2. Core Architecture & Constraints
- **Deployment:** Standalone desktop executable (Windows/macOS).
- **Offline-First:** 100% of the logic must run without an internet connection.
- **No Cloud APIs:** OCR must be performed using local libraries (e.g., Tesseract OCR). No external API calls (Google Vision, AWS Textract, etc.) are permitted.
- **No Authentication:** The system relies on "Trust-Based" entry. Users identify themselves by typing their name per submission.
- **Storage:** All data and files must be saved to a specific local directory synced via Dropbox.

## 3. Data Schema
Each record must contain:
- **Payer Name:** (String) Manual input.
- **Transaction Date:** (Date) Extracted by OCR, user-validated.
- **Amount:** (Decimal) Extracted by OCR, user-validated.
- **Currency:** (String/ISO) Extracted by OCR, user-validated.
- **Vendor:** (String) Extracted by OCR, user-validated.
- **Description:** (String) Manual input. **Constraint: Max 50 characters.**
- **Payment Method:** (Enum) Selection: `Company Credit Card`, `Bank Account`, `Personal Card`.
- **Receipt Image:** (File Path) Reference to the local file.

## 4. Functional Workflow
1. **Upload:** User selects/drags a receipt (PDF, JPG, PNG).
2. **Local OCR:** System processes the image locally to extract Date, Amount, Currency, and Vendor.
3. **Data Entry:** User reviews extracted data and manually enters:
   - Their Name.
   - The Item Description (Max 50 chars).
   - The Payment Method.
4. **Validation:** System ensures a receipt is attached and all fields are filled.
5. **Commit:** - Rename the receipt file to: `YYYY-MM-DD_[Vendor]_[PayerName].ext`.
   - Move the file to the `receipts/` sub-folder in the Dropbox directory.
   - Append data to the local database/log.

## 4.5 Edit/Delete Workflow
1. **View History:** Users can see all past submissions in the history table.
2. **Edit Entry:** Clicking a history entry loads it into the form for modification.
3. **Update Data:** User modifies fields and clicks update/save.
4. **File Management:**
   - If vendor/payer/date changes, rename both JSON and receipt files accordingly.
   - If receipt is replaced, delete old receipt and save new one.
5. **Delete Entry:** User can delete an expense, which removes both JSON and receipt files.
6. **Refresh:** History table updates to reflect changes immediately.

## 5. Technical Implementation Details

### 5.1 Storage Strategy (Conflict Prevention)
Since the software is used by multiple people via Dropbox, a single SQLite database file may cause "Sync Conflicts."
**Requirement:** Implement a "File-per-Entry" approach:
- Save each submission as an individual `.json` file in a `data/` folder.
- The filename should be unique: `{timestamp}_{vendor}_{payer_name}.json`.
- Receipt files should be named: `YYYY-MM-DD_[Vendor]_[PayerName].ext`.
- The Application UI should aggregate these JSON files into a single view for the user to see history.

### 5.2 OCR Engine
- Use **Tesseract OCR** (or a similar C++/Python local library).
- The OCR engine must be bundled within the application installer so the user does not need to install dependencies.

### 5.3 UI Requirements
- Single-screen interface.
- Progress bar for local OCR processing.
- Live character counter for the "Description" field (max 50).
- Simple "History" table showing previous entries by reading the shared JSON files.

## 6. Definition of Done
- [ ] Application runs locally without any internet pings.
- [ ] OCR successfully identifies and pre-fills at least 3 of 4 fields (Date, Amount, Currency, Vendor).
- [ ] Files are saved with the correct naming convention: `{timestamp}_{vendor}_{payer}.json` and `YYYY-MM-DD_[Vendor]_[Payer].ext`.
- [ ] Data is stored in a format that avoids Dropbox sync conflicts (file-per-entry).
- [ ] No "Login" or "Admin" roles exist; all features are open to all users.
- [ ] Users can edit and delete existing expense entries.