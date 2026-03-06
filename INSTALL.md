# PayPT Installation Guide

Complete installation instructions for all platforms and use cases.

---

## 📋 Table of Contents

- [Prerequisites](#prerequisites)
- [Windows Installation](#windows-installation)
- [macOS Installation](#macos-installation)
- [Linux Installation](#linux-installation)
- [Development Setup](#development-setup)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

### System Requirements
- **OS:** Windows 10+, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **Python:** 3.10 or higher
- **RAM:** 2 GB minimum, 4 GB recommended
- **Disk:** 500 MB for application + space for receipts

### Required Software
- Python 3.10+ ([python.org](https://www.python.org/downloads/))
- Tesseract OCR ([installation instructions below](#installing-tesseract))

---

## Windows Installation

### Step 1: Install Python

1. Download Python 3.10+ from [python.org](https://www.python.org/downloads/)
2. Run installer
3. **Important:** Check "Add Python to PATH"
4. Click "Install Now"
5. Verify installation:
   ```powershell
   python --version
   ```

### Step 2: Install Tesseract OCR

**Option A: Using Chocolatey (Recommended)**
```powershell
choco install tesseract
```

**Option B: Manual Installation**
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer (tesseract-ocr-w64-setup-v5.x.x.exe)
3. Install to default location: `C:\Program Files\Tesseract-OCR`
4. Add to PATH:
   - Right-click "This PC" → Properties → Advanced System Settings
   - Environment Variables → System Variables → Path → Edit
   - Add: `C:\Program Files\Tesseract-OCR`
5. Verify:
   ```powershell
   tesseract --version
   ```

### Step 3: Install PayPT

```powershell
# Clone or download the repository
cd C:\path\to\paypt

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

---

## macOS Installation

### Step 1: Install Homebrew (if not already installed)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Step 2: Install Python

```bash
brew install python@3.10
```

Verify:
```bash
python3 --version
```

### Step 3: Install Tesseract OCR

```bash
brew install tesseract
```

Verify:
```bash
tesseract --version
```

### Step 4: Install PayPT

```bash
# Navigate to project directory
cd /path/to/paypt

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

---

## Linux Installation

### Step 1: Install Python 3.10+

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3.10 python3.10-venv python3-pip
```

**Fedora/RHEL:**
```bash
sudo dnf install python3.10 python3-pip
```

**Arch:**
```bash
sudo pacman -S python python-pip
```

### Step 2: Install Tesseract OCR

**Ubuntu/Debian:**
```bash
sudo apt install tesseract-ocr
```

**Fedora/RHEL:**
```bash
sudo dnf install tesseract
```

**Arch:**
```bash
sudo pacman -S tesseract
```

Verify:
```bash
tesseract --version
```

### Step 3: Install System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt install python3-tk python3-dev
```

### Step 4: Install PayPT

```bash
# Navigate to project directory
cd /path/to/paypt

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

---

## Development Setup

For developers who want to contribute or modify the code:

### 1. Install Development Dependencies

```bash
# After activating virtual environment
pip install -r requirements-dev.txt
```

This installs additional tools:
- **pytest** - Testing framework
- **black** - Code formatter
- **flake8** - Linter
- **mypy** - Type checker
- **pyinstaller** - Build executables

### 2. Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# View coverage report
open htmlcov/index.html  # macOS
start htmlcov/index.html # Windows
xdg-open htmlcov/index.html # Linux
```

### 3. Code Quality Checks

```bash
# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type check
mypy src/
```

### 4. Build Executable

**Windows:**
```bash
pyinstaller --onefile --windowed --name PayPT main.py
```

**macOS:**
```bash
pyinstaller --onefile --windowed --name PayPT main.py
```

Executable will be in `dist/` directory.

---

## Verification

After installation, verify everything works:

### 1. Check Python

```bash
python --version  # Should be 3.10+
```

### 2. Check Tesseract

```bash
tesseract --version  # Should be 4.x or 5.x
```

### 3. Check Installed Packages

```bash
pip list | grep pytesseract  # Should show installed
pip list | grep Pillow       # Should show installed
```

### 4. Run Application

```bash
python main.py
```

Should open the GUI window without errors.

### 5. Run Tests (Developers)

```bash
pytest -v
```

Should show 177/183 tests passing (96.7%).

---

## Configuration

On first run, PayPT will create `config.json`:

```json
{
  "data_directory": "./data",
  "receipts_directory": "./receipts"
}
```

### For Team Sharing (Dropbox)

Edit `config.json` to point to Dropbox:

**Windows:**
```json
{
  "data_directory": "C:/Users/YourName/Dropbox/PayPT/data",
  "receipts_directory": "C:/Users/YourName/Dropbox/PayPT/receipts"
}
```

**macOS/Linux:**
```json
{
  "data_directory": "/Users/YourName/Dropbox/PayPT/data",
  "receipts_directory": "/Users/YourName/Dropbox/PayPT/receipts"
}
```

---

## Troubleshooting

### Common Issues

#### "Python not found"

**Windows:**
- Reinstall Python with "Add to PATH" checked
- Or manually add to PATH: `C:\Users\YourName\AppData\Local\Programs\Python\Python310`

**macOS/Linux:**
- Install via package manager
- Check with: `which python3`

#### "Tesseract not found"

**Windows:**
- Add to PATH: `C:\Program Files\Tesseract-OCR`
- Restart terminal after adding to PATH

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt install tesseract-ocr  # Ubuntu/Debian
```

#### "No module named 'tkinter'"

**Linux:**
```bash
sudo apt install python3-tk  # Ubuntu/Debian
sudo dnf install python3-tkinter  # Fedora
```

**Windows/macOS:**
- tkinter comes with Python, reinstall Python if missing

#### "Permission denied" when running

**Linux/macOS:**
```bash
chmod +x main.py
python main.py
```

#### Virtual environment activation not working

**Windows PowerShell (if restricted):**
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

#### "Can't write to directory"

- Choose directories where you have write permissions
- Avoid `C:\Program Files` on Windows
- Use your Documents or home directory instead

---

## Platform-Specific Notes

### Windows
- Use PowerShell or Command Prompt
- Path separator: `\` or `/` (both work)
- Default Python command: `python`

### macOS
- Use Terminal
- Path separator: `/`
- Default Python command: `python3`
- May need Xcode Command Line Tools: `xcode-select --install`

### Linux
- Use Terminal
- Path separator: `/`
- Default Python command: `python3`
- May need additional system packages (python3-dev, python3-tk)

---

## Next Steps

After successful installation:

1. **Quick Start:** Read [QUICKSTART.md](QUICKSTART.md) for basic usage
2. **Full Documentation:** Read [README.md](README.md) for comprehensive guide
3. **Development:** Read [CLAUDE.md](CLAUDE.md) for development guidelines

---

## Getting Help

- **Documentation:** See [README.md](README.md)
- **Issues:** Report at GitHub Issues
- **Email:** support@yourcompany.com

---

**Installation complete! Run `python main.py` to start PayPT! 🚀**
