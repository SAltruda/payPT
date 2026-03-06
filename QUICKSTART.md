# PayPT Quick Start Guide

Get started with PayPT in 5 minutes!

---

## 🚀 For End Users

### Step 1: Install Tesseract OCR

**Windows:**
1. Download: https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer
3. Default path: `C:\Program Files\Tesseract-OCR`

**macOS:**
```bash
brew install tesseract
```

### Step 2: Run PayPT

**From Release (Recommended):**
1. Download `PayPT.exe` (Windows) or `PayPT.app` (macOS)
2. Double-click to run

**From Source:**
```bash
# 1. Install Python 3.10+ from python.org

# 2. Clone or download this folder
cd paypt

# 3. Install dependencies
pip install -r paypt_requirements.txt

# 4. Run
python main.py
```

### Step 3: Configure Directories

On first run, you'll be prompted to set:
- **Data Directory:** Where expense JSON files are saved
- **Receipts Directory:** Where receipt images are saved

💡 **Pro Tip:** Use Dropbox folders to share with your team!

Example:
```
Data: C:\Users\YourName\Dropbox\PayPT\data
Receipts: C:\Users\YourName\Dropbox\PayPT\receipts
```

### Step 4: Add Your First Expense

1. **Drag a receipt** (PDF, JPG, or PNG) onto the app
2. **Wait 2-5 seconds** for OCR to extract data
3. **Verify/correct** the extracted information
4. **Fill in:**
   - Your name (Payer Name)
   - Description (max 50 characters)
   - Payment Method
5. **Click Submit**

Done! ✅

---

## 👨‍💻 For Developers

### Minimal Setup

```bash
# 1. Prerequisites
# - Python 3.10+
# - Tesseract OCR

# 2. Clone
git clone https://github.com/yourorg/paypt.git
cd paypt

# 3. Virtual Environment
python -m venv venv
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows

# 4. Install
pip install -r paypt_requirements.txt

# 5. Run
python main.py

# 6. Test
pytest
```

### Quick Test

```bash
# Run all tests
pytest

# Run specific component
pytest tests/test_storage.py -v

# Check coverage
pytest --cov=src --cov-report=term-missing
```

---

## 📁 Folder Structure After Setup

```
PayPT/
├── data/                    # Your expense JSON files
│   └── (auto-created on first expense)
├── receipts/                # Your receipt images
│   └── (auto-created on first receipt)
├── config.json              # Configuration (auto-created)
├── src/                     # Source code
├── tests/                   # Test suite
└── main.py                  # Run this!
```

---

## ❓ Common Issues

**"Tesseract not found"**
- Windows: Add `C:\Program Files\Tesseract-OCR` to PATH
- macOS: `brew install tesseract`

**"Can't drag files"**
- Install: `pip install tkinterdnd2`
- Or use the Browse button instead

**"Permission denied"**
- Move data/receipts folders to your Documents folder
- Update paths in `config.json`

---

## 🎯 Daily Usage

### Adding Expenses
1. Drag receipt → Wait for OCR → Verify → Submit

### Editing Expenses
1. Double-click in History table → Edit → Update

### Deleting Expenses
1. Double-click in History table → Delete → Confirm

### Team Sharing
- Everyone points to same Dropbox folders
- Each expense is a separate file (no conflicts!)
- Hit Refresh to see teammates' expenses

---

## 📖 Need More Help?

- **Full Documentation:** See [README.md](README.md)
- **Architecture Details:** See [ARCHITECTURE.md](ARCHITECTURE.md)
- **Development Guide:** See [CLAUDE.md](CLAUDE.md)

---

**That's it! You're ready to track expenses! 🎉**
