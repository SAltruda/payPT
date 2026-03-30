# PayPT - Local-First Expense Tracker

> **"Pay it. Receipt it. Paypt it."**
> *Where every payment meets its receipt.*

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-green)
![Status](https://img.shields.io/badge/status-experimental-orange)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Requirements](#-requirements)
- [Installation](#-installation)
- [Usage](#-usage)
  - [First Launch](#first-launch)
  - [Adding an Expense](#adding-an-expense)
  - [Editing an Expense](#editing-an-expense)
  - [Deleting an Expense](#deleting-an-expense)
  - [Viewing History](#viewing-history)
- [Configuration](#-configuration)
- [File Structure](#-file-structure)
- [Troubleshooting](#-troubleshooting)
- [Development](#-development)
- [Architecture](#-architecture)
- [License](#-license)

---

## 🎯 Overview

PayPT is a standalone desktop application designed for company expense tracking that operates entirely offline. Built on the principle of local-first software, it uses local OCR processing and file-based storage that can be synchronized via Dropbox for team collaboration—all without requiring internet connectivity or centralized servers.

**Key Philosophy:**
- 🔒 **100% Offline** - No internet connection required
- 💾 **Local-First** - All processing happens on your machine
- 🤝 **Trust-Based** - No authentication, no user management
- 📁 **File-Based** - Conflict-resistant storage via individual JSON files
- 🔄 **Dropbox-Ready** - Optional sync for team collaboration

---

## 🚀 Features

### Core Functionality
- ✅ **Offline OCR Processing** - Extract data from receipts using local Tesseract engine
- 🖱️ **Drag & Drop Upload** - Easy receipt upload via drag-and-drop interface
- 💾 **Conflict-Free Storage** - One JSON file per expense (Dropbox-friendly)
- 🔄 **Team Collaboration** - Share expenses via Dropbox without server infrastructure
- ✏️ **Edit & Delete** - Modify or remove existing expense entries
- 📊 **Sortable History** - View all expenses in a searchable, sortable table
- 🌍 **Unicode Support** - Handle international characters and currencies

### Advanced Features ✨ NEW
- 🔍 **Advanced Search & Filtering** - Global search, amount range, currency, category, payment method filters
- 📤 **CSV/Excel Export** - Export filtered expenses to CSV or Excel with one click
- 🖼️ **Receipt Preview** - View receipt images (JPG/PNG/PDF) directly in the form
- 🏷️ **Category System** - Organize expenses with 11 predefined categories or create custom ones
- 📈 **Expense Summaries** - Monthly/yearly reports with breakdowns by category, payer, vendor, payment method
- 🌙 **Dark Mode** - Toggle between light and dark themes (saved across sessions)

### Technical Features
- 🔁 **Atomic Operations** - No data corruption on failures
- 💰 **Decimal Precision** - Accurate financial calculations
- 📱 **Multi-Format Support** - Handles JPG, PNG, and PDF receipts
- 🔍 **Smart OCR** - Automatic data extraction with confidence scoring
- 🎨 **Modern UI** - Clean PyQt6 interface with responsive layout
- 📝 **Comprehensive Logging** - Rotating log files for troubleshooting

---

## 💻 Requirements

### System Requirements
- **Windows:** Windows 10 (64-bit) or later
- **macOS:** macOS 10.15 (Catalina) or later
- **Linux:** Ubuntu 20.04+ or equivalent
- **RAM:** 2 GB minimum, 4 GB recommended
- **Disk Space:** 500 MB for application + space for receipts

### Software Requirements
- **Python:** 3.10 or higher
- **Tesseract OCR:** v4.0 or higher (bundled in future releases)
- **Optional:** Dropbox desktop client for team synchronization

---

## 📦 Installation

### Current Method (Python Source)

**1. Install Prerequisites**

**Windows:**
```powershell
# Install Python 3.10+ from python.org

# Install Tesseract OCR
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
# Or use Chocolatey:
choco install tesseract

# Add Tesseract to PATH (typically):
# C:\Program Files\Tesseract-OCR
```

**macOS:**
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python 3.10+
brew install python@3.10

# Install Tesseract OCR
brew install tesseract
```

**Linux (Ubuntu/Debian):**
```bash
# Install Python 3.10+
sudo apt-get update
sudo apt-get install python3.10 python3.10-venv python3-pip

# Install Tesseract OCR
sudo apt-get install tesseract-ocr
```

**2. Clone Repository**

```bash
git clone https://github.com/SAltruda/payPT.git
cd payPT
git checkout experimental
```

**3. Create Virtual Environment**

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

**4. Install Dependencies**

```bash
pip install -r paypt_requirements.txt
```

**5. Run Application**

```bash
python main.py
```

---

## 📖 Usage

### First Launch

On first launch, PayPT will guide you through initial setup:

1. **Choose Dropbox Directory:**
   - Select the root folder where PayPT data will be stored
   - Example: `C:\Users\YourName\Dropbox\PayPT` (Windows)
   - Example: `~/Dropbox/PayPT` (macOS/Linux)

2. **Automatic Directory Creation:**
   - PayPT will create `data/` subdirectory for expense JSON files
   - PayPT will create `receipts/` subdirectory for receipt images

💡 **Team Setup:** All team members should point to the same Dropbox folder to share expenses.

---

### Adding an Expense

**Method 1: Drag & Drop (Recommended)**

1. **Upload Receipt:**
   - Drag a receipt file (PDF, JPG, or PNG) onto the upload area
   - Or click **"Select Receipt..."** to browse for files

2. **Wait for OCR Processing:**
   - Progress bar shows OCR extraction status (~2-5 seconds)
   - The system will attempt to extract:
     - Transaction Date
     - Amount
     - Currency
     - Vendor Name

3. **Review & Complete Form:**
   - **Verify OCR Data:** Check extracted date, amount, currency, and vendor
   - **Enter Payer Name:** Type your full name (trust-based identification)
   - **Add Description:** Brief description (max 50 characters)
   - **Select Payment Method:** Choose from:
     - Company Credit Card
     - Bank Account
     - Personal Card

4. **Submit:**
   - Click **"Submit"** button
   - Receipt is renamed and moved to `receipts/` folder
   - JSON record is created in `data/` folder
   - History table refreshes automatically

**File Naming Convention:**
- Receipt: `YYYYMMDD_Vendor_PayerName.ext`
- JSON: `TIMESTAMP_Vendor_PayerName.json`

---

### Editing an Expense

1. **Select Expense:**
   - Double-click any row in the History table
   - Or single-click and press **Enter**

2. **Modify Fields:**
   - The expense details load into the form
   - Make changes to any field
   - Update receipt image if needed

3. **Save Changes:**
   - Click **"Update"** button (replaces Submit when editing)
   - Both JSON and receipt files are updated
   - Files are renamed if vendor, payer, or date changed

---

### Deleting an Expense

1. **Load Expense:**
   - Double-click the expense in History table to load it

2. **Delete:**
   - Click **"Delete"** button (visible only when editing)
   - Confirm deletion in the dialog

3. **Result:**
   - JSON file is removed from `data/` folder
   - Receipt file is removed from `receipts/` folder
   - History table updates immediately

---

### Viewing History

**History Table Features:**
- **Columns:** Date | Payer | Vendor | Amount | Currency | Category | Description | Payment | Actions
- **Sorting:** Click any column header to sort
- **Global Search:** Search across all fields simultaneously
- **Advanced Filters:** Filter by payer, vendor, date range, amount range, currency, category, payment method
- **Refresh:** Click refresh icon to reload data
- **Edit:** Click "Edit" button or double-click any row
- **Delete:** Click "Delete" button with confirmation

**Data Source:**
- Aggregates all JSON files from `data/` folder
- Shows expenses from all team members (if using shared Dropbox)
- Automatically updates after submit/update/delete operations

---

### Using Advanced Search & Filtering ✨

**Global Search:**
1. Use the global search box at the top of the history table
2. Type any keyword - searches across all fields (payer, vendor, description, amount, date, etc.)
3. Results update in real-time as you type

**Advanced Filters:**
1. Click **"Show Advanced Filters"** button
2. Use any combination of filters:
   - **Payer:** Filter by payer name (partial match)
   - **Vendor:** Filter by vendor name (partial match)
   - **Description:** Search in descriptions
   - **Currency:** Dropdown of all currencies in your expenses
   - **Category:** Dropdown of all categories used
   - **Payment Method:** Filter by payment type
   - **Amount Range:** Set minimum and/or maximum amounts
   - **Date Range:** Use "From" and "To" date pickers
3. All filters work together (AND logic)
4. Click **"Clear All Filters"** to reset
5. Window title shows filtered count: "Showing X of Y expenses"

---

### Exporting Data ✨

**CSV Export:**
1. Apply any filters you want (or leave unfiltered for all expenses)
2. Click **"Export..."** button
3. Select **"Export to CSV"**
4. Choose save location (auto-named: `paypt_expenses_YYYYMMDD_HHMMSS.csv`)
5. File includes all visible columns respecting current filters

**Excel Export:**
1. Apply any filters you want
2. Click **"Export..."** button
3. Select **"Export to Excel"**
4. Choose save location (auto-named: `paypt_expenses_YYYYMMDD_HHMMSS.xlsx`)
5. Excel file includes:
   - All expense data in a formatted table
   - Auto-adjusted column widths
   - Professional formatting

**Use Cases:**
- Send monthly expense reports to accounting
- Analyze spending patterns in Excel
- Import into other financial tools
- Create backups of expense data

---

### Using Categories ✨

**Assigning Categories:**
1. When adding or editing an expense, use the **Category** dropdown
2. Choose from 11 predefined categories:
   - Meals & Entertainment
   - Travel
   - Transportation
   - Office Supplies
   - Software & Subscriptions
   - Marketing & Advertising
   - Professional Services
   - Training & Education
   - Equipment & Hardware
   - Utilities
   - Other
3. Or type a custom category name (editable dropdown)

**Filtering by Category:**
1. Open Advanced Filters
2. Use the **Category** dropdown
3. Select a category to see only those expenses

**Category in Reports:**
- Categories appear in history table
- Included in CSV/Excel exports
- Available in expense summaries

---

### Viewing Expense Summaries ✨

**Opening Summary Report:**
1. Click **"Summary Report"** button in the history table
2. Summary dialog opens with comprehensive statistics

**Period Selection:**
- **All Time:** View total statistics across all expenses
- **Full Year:** Select a specific year (e.g., "2026 (Full Year)")
- **Specific Month:** Select any month (e.g., "March 2026")

**Overview Tab:**
- **Total Expenses:** Sum in primary currency
- **Average Expense:** Mean amount
- **Smallest/Largest:** Min and max expenses
- **Expense Count:** Number of transactions
- **Currency Breakdown:** Totals per currency

**Breakdown Tabs:**
- **By Category:** See spending per category
- **By Payer:** Track individual spending
- **By Payment Method:** Compare credit card vs cash usage
- **By Vendor:** Identify frequent merchants

**All tables are:**
- Sortable by clicking headers
- Show total amount and transaction count
- Update dynamically when changing periods

---

### Using Dark Mode ✨

**Enabling Dark Mode:**
1. Click **View** menu in the menu bar
2. Click **"🌙 Dark Mode"**
3. Theme switches immediately
4. Preference is saved automatically

**Theme Features:**
- **Dark Theme:** Dark backgrounds (#1e1e1e), light text (#e0e0e0)
- **Light Theme:** White backgrounds, dark text
- **Comprehensive:** All UI components styled consistently
- **Persistent:** Your choice is remembered across sessions

**Toggle Anytime:**
- Use View menu → Dark Mode checkbox
- Changes apply instantly to all windows
- No restart required

---

### Receipt Preview ✨

**Viewing Receipt Preview:**
1. When uploading a receipt, a preview appears below the drop zone
2. Preview shows:
   - Images (JPG, PNG): Scaled to fit (400x300)
   - PDFs: First page converted to image
3. Aspect ratio is preserved
4. Scroll if needed for large images

**When Editing:**
- Existing receipt is previewed when you load an expense for editing
- Upload a new receipt to replace it - preview updates immediately
- Preview helps verify you're editing the correct expense

**Supported Formats:**
- ✅ JPG/JPEG
- ✅ PNG
- ✅ PDF (first page only)

---

## ⚙️ Configuration

### Configuration File Location

PayPT stores settings in a platform-specific location:

- **Windows:** `C:\Users\YourName\AppData\Local\PayPT\config.json`
- **macOS:** `~/Library/Application Support/PayPT/config.json`
- **Linux:** `~/.config/PayPT/config.json`

### Configuration File Format

```json
{
  "dropbox_path": "/Users/YourName/Dropbox/PayPT",
  "dark_mode": false,
  "version": "1.0.0"
}
```

**Configuration Options:**
- `dropbox_path`: Path to Dropbox folder for syncing expenses
- `dark_mode`: Theme preference (true = dark, false = light)
- `version`: Application version for migration tracking

**Changing Dropbox Path:**

1. Close PayPT
2. Edit `config.json` with a text editor
3. Update `dropbox_path` to new location
4. Restart PayPT

**Resetting Configuration:**

Delete the `config.json` file to trigger first-launch setup dialog on next start.

---

## 📁 File Structure

```
PayPT/                              # Application directory
├── src/
│   ├── config/
│   │   ├── config_manager.py       # Configuration management
│   │   └── __init__.py
│   ├── models/
│   │   ├── expense.py              # Expense data model
│   │   └── __init__.py
│   ├── ocr/
│   │   ├── engine.py               # OCR engine interface
│   │   ├── extractor.py            # Data extraction logic
│   │   ├── preprocessor.py         # Image preprocessing
│   │   └── __init__.py
│   ├── storage/
│   │   ├── storage_manager.py      # File-based persistence
│   │   └── __init__.py
│   └── ui/
│       ├── dialogs.py              # Dialog windows
│       ├── expense_form.py         # Expense input form
│       ├── history_table.py        # Expense history table
│       ├── main_window.py          # Main application window
│       ├── setup_dialog.py         # First-launch setup
│       └── __init__.py
├── tests/                          # Test suite
├── main.py                         # Application entry point
├── paypt_requirements.txt          # Python dependencies
└── README.md                       # This file

Dropbox/PayPT/                      # Data directory (configured by user)
├── data/                           # Expense JSON files
│   ├── 20260305120000000_Starbucks_JohnDoe.json
│   ├── 20260305130000000_Amazon_JaneSmith.json
│   └── ...
└── receipts/                       # Receipt images
    ├── 20260305_Starbucks_JohnDoe.pdf
    ├── 20260305_Amazon_JaneSmith.jpg
    └── ...
```

### Expense JSON Format

Each expense is stored as an individual JSON file:

```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "payer_name": "John Doe",
  "transaction_date": "2026-03-05",
  "amount": "45.67",
  "currency": "USD",
  "vendor": "Starbucks",
  "description": "Team coffee meeting",
  "payment_method": "Company Credit Card",
  "category": "Meals & Entertainment",
  "receipt_filename": "20260305_Starbucks_JohnDoe.pdf",
  "json_filename": "20260305143000_Starbucks_JohnDoe.json",
  "created_at": "2026-03-05T14:30:00",
  "updated_at": "2026-03-05T14:30:00"
}
```

**Field Descriptions:**
- `id`: Unique UUID for the expense
- `payer_name`: Name of person who paid (trust-based)
- `transaction_date`: Date of transaction (YYYY-MM-DD)
- `amount`: Expense amount as decimal string
- `currency`: ISO currency code (USD, EUR, GBP, etc.)
- `vendor`: Merchant or vendor name
- `description`: Brief description (max 50 characters)
- `payment_method`: One of: Company Credit Card, Bank Account, Personal Card
- `category`: Expense category (optional, default empty)
- `receipt_filename`: Name of receipt file in receipts/ folder
- `json_filename`: Name of this JSON file in data/ folder
- `created_at`: ISO timestamp when expense was created
- `updated_at`: ISO timestamp when expense was last modified

---

## 🔧 Troubleshooting

### Application Won't Start

**Problem:** Double-clicking `main.py` does nothing or shows errors

**Solutions:**

1. **Verify Python Installation:**
   ```bash
   python --version  # Should show 3.10 or higher
   ```

2. **Activate Virtual Environment:**
   ```bash
   # Windows
   .venv\Scripts\activate

   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r paypt_requirements.txt
   ```

4. **Check Logs:**
   - Windows: `C:\Users\YourName\AppData\Local\PayPT\paypt.log`
   - macOS: `~/Library/Application Support/PayPT/paypt.log`
   - Linux: `~/.config/PayPT/paypt.log`

---

### Tesseract OCR Not Found

**Problem:** Application shows "Tesseract OCR not found" dialog on startup

**Solutions:**

1. **Verify Tesseract Installation:**
   ```bash
   # Windows (in CMD or PowerShell)
   tesseract --version

   # macOS/Linux
   which tesseract
   tesseract --version
   ```

2. **Check Tesseract PATH (Windows):**
   - Tesseract should be at: `C:\Program Files\Tesseract-OCR\tesseract.exe`
   - Add to System PATH if missing:
     - Settings → System → About → Advanced system settings
     - Environment Variables → System variables → Path → Edit
     - Add: `C:\Program Files\Tesseract-OCR`

3. **Reinstall Tesseract:**
   - **Windows:** Download from [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
   - **macOS:** `brew reinstall tesseract`
   - **Linux:** `sudo apt-get install --reinstall tesseract-ocr`

---

### OCR Not Extracting Data

**Problem:** Receipt uploads but no fields are populated

**Solutions:**

1. **Check Receipt Quality:**
   - Ensure image is clear and high-resolution (min 300 DPI recommended)
   - Avoid blurry, dark, or low-contrast images
   - Try scanning again with better lighting

2. **Try Different Receipt Orientation:**
   - OCR attempts multiple rotations automatically
   - Manually rotate image before upload if needed

3. **Supported Formats:**
   - JPG/JPEG: ✅ Fully supported
   - PNG: ✅ Fully supported
   - PDF: ✅ Supported (first page extracted)

4. **Manual Entry:**
   - OCR is assistive, not required
   - Manually enter all fields if OCR fails

---

### Dropbox Sync Conflicts

**Problem:** Seeing "(conflicted copy)" files in data or receipts folder

**Solutions:**

1. **File-Per-Entry Design:**
   - PayPT uses unique filenames to minimize conflicts
   - Each expense is a separate file (not a shared database)

2. **Resolve Conflicts Manually:**
   - Compare conflicted files
   - Keep the most recent/accurate version
   - Delete conflicted copies
   - PayPT will only show files without "(conflicted copy)" in filename

3. **Best Practices:**
   - Ensure Dropbox is fully synced before using PayPT
   - Avoid simultaneous edits of the same expense by multiple users
   - Use unique, descriptive payer names to identify entries

---

### Permission Errors

**Problem:** Cannot write to data or receipts directory

**Solutions:**

1. **Check Directory Permissions:**
   ```bash
   # macOS/Linux - ensure write access
   ls -ld ~/Dropbox/PayPT
   chmod -R u+w ~/Dropbox/PayPT
   ```

2. **Run with Administrator Rights (Windows):**
   - Right-click Command Prompt → Run as Administrator
   - Navigate to PayPT directory
   - Run: `python main.py`

3. **Choose Different Directory:**
   - Delete config: `AppData\Local\PayPT\config.json` (Windows)
   - Restart PayPT and select accessible directory

---

## 👨‍💻 Development

### Running from Source

```bash
# Clone and setup
git clone https://github.com/SAltruda/payPT.git
cd payPT
git checkout experimental

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# Install dependencies
pip install -r paypt_requirements.txt

# Run application
python main.py
```

---

### Running Tests

```bash
# Install test dependencies (if not already installed)
pip install pytest pytest-cov pytest-qt

# Run all tests
pytest

# Run with coverage report
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_storage.py

# View coverage report
open htmlcov/index.html  # macOS
start htmlcov/index.html # Windows
xdg-open htmlcov/index.html # Linux
```

---

### Code Quality Tools

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

---

### Project Structure

```
src/
├── config/          # Configuration management
│   └── config_manager.py - Handles app settings and first-launch setup
├── models/          # Data models
│   └── expense.py - Expense dataclass with validation
├── ocr/             # OCR processing pipeline
│   ├── engine.py - Tesseract OCR interface
│   ├── extractor.py - Field extraction logic
│   └── preprocessor.py - Image preprocessing
├── storage/         # File-based persistence
│   └── storage_manager.py - JSON file operations
└── ui/              # PyQt6 GUI components
    ├── dialogs.py - Error/confirmation dialogs
    ├── expense_form.py - Expense input form
    ├── history_table.py - Expense history table
    ├── main_window.py - Main application window
    └── setup_dialog.py - First-launch configuration
```

---

### Contributing

1. Fork the repository
2. Create a feature branch:
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. Make your changes and add tests
4. Ensure all tests pass:
   ```bash
   pytest
   ```
5. Commit your changes:
   ```bash
   git commit -m 'Add amazing feature'
   ```
6. Push to your fork:
   ```bash
   git push origin feature/amazing-feature
   ```
7. Open a Pull Request to the `experimental` branch

---

## 🏗️ Architecture

### Design Principles

- **Local-First:** All processing occurs on the user's machine
- **Offline-Capable:** No internet connection required for any operation
- **File-Per-Entry:** Each expense is a separate JSON file to prevent Dropbox conflicts
- **Trust-Based:** No authentication—users identify themselves by name
- **Graceful Degradation:** OCR failures don't block manual entry

---

### Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Language** | Python 3.10+ | Cross-platform compatibility |
| **GUI Framework** | PyQt6 | Modern, native-looking interface |
| **OCR Engine** | Tesseract 4.0+ | Local receipt text extraction |
| **Image Processing** | Pillow (PIL) | Image manipulation and preprocessing |
| **PDF Support** | pdf2image, pypdfium2 | PDF to image conversion |
| **Storage** | JSON files | Simple, conflict-resistant persistence |
| **Data Validation** | Python dataclasses | Type-safe expense records |

---

### OCR Pipeline

```
Receipt Upload
    ↓
[Is PDF?] → Yes → PDF to Image (first page)
    ↓ No
Image Preprocessing
    ↓
Grayscale Conversion
    ↓
Tesseract OCR (PSM 6)
    ↓
[Success?] → No → Rotation Fallback (90°, 180°, 270°)
    ↓ Yes
Text Extraction
    ↓
Regex Pattern Matching
    ├─ Date (multiple formats)
    ├─ Amount (decimal numbers)
    ├─ Currency (symbols & codes)
    └─ Vendor (fuzzy matching)
    ↓
Confidence Scoring
    ↓
Return OCR Results
```

---

### Storage Architecture

**Why File-Per-Entry?**

Traditional SQLite databases create sync conflicts in Dropbox when multiple users access simultaneously. PayPT uses individual JSON files with unique timestamps to ensure conflict-free collaboration.

**Filename Strategy:**
- **JSON:** `{timestamp}_{vendor}_{payer}.json`
  - Example: `20260305123045678_Starbucks_JohnDoe.json`
- **Receipt:** `YYYYMMDD_{vendor}_{payer}.{ext}`
  - Example: `20260305_Starbucks_JohnDoe.pdf`

**Atomic Operations:**
- Writes to temporary files first
- Renames on success (atomic operation)
- Rollback on failure (deletes partial writes)
- No data corruption possible

---

## 📄 License

MIT License

Copyright (c) 2026 PayPT Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## 🙏 Acknowledgments

- Built with [Claude Sonnet 4.5](https://www.anthropic.com/claude) AI pair programming
- OCR powered by [Tesseract](https://github.com/tesseract-ocr/tesseract)
- GUI built with [PyQt6](https://www.riverbankcomputing.com/software/pyqt/)
- File-first architecture inspired by [Local-First Software](https://www.inkandswitch.com/local-first/)

---

## 📞 Support

- **Repository:** [github.com/SAltruda/payPT](https://github.com/SAltruda/payPT)
- **Issues:** [Report bugs and feature requests](https://github.com/SAltruda/payPT/issues)
- **Branch:** `experimental` (active development)

---

## 🔮 Roadmap

### Recently Completed ✅
- [x] **Advanced search and filtering in history table** - Global search + 7 filter types
- [x] **Export to CSV/Excel** - One-click export with proper formatting
- [x] **Receipt image preview in form** - Visual verification of receipts
- [x] **Category/tag system for expenses** - 11 predefined + custom categories
- [x] **Monthly/yearly expense summaries** - Comprehensive reports with breakdowns
- [x] **Dark mode theme** - Toggle between light/dark with persistence

### Planned Features
- [ ] Standalone executable (Windows/macOS/Linux)
- [ ] PyInstaller bundling with embedded Tesseract
- [ ] Multi-currency conversion support with exchange rates
- [ ] Budget tracking and alerts
- [ ] Receipt OCR confidence indicators
- [ ] Bulk edit operations
- [ ] Custom expense fields

### Future Considerations
- [ ] Android/iOS mobile apps (with same Dropbox backend)
- [ ] Improved OCR accuracy with machine learning models
- [ ] Batch receipt upload
- [ ] Receipt annotation tools
- [ ] Integration with accounting software (QuickBooks, Xero)
- [ ] Automated expense categorization via ML
- [ ] Multi-language support for OCR

---

**Made with ❤️ for expense tracking simplicity**

*Version: Experimental (PyQt6 Branch)*
*Last Updated: March 2026*

---

> **"Pay it. Receipt it. Paypt it."**
> *Where every payment meets its receipt.*
