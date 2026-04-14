# Changelog

All notable changes to PayPT will be documented in this file.

## [0.1.0] - 2026-04-13

### Added
- PyQt6 GUI application with expense form and history table
- Tesseract OCR pipeline for receipt data extraction (date, amount, currency, vendor)
- File-per-entry JSON storage with synced-folder-friendly naming (conflict-resistant for Dropbox, Google Drive, OneDrive, iCloud Drive)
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
- Sync conflict detection and warning (Dropbox-style `(Conflicted Copy)` files)
- Crash-safe write order (receipt-first, cleanup on failure)
- First-launch setup dialog for storage folder selection
- Tesseract missing detection with install instructions
- Rotating log files (5 x 1MB)
- Pytest suite covering models, config, storage, and OCR pipeline
- OCR tuned against 6 sample invoices; extraction quality depends on receipt clarity and orientation
