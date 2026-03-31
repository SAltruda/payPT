# PayPT

**Local-first desktop expense tracker with OCR.**

Drop a receipt, extract the data, store it as a JSON file in a Dropbox-synced folder. No server, no account, no internet required.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-green)
![Version](https://img.shields.io/badge/version-0.1.0--alpha-orange)
![License](https://img.shields.io/badge/license-MIT-blue)

<!-- Screenshots go here once captured
![Main Window](docs/screenshots/main-window.png)
-->

## Quick Start

```bash
# Prerequisites: Python 3.10+, Tesseract OCR
# macOS: brew install tesseract
# Windows: choco install tesseract
# Linux: sudo apt install tesseract-ocr

git clone https://github.com/SAltruda/payPT.git
cd payPT
pip install -r requirements.txt
python main.py
```

On first launch you'll select a folder for expense data (ideally inside your Dropbox).

## Current Status

**v0.1.0-alpha** — Functional but not yet packaged for non-technical users. Works well for small teams tracking ~50 expenses/month. Run from Python source; standalone executables are planned.

## Why Local-First?

Most expense trackers need a server, an account, or a subscription. PayPT works offline: OCR runs locally via Tesseract, data lives as plain JSON files, and team sharing works through any folder-sync service (Dropbox, Google Drive, OneDrive). Each expense is one file, so sync conflicts are rare and recoverable.

## Features

- **OCR extraction** — Drop a receipt (JPG, PNG, PDF) and get date, amount, currency, vendor auto-filled
- **File-per-entry storage** — One JSON + one receipt file per expense, Dropbox-conflict-resistant
- **Full CRUD** — Create, edit, delete expenses with crash-safe write order
- **Advanced filtering** — Search by payer, vendor, date range, amount range, category, payment method
- **CSV/Excel export** — Export filtered results with one click (requires pandas, openpyxl)
- **Expense summaries** — Monthly/yearly breakdowns by category, payer, vendor
- **Receipt preview** — View JPG/PNG/PDF receipts inline in the form
- **Category system** — 11 predefined categories plus custom entries
- **Dark mode** — Persisted across sessions
- **Duplicate detection** — Warns when date + vendor + amount match an existing expense
- **Dropbox conflict detection** — Flags "conflicted copy" files in the data folder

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
pip install -r requirements.txt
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

- **Windows:** `C:\Users\YourName\AppData\Roaming\PayPT\config.json`
- **macOS:** `~/Library/Application Support/PayPT/config.json`
- **Linux:** `~/.config/PayPT/config.json`

### Configuration File Format

```json
{
  "dropbox_path": "/Users/YourName/Dropbox/PayPT",
  "dark_mode": false,
  "version": "0.1.0"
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
PayPT/
├── src/
│   ├── config/config_manager.py    # Configuration management
│   ├── models/expense.py           # Expense data model
│   ├── ocr/
│   │   ├── engine.py               # OCR engine interface
│   │   ├── extractor.py            # Data extraction logic
│   │   └── preprocessor.py         # Image preprocessing
│   ├── storage/storage_manager.py  # File-based persistence
│   └── ui/
│       ├── expense_form.py         # Expense input form
│       ├── history_table.py        # History table with search/export
│       ├── main_window.py          # Main application window
│       ├── sidebar.py              # Navigation sidebar
│       ├── new_expense_view.py     # New expense view
│       └── themes.py               # Light/dark theme styles
├── tests/                          # 97 unit tests
│   └── fixtures/ocr_samples/       # OCR test images
├── docs/SPEC.md                    # Original product specification
├── .github/
│   ├── workflows/ci.yml            # CI pipeline
│   ├── ISSUE_TEMPLATE/             # Bug report / feature request forms
│   ├── pull_request_template.md    # PR checklist
│   └── dependabot.yml              # Dependency updates
├── main.py                         # Application entry point
├── pyproject.toml                  # Package config (source of truth)
├── requirements.txt                # Convenience dependency list
├── CHANGELOG.md
├── CONTRIBUTING.md
└── LICENSE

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
   pip install -r requirements.txt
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
git clone https://github.com/SAltruda/payPT.git
cd payPT
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -e ".[dev]"
python main.py
```

---

### Running Tests

```bash
pip install -e ".[dev]"    # install with dev tools (pytest, ruff, build)
pytest                      # unit tests
pytest -m ocr_integration  # OCR tests (requires Tesseract)
pytest -v                   # all tests, verbose
```

---

### Code Quality Tools

```bash
ruff check .       # lint
ruff check --fix . # auto-fix lint issues
python -m build    # verify packaging
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for full contributor guidelines.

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
| **PDF Support** | PyMuPDF | PDF to image conversion |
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

**Crash-Safe Write Order:**
- Receipt file is copied first (orphan receipts are harmless)
- JSON metadata is written after receipt is safely stored
- On failure, partial writes are cleaned up
- UUID-based identity survives file renames during edits

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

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
- **Branch:** `master` (active development)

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

*Version: 0.1.0-alpha*
*Last Updated: March 2026*

---

> **"Pay it. Receipt it. Paypt it."**
> *Where every payment meets its receipt.*
