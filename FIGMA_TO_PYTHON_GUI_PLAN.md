# Figma GUI Design to Python Implementation Plan

## Goal
Convert the professional Figma-designed React GUI (in `gui/` folder) to a Python-based GUI implementation for PayPT while maintaining the modern look and feel.

## Current Situation

**What We Have:**
- Figma-designed React GUI with modern UI (Tailwind CSS, Radix UI)
- Working Python backend (StorageManager, ReceiptProcessor, ConfigManager)
- Functional tkinter GUI (basic styling, all features working)

**Challenge:** Bridge the gap between the modern Figma design and Python GUI capabilities.

---

## Option Analysis

### Option 1: PyWebView + React GUI ⭐ **RECOMMENDED**

**Description:** Embed the existing React GUI inside a native Python window using PyWebView.

**Architecture:**
```
┌─────────────────────────────────────────┐
│  Python Native Window (pywebview)      │
│  ┌───────────────────────────────────┐ │
│  │ React GUI (gui/ folder)           │ │
│  │ - Vite build output               │ │
│  │ - Runs in embedded browser        │ │
│  └───────────────────────────────────┘ │
│           ↕ JavaScript API              │
│  ┌───────────────────────────────────┐ │
│  │ Python Backend                    │ │
│  │ - StorageManager                  │ │
│  │ - ReceiptProcessor (Tesseract)    │ │
│  │ - ConfigManager                   │ │
│  └───────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

**How It Works:**
1. Build React app: `npm run build` creates `gui/dist/`
2. Python creates native window with PyWebView
3. Load React build into the webview
4. Expose Python functions to JavaScript via `window.pywebview.api`
5. React GUI calls Python functions for OCR, storage, etc.

**Pros:**
- ✅ **100% Figma design preserved** - Use React GUI as-is
- ✅ **Native window** - Looks like desktop app, not browser
- ✅ **Small effort** - Mostly integration, no GUI rewrite
- ✅ **Real OCR** - Keep existing Tesseract integration
- ✅ **File-based storage** - Keep existing StorageManager
- ✅ **Cross-platform** - Windows, macOS, Linux support

**Cons:**
- ⚠️ Adds ~50MB for embedded Chromium (acceptable for modern apps)
- ⚠️ Requires building React app before distribution
- ⚠️ Need to learn PyWebView API bridge

**Implementation Time:** 2-3 days

**Bundle Size:** ~80-100MB (Python + React + PyWebView)

---

### Option 2: Flet (Flutter for Python)

**Description:** Rewrite GUI using Flet, a modern Python framework based on Flutter.

**Architecture:**
```
┌─────────────────────────────────────────┐
│  Flet App (Native or Web)               │
│  ┌───────────────────────────────────┐ │
│  │ Python Flet UI Code               │ │
│  │ - Material Design components      │ │
│  │ - Similar to Figma design         │ │
│  │ - ft.Card, ft.TextField, etc.     │ │
│  └───────────────────────────────────┘ │
│           ↕ Direct Python calls         │
│  ┌───────────────────────────────────┐ │
│  │ Python Backend (existing)         │ │
│  └───────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

**How It Works:**
1. Rewrite GUI using Flet components (similar to Flutter/React)
2. Style to match Figma design (colors, spacing, fonts)
3. Direct Python integration (no API bridge needed)

**Pros:**
- ✅ Modern UI capabilities (shadows, rounded corners, animations)
- ✅ Python-native (no JavaScript)
- ✅ Hot reload for development
- ✅ Can export to web, desktop, or mobile

**Cons:**
- ❌ **Full GUI rewrite** - ~5-7 days of work
- ❌ Learning curve for Flet framework
- ❌ Can't reuse existing React GUI
- ⚠️ Larger bundle size (~120MB with Flutter engine)

**Implementation Time:** 5-7 days

---

### Option 3: PyQt6/PySide6 + QSS Styling

**Description:** Rewrite GUI using Qt framework with custom stylesheets to match Figma.

**Pros:**
- ✅ Professional, mature framework
- ✅ Excellent styling with QSS (CSS-like)
- ✅ Native look and feel
- ✅ Rich widget library

**Cons:**
- ❌ **Full GUI rewrite** - ~6-8 days
- ❌ Complex licensing (PyQt6 is GPL, PySide6 is LGPL)
- ❌ Can't reuse React GUI
- ❌ Steep learning curve

**Implementation Time:** 6-8 days

---

### Option 4: CustomTkinter

**Description:** Use CustomTkinter library (modern tkinter wrapper) to improve current GUI.

**Pros:**
- ✅ Builds on existing tkinter code
- ✅ Modern rounded buttons, dark mode support
- ✅ Small learning curve

**Cons:**
- ❌ Still can't achieve full Figma design fidelity
- ❌ Limited compared to web-based UIs
- ❌ Can't reuse React GUI
- ⚠️ We already attempted this (with ttkbootstrap)

**Implementation Time:** 3-4 days

---

## Recommended Approach: PyWebView + React GUI

### Why PyWebView?

1. **Preserves your investment** - Uses the Figma React GUI you already have
2. **Best of both worlds** - Modern web UI + Python backend
3. **Minimal rewrite** - Mostly integration work, not rebuilding
4. **Professional result** - Looks exactly like the Figma design
5. **Maintainable** - Clear separation between UI and backend

---

## Detailed Implementation Plan: PyWebView Approach

### Phase 1: Setup PyWebView (Day 1 - Morning)

**1.1 Install PyWebView**
```bash
pip install pywebview
```

**1.2 Create Bridge Module**
Create `src/api/webview_bridge.py`:
```python
"""Bridge between React GUI and Python backend."""
import pywebview
from src.storage.storage_manager import StorageManager
from src.ocr.receipt_processor import ReceiptProcessor
from src.config.config_manager import ConfigManager

class PayPTAPI:
    def __init__(self, config, storage, ocr):
        self.config = config
        self.storage = storage
        self.ocr = ocr

    def process_ocr(self, file_path):
        """Process receipt with OCR."""
        result = self.ocr.process_receipt(file_path)
        return {
            'date': result.date,
            'amount': str(result.amount),  # Convert Decimal to string
            'currency': result.currency,
            'vendor': result.vendor,
            'confidence': result.confidence
        }

    def save_expense(self, expense_data, receipt_path):
        """Save expense to storage."""
        expense = Expense.from_json(expense_data)
        success = self.storage.save_expense(expense, receipt_path)
        return {'success': success}

    def load_expenses(self):
        """Load all expenses."""
        expenses = self.storage.load_all_expenses()
        return [exp.to_json() for exp in expenses]

    def update_expense(self, expense_id, expense_data, new_receipt_path=None):
        """Update existing expense."""
        expense = Expense.from_json(expense_data)
        success = self.storage.update_expense(expense, new_receipt_path)
        return {'success': success}

    def delete_expense(self, expense_id):
        """Delete expense."""
        success = self.storage.delete_expense(expense_id)
        return {'success': success}

    def select_file(self):
        """Open file picker dialog."""
        file_types = ('PDF Files (*.pdf)', 'Image Files (*.png;*.jpg;*.jpeg)')
        result = pywebview.api.window.create_file_dialog(
            pywebview.OPEN_DIALOG,
            allow_multiple=False,
            file_types=file_types
        )
        return result[0] if result else None
```

**1.3 Update main.py**
```python
import pywebview
from pathlib import Path
from src.api.webview_bridge import PayPTAPI
from src.config.config_manager import ConfigManager
from src.storage.storage_manager import StorageManager
from src.ocr.receipt_processor import ReceiptProcessor

def main():
    # Initialize backend
    config = ConfigManager()
    storage = StorageManager(config.get_data_dir(), config.get_receipts_dir())
    ocr = ReceiptProcessor()

    # Create API bridge
    api = PayPTAPI(config, storage, ocr)

    # Build path to React app
    gui_path = Path(__file__).parent / 'gui' / 'dist' / 'index.html'

    # Create native window
    window = pywebview.create_window(
        title='PayPT - Expense Tracker',
        url=str(gui_path),
        width=1200,
        height=800,
        resizable=True,
        js_api=api  # Expose Python API to JavaScript
    )

    pywebview.start(debug=True)  # Set debug=False for production

if __name__ == '__main__':
    main()
```

---

### Phase 2: Modify React GUI (Day 1 - Afternoon)

**2.1 Update `gui/src/app/store.ts`**

Replace browser localStorage with Python API calls:

```typescript
import { create } from 'zustand';

export type PaymentMethod = 'Company Credit Card' | 'Bank Account' | 'Personal Card';

export interface ExpenseRecord {
  id: string;
  payerName: string;
  transactionDate: string;
  amount: number;
  currency: string;
  vendor: string;
  description: string;
  paymentMethod: PaymentMethod;
  receiptImage: string;
  fileName: string;
}

interface ExpenseStore {
  expenses: ExpenseRecord[];
  loadExpenses: () => Promise<void>;
  addExpense: (expense: ExpenseRecord) => Promise<void>;
  updateExpense: (id: string, updated: Partial<ExpenseRecord>) => Promise<void>;
  deleteExpense: (id: string) => Promise<void>;
}

// Access Python API
const api = (window as any).pywebview?.api;

export const useExpenseStore = create<ExpenseStore>((set, get) => ({
  expenses: [],

  loadExpenses: async () => {
    if (!api) return;
    const expenses = await api.load_expenses();
    set({ expenses });
  },

  addExpense: async (expense) => {
    if (!api) return;
    const result = await api.save_expense(expense, expense.receiptImage);
    if (result.success) {
      await get().loadExpenses();
    }
  },

  updateExpense: async (id, updated) => {
    if (!api) return;
    const expense = get().expenses.find(e => e.id === id);
    if (!expense) return;

    const updatedExpense = { ...expense, ...updated };
    const result = await api.update_expense(id, updatedExpense);
    if (result.success) {
      await get().loadExpenses();
    }
  },

  deleteExpense: async (id) => {
    if (!api) return;
    const result = await api.delete_expense(id);
    if (result.success) {
      await get().loadExpenses();
    }
  },
}));
```

**2.2 Update `gui/src/app/pages/Dashboard.tsx`**

Replace mock OCR with real Python OCR:

```typescript
// Find the processFile function and replace:
const processFile = async (file: File) => {
  setFile(file);
  const objectUrl = URL.createObjectURL(file);
  setPreviewUrl(objectUrl);

  // Real OCR processing
  setIsOcrLoading(true);
  try {
    const api = (window as any).pywebview?.api;
    if (api) {
      const result = await api.process_ocr(file.path || objectUrl);
      setTransactionDate(result.date || '');
      setAmount(result.amount || '');
      setCurrency(result.currency || 'USD');
      setVendor(result.vendor || '');
      toast.success("Local OCR complete");
    }
  } catch (error) {
    toast.error("OCR processing failed");
  } finally {
    setIsOcrLoading(false);
  }
};
```

**2.3 Add File Picker Integration**

Replace file input with native file dialog:

```typescript
const handleSelectFile = async () => {
  const api = (window as any).pywebview?.api;
  if (!api) return;

  const filePath = await api.select_file();
  if (filePath) {
    // Process the selected file
    processFile({ path: filePath, name: filePath.split(/[\\/]/).pop() });
  }
};
```

---

### Phase 3: Build React App (Day 2 - Morning)

**3.1 Update `gui/package.json`**

Add build script if not present:
```json
{
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  }
}
```

**3.2 Build for Production**
```bash
cd gui
npm install
npm run build
```

This creates `gui/dist/` with optimized production files.

**3.3 Test the Build**
```bash
cd ..
python main.py
```

---

### Phase 4: Testing & Refinement (Day 2 - Afternoon)

**4.1 Test All Features**
- [ ] File upload (drag-drop and file picker)
- [ ] OCR processing with real receipts
- [ ] Form submission and validation
- [ ] Expense list loading
- [ ] Edit existing expense
- [ ] Delete expense with confirmation
- [ ] Search functionality
- [ ] Receipt file storage

**4.2 Handle Edge Cases**
- File path handling (Windows vs macOS)
- Large image files
- PDF processing
- Error messages and toasts
- Loading states

**4.3 Polish**
- Window icon
- Splash screen (optional)
- Error dialogs
- File size validation

---

### Phase 5: Packaging (Day 3)

**5.1 Update requirements.txt**
```
# Add to existing requirements
pywebview==4.4.1
```

**5.2 Create PyInstaller Spec**

`build_webview.spec`:
```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('gui/dist', 'gui/dist'),  # Include React build
        ('tesseract', 'tesseract'),  # Tesseract binaries
    ],
    hiddenimports=['pywebview'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyt = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyt,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='PayPT',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico'  # Add your icon
)
```

**5.3 Build Executable**
```bash
pyinstaller build_webview.spec
```

**5.4 Test the .exe**
```bash
dist/PayPT.exe
```

---

## File Structure After Implementation

```
aesybite-paypt/
├── main.py                    # PyWebView launcher
├── src/
│   ├── api/
│   │   └── webview_bridge.py  # Python ↔ JavaScript bridge
│   ├── config/
│   ├── models/
│   ├── ocr/
│   └── storage/
├── gui/
│   ├── src/                   # React source
│   ├── dist/                  # Built React app (for PyWebView)
│   └── package.json
├── requirements.txt           # Add pywebview
└── build_webview.spec         # PyInstaller config
```

---

## Development Workflow

### During Development
```bash
# Terminal 1: Run React dev server
cd gui
npm run dev

# Terminal 2: Run Python with dev mode
python main.py  # Point to localhost:5173 in dev mode
```

### For Production Build
```bash
# Build React app
cd gui
npm run build

# Run with production build
cd ..
python main.py

# Package as executable
pyinstaller build_webview.spec
```

---

## Advantages of This Approach

1. **Reuses existing Figma React GUI** - Zero design rewrite
2. **Professional UI** - Exact Figma design preserved
3. **Real Python backend** - Keep all existing code
4. **Native feel** - Window looks like desktop app
5. **Cross-platform** - Works on Windows, macOS, Linux
6. **Maintainable** - Clear frontend/backend separation
7. **Testable** - Can test React and Python independently

---

## Alternative Quick Win: NiceGUI

If PyWebView seems complex, consider **NiceGUI** (Python web framework):

```python
from nicegui import ui
import asyncio

ui.label('Upload Receipt').classes('text-3xl font-bold')

with ui.card():
    upload = ui.upload(on_upload=lambda e: process_receipt(e.content))
    ui.label('Drag & drop receipt here')

ui.run(native=True, window_size=(1200, 800))
```

- Simpler than PyWebView
- Python-native (no React needed)
- Modern Tailwind CSS styling
- But: Would need to rewrite UI (can't reuse React GUI)

---

## Next Steps

1. **Decision:** Confirm PyWebView approach
2. **Install:** `pip install pywebview`
3. **Create:** `src/api/webview_bridge.py`
4. **Modify:** React GUI to call Python API
5. **Build:** `cd gui && npm run build`
6. **Test:** Run `python main.py`
7. **Package:** Create executable with PyInstaller

**Estimated Total Time:** 2-3 days for full implementation

Would you like me to start implementing Phase 1?
