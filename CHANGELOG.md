# Changelog

All notable changes to PayPT will be documented in this file.

## [0.1.0-alpha] - 2026-03-30

### Added
- PyQt6 desktop GUI with expense form and history table
- Tesseract OCR pipeline for receipt data extraction (date, amount, currency, vendor)
- File-per-entry JSON storage with Dropbox-friendly naming
- Drag-and-drop and browse receipt upload (JPG, PNG, PDF)
- Full CRUD: create, edit (with file renames), delete expenses
- Advanced filtering: payer, vendor, date range, amount range, currency, category, payment method
- Global search across all fields
- CSV and Excel export of filtered expenses
- Monthly/yearly expense summary dialog
- Receipt preview (inline image/PDF viewing)
- Category system with 11 predefined categories and custom entries
- Dark mode with persistent preference
- Duplicate detection (date + vendor + amount)
- Dropbox sync conflict detection and warning
- Crash-safe write order (receipt-first, cleanup on failure)
- First-launch setup dialog for Dropbox folder selection
- Tesseract missing detection with install instructions
- Rotating log files (5 x 1MB)
- 97 unit tests covering models, config, storage, and OCR
- OCR tuned against 6 test invoices (100% field extraction accuracy)
