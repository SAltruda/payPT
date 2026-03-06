# PayPT - Local-First Expense Tracker

> A standalone desktop application for company expense tracking that operates entirely offline, using local OCR and Dropbox-synced file storage.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Tests](https://img.shields.io/badge/tests-177%2F183%20passing-brightgreen)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 📋 Table of Contents

- [Features](#-features)
- [Requirements](#-requirements)
- [Installation](#-installation)
  - [End Users (Windows)](#end-users-windows)
  - [End Users (macOS)](#end-users-macos)
  - [Developers](#developers)
- [Usage](#-usage)
- [Configuration](#-configuration)
- [Troubleshooting](#-troubleshooting)
- [Development](#-development)
- [Architecture](#-architecture)
- [License](#-license)

---

## 🚀 Features

### Core Functionality
- ✅ **100% Offline** - No internet connection required
- 📸 **OCR Receipt Processing** - Automatic data extraction from receipts
- 🖱️ **Drag & Drop Upload** - Easy receipt upload via drag-and-drop
- 💾 **File-Based Storage** - One JSON file per expense (Dropbox-friendly)
- 🔄 **Dropbox Sync** - Share expenses across team via Dropbox
- ✏️ **Edit & Delete** - Modify or remove existing expenses
- 📊 **History Table** - View all expenses in sortable table

### Technical Features
- 🔒 **Thread-Safe** - Concurrent operations supported
- 🔁 **Atomic Writes** - No data corruption on failures
- 🌍 **Unicode Support** - Handle international characters
- 💰 **Decimal Precision** - Accurate financial calculations
- 📱 **Multi-Format** - Supports JPG, PNG, and PDF receipts
- 🔍 **Smart OCR** - Fuzzy matching, rotation fallback, confidence scoring

---

## 💻 Requirements

### Minimum System Requirements
- **Windows:** Windows 10 (64-bit) or later
- **macOS:** macOS 10.15 (Catalina) or later
- **RAM:** 2 GB minimum, 4 GB recommended
- **Disk Space:** 500 MB for application + space for receipts

### Software Requirements
- **Python:** 3.10 or higher (for development)
- **Tesseract OCR:** Required for receipt processing

---

## 📦 Installation

### End Users (Windows)

**Option 1: Installer (Recommended)**

1. Download `PayPT-Setup.exe` from the releases page
2. Run the installer and follow the prompts
3. Choose installation directory (default: `C:\Program Files\PayPT`)
4. Select directories for data and receipts during setup
5. Launch PayPT from Start Menu

**Option 2: Portable Version**

1. Download `PayPT-Portable.zip`
2. Extract to desired location (e.g., `C:\PayPT`)
3. Double-click `PayPT.exe` to run

**First-Time Setup:**

The application will prompt you to configure:
- **Data Directory** - Where JSON expense files are stored (e.g., `C:\Users\YourName\Dropbox\PayPT\data`)
- **Receipts Directory** - Where receipt images are stored (e.g., `C:\Users\YourName\Dropbox\PayPT\receipts`)

💡 **Tip:** Point both directories to Dropbox-synced folders to share expenses with your team.

---

### End Users (macOS)

**Option 1: DMG Installer (Recommended)**

1. Download `PayPT.dmg` from the releases page
2. Open the DMG file
3. Drag `PayPT.app` to Applications folder
4. Launch PayPT from Applications

**Option 2: Homebrew**

```bash
brew tap yourorg/paypt
brew install paypt
```

**First-Time Setup:**

On first launch, configure directories when prompted:
- **Data Directory** - `~/Dropbox/PayPT/data`
- **Receipts Directory** - `~/Dropbox/PayPT/receipts`

---

### Developers

**1. Install Prerequisites**

**Windows:**
```powershell
# Install Python 3.10+ from python.org
# Install Tesseract OCR
choco install tesseract
# Or download from: https://github.com/UB-Mannheim/tesseract/wiki
```

**macOS:**
```bash
# Install Python 3.10+
brew install python@3.10

# Install Tesseract OCR
brew install tesseract
```

**Linux:**
```bash
# Install Python 3.10+
sudo apt-get install python3.10

# Install Tesseract OCR
sudo apt-get install tesseract-ocr
```

**2. Clone Repository**

```bash
git clone https://github.com/yourorg/paypt.git
cd paypt
```

**3. Create Virtual Environment**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

**4. Install Dependencies**

```bash
pip install -r paypt_requirements.txt
```

**5. Configure Application**

Create `config.json` in the project root:

```json
{
  "data_directory": "./data",
  "receipts_directory": "./receipts"
}
```

**6. Run Application**

```bash
python main.py
```

---

## 📖 Usage

### Adding a New Expense

**Method 1: Drag & Drop (Recommended)**

1. Drag a receipt file (PDF, JPG, or PNG) onto the upload area
2. Wait for OCR processing (~2-5 seconds)
3. Review and correct extracted data:
   - Date
   - Amount
   - Currency
   - Vendor
4. Fill in required fields:
   - **Payer Name** (your name)
   - **Description** (max 50 characters)
   - **Payment Method** (Company Credit Card, Bank Account, or Personal Card)
5. Click **Submit**

**Method 2: File Browser**

1. Click **Browse...** button
2. Select receipt file
3. Follow steps 2-5 above

### Editing an Expense

1. Double-click any expense in the History table
2. The expense details will load into the form
3. Make your changes
4. Click **Update** (the Submit button changes to Update)

### Deleting an Expense

1. Double-click the expense to load it into the form
2. Click **Delete** button (visible only when editing)
3. Confirm deletion

### Viewing History

- The History table shows all expenses sorted by creation date (newest first)
- Columns: Date, Vendor, Amount, Currency, Payer, Description
- Click **Refresh** to reload the table

---

## ⚙️ Configuration

### Configuration File

The application stores settings in `config.json`:

```json
{
  "data_directory": "C:/Users/YourName/Dropbox/PayPT/data",
  "receipts_directory": "C:/Users/YourName/Dropbox/PayPT/receipts"
}
```

**Changing Directories:**

1. Close PayPT
2. Edit `config.json` with your text editor
3. Update directory paths
4. Restart PayPT

### File Structure

```
PayPT/
├── data/                          # Expense JSON files
│   ├── 20260305120000000_Starbucks_JohnDoe.json
│   ├── 20260305130000000_Amazon_JaneSmith.json
│   └── ...
├── receipts/                      # Receipt images
│   ├── 20260305_Starbucks_JohnDoe.pdf
│   ├── 20260305_Amazon_JaneSmith.jpg
│   └── ...
└── config.json                    # Application configuration
```

### Expense JSON Format

Each expense is stored as a separate JSON file:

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
  "receipt_path": "receipts/20260305_Starbucks_JohnDoe.pdf",
  "created_at": "2026-03-05T14:30:00"
}
```

---

## 🔧 Troubleshooting

### OCR Not Working

**Problem:** Receipt processing fails or doesn't extract data

**Solutions:**

1. **Verify Tesseract Installation**
   ```bash
   # Windows
   tesseract --version

   # macOS/Linux
   which tesseract
   ```

2. **Check Tesseract Path**
   - Windows: Should be in `C:\Program Files\Tesseract-OCR\tesseract.exe`
   - macOS: Should be in `/usr/local/bin/tesseract`

3. **Reinstall Tesseract**
   - Download from: https://github.com/UB-Mannheim/tesseract/wiki

4. **Check Receipt Quality**
   - Ensure receipt is clear and readable
   - Avoid blurry or low-resolution images
   - Try rotating the image if text is sideways

### Drag & Drop Not Working

**Problem:** Cannot drag files onto the application

**Solution:**

- Drag-and-drop requires `tkinterdnd2` package
- If not installed, use the **Browse...** button instead
- For developers: `pip install tkinterdnd2`

### Dropbox Sync Issues

**Problem:** Team members see conflicted copies

**Solution:**

- Each expense is a separate file (conflict-resistant design)
- Check for files with "(conflicted copy)" in the name
- Review and merge manually if conflicts occur
- Ensure all team members use the same directory structure

### Permission Errors

**Problem:** Cannot write to data or receipts directory

**Solution:**

1. Check directory permissions
2. Run application as administrator (Windows)
3. Move directories to a location with write access
4. Update `config.json` with new paths

### Application Won't Start

**Problem:** Double-clicking executable does nothing

**Solutions:**

1. **Check Python Installation** (for source installs)
   ```bash
   python --version  # Should be 3.10+
   ```

2. **Check Dependencies**
   ```bash
   pip install -r paypt_requirements.txt
   ```

3. **Check Logs**
   - Windows: `%APPDATA%\PayPT\logs\`
   - macOS: `~/Library/Logs/PayPT/`
   - Linux: `~/.local/share/PayPT/logs/`

4. **Run from Command Line** (to see errors)
   ```bash
   python main.py
   ```

---

## 👨‍💻 Development

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_storage.py

# Run with coverage
pytest --cov=src --cov-report=html

# View coverage report
open htmlcov/index.html  # macOS
start htmlcov/index.html # Windows
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

### Building Executable

**Windows (PyInstaller):**

```bash
pyinstaller --onefile --windowed --name PayPT main.py
```

**macOS (py2app):**

```bash
python setup.py py2app
```

### Project Structure

```
paypt/
├── src/
│   ├── config/          # Configuration management
│   ├── models/          # Data models
│   ├── storage/         # File-based persistence
│   ├── ocr/             # OCR processing
│   └── gui/             # GUI components
├── tests/               # Test suite (177 tests)
├── main.py              # Application entry point
├── config.json          # Configuration file
├── paypt_requirements.txt  # Python dependencies
└── README.md            # This file
```

### Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 🏗️ Architecture

### Design Principles

- **Local-First:** All processing happens on your machine
- **File-Per-Entry:** Each expense is a separate JSON file
- **Dropbox-Friendly:** Prevents sync conflicts via unique filenames
- **Thread-Safe:** Concurrent operations supported
- **Graceful Degradation:** Optional dependencies don't break core functionality

### Technology Stack

- **Language:** Python 3.10+
- **GUI:** tkinter (built-in)
- **OCR:** pytesseract + Tesseract
- **Drag & Drop:** tkinterdnd2
- **Image Processing:** Pillow (PIL)
- **PDF Support:** pdf2image, pypdfium2

### Key Features

**OCR Pipeline:**
1. Receipt Upload (PDF/JPG/PNG)
2. PDF → Image conversion (if needed)
3. Image preprocessing (grayscale, thresholding)
4. Tesseract OCR (PSM 6)
5. Rotation fallback (0°, 90°, 180°, 270°)
6. Regex field extraction
7. Fuzzy vendor matching
8. Confidence scoring

**Storage Architecture:**
- JSON filename: `{timestamp}_{vendor}_{payer}.json`
- Receipt filename: `YYYYMMDD_{vendor}_{payer}.ext`
- Atomic writes prevent corruption
- Rollback on failure
- Unicode normalization (NFKD)

For detailed architecture documentation, see [ARCHITECTURE.md](ARCHITECTURE.md).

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

- Built with [Claude Sonnet 4.5](https://www.anthropic.com/claude) using multi-agent development
- OCR powered by [Tesseract](https://github.com/tesseract-ocr/tesseract)
- GUI built with [tkinter](https://docs.python.org/3/library/tkinter.html)
- Drag & drop via [tkinterdnd2](https://github.com/pmgagne/tkinterdnd2)

---

## 📞 Support

- **Documentation:** See [CLAUDE.md](CLAUDE.md) for development guidelines
- **Issues:** Report bugs at [GitHub Issues](https://github.com/yourorg/paypt/issues)
- **Email:** support@yourcompany.com

---

**Made with ❤️ by the PayPT Team**

*Version 1.0.0 - Released March 2026*
