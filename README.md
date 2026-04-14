<img width="1584" height="672" alt="Gemini_Generated_Image_h1mlt9h1mlt9h1ml" src="https://github.com/user-attachments/assets/6a2eb3af-3127-424b-ab05-338ae2fa1135" />

# PayPT

**Local-first expense tracker with OCR receipt scanning.**

Drop a receipt, extract the data, store it as JSON in a synced folder. No server, no account, no internet required.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-green)
![Version](https://img.shields.io/badge/version-0.1.0-blue)
![License](https://img.shields.io/badge/license-MIT-blue)

## Screenshots

| | |
|---|---|
| ![Main window](docs/screenshots/main-window.png) | ![OCR extraction](docs/screenshots/ocr-extraction.png) |
| *Main window — add a new expense* | *OCR auto-fills date, amount, vendor* |
| ![History table](docs/screenshots/history-table.png) | ![Advanced filters](docs/screenshots/advanced-filters.png) |
| *History with global search* | *Advanced filters and export* |
| ![Summary report](docs/screenshots/summary-report.png) | ![Dark mode](docs/screenshots/dark-mode.png) |
| *Summary report dialog* | *Dark mode (View → 🌙 Dark Mode)* |

---

## Quick Start

### Prerequisites

- **Python 3.10+** ([download](https://www.python.org/downloads/))
- **Tesseract OCR 4.0+** -- **mandatory**; PayPT exits at startup if it is not on your PATH.

Install Tesseract for your OS before running the setup script:

| OS | Command |
|----|---------|
| macOS | `brew install tesseract` |
| Windows | `choco install tesseract` or [download installer](https://github.com/UB-Mannheim/tesseract/wiki) |
| Linux | `sudo apt install tesseract-ocr` |

### One-command setup

Clone the repo and run the setup script. It creates a virtual environment, installs everything, and launches PayPT:

**macOS / Linux:**
```bash
git clone https://github.com/SAltruda/payPT.git
cd payPT
./scripts/setup.sh
```

**Windows:**
```powershell
git clone https://github.com/SAltruda/payPT.git
cd payPT
scripts\setup.bat
```

### Manual setup

If you prefer to set things up yourself:

```bash
git clone https://github.com/SAltruda/payPT.git
cd payPT
python3 -m venv .venv
source .venv/bin/activate
# Windows (PowerShell):  .\.venv\Scripts\Activate.ps1
# Windows (cmd.exe):     .venv\Scripts\activate.bat
pip install .
paypt
```

On first launch, PayPT asks you to pick a folder for expense data. Any synced folder works -- Dropbox, Google Drive, OneDrive, iCloud Drive -- or a plain local directory if you don't need team sharing.

---

## Features

- **OCR extraction** -- Drop a receipt (JPG, PNG, PDF) and get date, amount, currency, vendor auto-filled
- **File-per-entry storage** -- One JSON + one receipt per expense, sync-conflict-resistant
- **Full CRUD** -- Create, edit, delete expenses with crash-safe writes
- **Advanced filtering** -- Search by payer, vendor, date range, amount range, category, payment method
- **CSV/Excel export** -- Export filtered results with one click
- **Expense summaries** -- Monthly/yearly breakdowns by category, payer, vendor
- **Receipt preview** -- View JPG/PNG/PDF receipts inline
- **Category system** -- 11 predefined categories plus custom entries
- **Dark mode** -- Persisted across sessions
- **Duplicate detection** -- Warns when date + vendor + amount match an existing expense
- **Sync conflict detection** -- Flags conflicted copies in the data folder

---

## How It Works

### Adding an expense

1. Drag a receipt onto the upload area (or click "Select Receipt...")
2. OCR extracts date, amount, currency, vendor (~2-5 seconds)
3. Review the extracted data, enter payer name, description, payment method
4. Click Submit -- receipt is renamed, moved, and a JSON record is created

### Editing / Deleting

- Double-click any row in the History table to load it into the form
- Modify fields and click Update, or click Delete to remove

### Filtering and export

- Use the global search box or click "Show Advanced Filters" for fine-grained filtering
- Click "Export..." to save filtered results as CSV or Excel

### Summaries

- Click "Summary Report" for monthly/yearly breakdowns by category, payer, vendor, and payment method

---

## System Requirements

| | Minimum |
|--|---------|
| **OS** | Windows 10+, macOS 10.15+, Ubuntu 20.04+ |
| **Python** | 3.10 or higher |
| **Tesseract** | 4.0 or higher |
| **RAM** | 2 GB (4 GB recommended) |
| **Disk** | 500 MB + space for receipts |

---

## Configuration

PayPT stores settings at a platform-specific location:

| OS | Path |
|----|------|
| Windows | `%APPDATA%\PayPT\config.json` |
| macOS | `~/Library/Application Support/PayPT/config.json` |
| Linux | `~/.config/PayPT/config.json` |

```json
{
  "dropbox_path": "/path/to/your/PayPT",
  "dark_mode": false,
  "version": "0.1.0"
}
```

Delete `config.json` to re-trigger the first-launch setup.

---

## Project Structure

```
PayPT/
├── paypt/                  # Application entry point
│   ├── __init__.py
│   ├── __main__.py
│   └── app.py
├── src/                    # Business logic
│   ├── config/             # Configuration management
│   ├── models/             # Data models (Expense, OCRResult, PaymentMethod)
│   ├── ocr/                # OCR engine, extractor, preprocessor
│   ├── storage/            # File-based persistence
│   └── ui/                 # PyQt6 GUI components
├── tests/                  # Test suite
├── scripts/                # Setup scripts (setup.sh, setup.bat)
├── docs/                   # Specification and roadmap
├── .github/                # CI workflows, issue templates
├── pyproject.toml          # Package metadata and dependencies (source of truth)
├── requirements.txt        # Convenience mirror of pyproject.toml runtime deps
└── LICENSE
```

### Data storage (user-configured folder)

```
YourSyncFolder/PayPT/
├── data/                   # Expense JSON files
│   └── 20260305T120000_starbucks_john-doe.json
└── receipts/               # Receipt images
    └── 2026-03-05_starbucks_john-doe.pdf
```

---

## Troubleshooting

### Tesseract not found

PayPT shows a dialog on startup if Tesseract is missing.

```bash
# Verify installation
tesseract --version

# If missing, install:
# macOS:   brew install tesseract
# Linux:   sudo apt install tesseract-ocr
# Windows: choco install tesseract
#          Then add C:\Program Files\Tesseract-OCR to PATH
```

### OCR not extracting data

- Ensure the receipt image is clear and high-resolution (300+ DPI)
- Try a different orientation or re-scan
- OCR is assistive -- you can always fill fields manually

### Application won't start

1. Verify Python 3.10+: `python3 --version`
2. Activate the virtual environment: `source .venv/bin/activate`
3. Reinstall: `pip install .`
4. Check logs:
   - macOS: `~/Library/Application Support/PayPT/paypt.log`
   - Linux: `~/.config/PayPT/paypt.log`
   - Windows: `%APPDATA%\PayPT\paypt.log`

---

## Development

```bash
git clone https://github.com/SAltruda/payPT.git
cd payPT
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

```bash
paypt                              # run the app
pytest                             # fast unit tests (OCR tests excluded by default)
pytest -m ocr_integration          # OCR tests only (requires Tesseract)
pytest -m ""                       # full suite: unit + OCR
ruff check .                       # lint
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for full guidelines.

---

## Architecture

**Design principles:**
- **Local-first** -- All processing on the user's machine, no internet needed
- **File-per-entry** -- Each expense is a separate JSON file to prevent sync conflicts
- **Trust-based** -- No authentication; users identify by name
- **Graceful degradation** -- OCR failures don't block manual entry

**Technology stack:**

| Component | Technology |
|-----------|------------|
| Language | Python 3.10+ |
| GUI | PyQt6 |
| OCR | Tesseract 4.0+ (via pytesseract) |
| Image processing | Pillow |
| PDF support | PyMuPDF |
| Data export | pandas + openpyxl |
| Storage | JSON files |

---

## License

MIT -- see [LICENSE](LICENSE) for details.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md) for planned features.

## Acknowledgments

- OCR powered by [Tesseract](https://github.com/tesseract-ocr/tesseract)
- GUI built with [PyQt6](https://www.riverbankcomputing.com/software/pyqt/)
- Architecture inspired by [Local-First Software](https://www.inkandswitch.com/local-first/)
