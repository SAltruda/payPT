# PyGen Implementation Plan for PayPT

## What is PyGen?

**PyGen** is a desktop application by Proxlight that automatically converts Figma designs into Python Tkinter GUI code.

**How it works:**
1. Input your Figma file URL
2. Provide your Figma API token
3. Click Generate
4. PyGen creates complete Tkinter Python code matching your Figma design

**Official Links:**
- GitHub: https://github.com/Proxlight/Pygen
- Download (macOS): https://proxlightapps.gumroad.com/l/Pygenmaac
- Download (Windows): Available on Gumroad

---

## Implementation Strategy for PayPT

### Phase 1: Prepare Figma Design (30 minutes)

**1.1 Get Figma File URL**

Your Figma design is in `gui/` folder (React-based). You need:
- The original Figma file URL (from your Figma project)
- Example format: `https://www.figma.com/file/FILEID/YourFileName`

**1.2 Get Figma API Token**

1. Go to https://www.figma.com/settings
2. Scroll to "Personal access tokens"
3. Click "Create new token"
4. Name it: "PayPT-PyGen"
5. Copy the token (save it securely!)

**1.3 Organize Figma Design**

Ensure your Figma design uses standard components that PyGen can convert:
- ✅ Buttons
- ✅ Labels/Text
- ✅ Frames (containers)
- ✅ Text inputs
- ✅ Images
- ⚠️ Complex components may need manual adjustment

---

### Phase 2: Generate Tkinter Code with PyGen (1 hour)

**2.1 Download and Install PyGen**

For Windows:
```
1. Go to https://proxlightapps.gumroad.com/
2. Download PyGen for Windows
3. Extract the ZIP file
4. Run PyGen.exe
```

For macOS:
```
1. Download from https://proxlightapps.gumroad.com/l/Pygenmaac
2. Extract and run the app
3. Allow in System Preferences if needed
```

**2.2 Use PyGen to Generate Code**

1. Open PyGen application
2. Enter your Figma file URL
3. Paste your Figma API token
4. Choose output folder: `C:\SPB_Data\git\aesybite-paypt\pygen_output\`
5. Click "Generate"
6. Wait for code generation to complete

**2.3 What You'll Get**

PyGen will create:
```
pygen_output/
├── main.py              # Main GUI code
├── assets/              # Images and icons
│   └── *.png
└── components/          # Individual widget files (possibly)
```

---

### Phase 3: Integrate with PayPT Backend (2-3 hours)

**3.1 Review Generated Code**

Examine `pygen_output/main.py`:
```python
import tkinter as tk
from tkinter import ttk

# PyGen generates code like:
window = tk.Tk()
window.title("PayPT")
window.geometry("1200x800")

# UI elements created from Figma
button_upload = tk.Button(window, text="Upload Receipt", ...)
label_title = tk.Label(window, text="Upload Receipt", ...)
# ... etc
```

**3.2 Create Bridge Module**

Create `src/gui/pygen_bridge.py`:
```python
"""
Bridge between PyGen-generated GUI and PayPT backend.
"""
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
from pathlib import Path

from src.config.config_manager import ConfigManager
from src.storage.storage_manager import StorageManager
from src.ocr.receipt_processor import ReceiptProcessor
from src.models.expense import Expense

class PayPTGUI:
    def __init__(self):
        # Initialize backend
        self.config = ConfigManager()
        self.storage = StorageManager(
            self.config.get_data_dir(),
            self.config.get_receipts_dir()
        )
        self.ocr = ReceiptProcessor()

        # Will be set by PyGen-generated GUI
        self.window = None
        self.current_file = None

    def setup_callbacks(self, gui_elements):
        """
        Connect PyGen GUI elements to backend functions.

        Args:
            gui_elements: Dictionary of widget references from PyGen
        """
        # Upload button
        gui_elements['upload_button'].configure(command=self.on_file_select)

        # Submit button
        gui_elements['submit_button'].configure(command=self.on_submit)

        # Clear button
        gui_elements['clear_button'].configure(command=self.on_clear)

        # Delete button
        gui_elements['delete_button'].configure(command=self.on_delete)

        # History table
        gui_elements['history_table'].bind('<Double-1>', self.on_history_click)

        # Store references
        self.gui = gui_elements

    def on_file_select(self):
        """Handle file selection."""
        file_types = (
            ('PDF files', '*.pdf'),
            ('Image files', '*.png *.jpg *.jpeg'),
            ('All files', '*.*')
        )

        filename = filedialog.askopenfilename(
            title='Select Receipt',
            filetypes=file_types
        )

        if filename:
            self.current_file = filename
            self.process_ocr(filename)

    def process_ocr(self, file_path):
        """Process receipt with OCR in background thread."""
        # Show progress indicator
        self.gui['progress_label'].configure(text="Processing OCR...")
        self.gui['progress_bar'].start()

        # Run OCR in background
        thread = threading.Thread(target=self._ocr_worker, args=(file_path,))
        thread.daemon = True
        thread.start()

    def _ocr_worker(self, file_path):
        """OCR processing in background thread."""
        try:
            result = self.ocr.process_receipt(file_path)

            # Update GUI on main thread
            self.window.after(0, self._ocr_complete, result)
        except Exception as e:
            self.window.after(0, self._ocr_error, str(e))

    def _ocr_complete(self, result):
        """Handle OCR completion."""
        # Hide progress
        self.gui['progress_bar'].stop()
        self.gui['progress_label'].configure(text="")

        # Pre-fill form fields
        if result.vendor:
            self.gui['vendor_entry'].delete(0, tk.END)
            self.gui['vendor_entry'].insert(0, result.vendor)

        if result.date:
            self.gui['date_entry'].delete(0, tk.END)
            self.gui['date_entry'].insert(0, result.date)

        if result.amount:
            self.gui['amount_entry'].delete(0, tk.END)
            self.gui['amount_entry'].insert(0, str(result.amount))

        if result.currency:
            self.gui['currency_entry'].delete(0, tk.END)
            self.gui['currency_entry'].insert(0, result.currency)

        messagebox.showinfo("Success", "OCR processing complete!")

    def _ocr_error(self, error_msg):
        """Handle OCR error."""
        self.gui['progress_bar'].stop()
        self.gui['progress_label'].configure(text="")
        messagebox.showerror("OCR Error", f"Failed to process receipt: {error_msg}")

    def on_submit(self):
        """Handle form submission."""
        # Validate inputs
        if not self.current_file:
            messagebox.showerror("Error", "Please upload a receipt")
            return

        # Get form data
        payer = self.gui['payer_entry'].get()
        date_str = self.gui['date_entry'].get()
        amount_str = self.gui['amount_entry'].get()
        currency = self.gui['currency_entry'].get()
        vendor = self.gui['vendor_entry'].get()
        description = self.gui['description_entry'].get()
        payment_method = self.gui['payment_combo'].get()

        # Validate
        if not all([payer, date_str, amount_str, currency, vendor, payment_method]):
            messagebox.showerror("Error", "Please fill all required fields")
            return

        if len(description) > 50:
            messagebox.showerror("Error", "Description must be ≤50 characters")
            return

        # Create expense object
        expense = Expense(
            payer_name=payer,
            transaction_date=date_str,
            amount=Decimal(amount_str),
            currency=currency,
            vendor=vendor,
            description=description,
            payment_method=payment_method
        )

        # Save
        success = self.storage.save_expense(expense, self.current_file)

        if success:
            messagebox.showinfo("Success", "Expense saved successfully!")
            self.on_clear()
            self.load_history()
        else:
            messagebox.showerror("Error", "Failed to save expense")

    def on_clear(self):
        """Clear form fields."""
        self.current_file = None

        for entry in ['payer_entry', 'date_entry', 'amount_entry',
                      'currency_entry', 'vendor_entry', 'description_entry']:
            self.gui[entry].delete(0, tk.END)

        self.gui['payment_combo'].set('')

    def on_delete(self):
        """Handle expense deletion."""
        # Implementation similar to current main_window.py
        pass

    def on_history_click(self, event):
        """Handle history table double-click."""
        # Implementation similar to current main_window.py
        pass

    def load_history(self):
        """Load expenses into history table."""
        expenses = self.storage.load_all_expenses()

        # Clear table
        for item in self.gui['history_table'].get_children():
            self.gui['history_table'].delete(item)

        # Populate table
        for expense in expenses:
            self.gui['history_table'].insert('', 'end', values=(
                expense.transaction_date,
                expense.payer_name,
                expense.vendor,
                expense.amount,
                expense.currency,
                expense.payment_method,
                expense.description
            ))
```

**3.3 Modify PyGen-Generated main.py**

At the end of the PyGen-generated `main.py`, add:
```python
# ... PyGen-generated GUI code above ...

# Import PayPT backend
from src.gui.pygen_bridge import PayPTGUI

# Initialize backend
app = PayPTGUI()
app.window = window  # Pass the window reference

# Collect all GUI element references
gui_elements = {
    'upload_button': button_upload,
    'submit_button': button_submit,
    'clear_button': button_clear,
    'delete_button': button_delete,
    'payer_entry': entry_payer,
    'date_entry': entry_date,
    'amount_entry': entry_amount,
    'currency_entry': entry_currency,
    'vendor_entry': entry_vendor,
    'description_entry': entry_description,
    'payment_combo': combo_payment,
    'history_table': treeview_history,
    'progress_bar': progressbar_ocr,
    'progress_label': label_progress,
}

# Connect backend to GUI
app.setup_callbacks(gui_elements)

# Load initial data
app.load_history()

# Start GUI
window.mainloop()
```

---

### Phase 4: Refinement (1-2 hours)

**4.1 Manual Adjustments**

PyGen generates clean code, but you may need to adjust:

1. **Widget names**: Match PyGen names to expected names in bridge
2. **Layouts**: Fine-tune positioning if needed
3. **Colors**: Ensure they match Figma design
4. **Fonts**: Verify font rendering

**4.2 Add Features PyGen May Miss**

- Drag-drop for file upload (using tkinterdnd2)
- Character counter for description field
- Image preview for receipts
- Search functionality in history table

**4.3 Test Integration**

Test all workflows:
- [ ] Upload receipt (file dialog)
- [ ] OCR processing (with progress bar)
- [ ] Form validation
- [ ] Save expense
- [ ] Load history
- [ ] Edit expense
- [ ] Delete expense
- [ ] Search in history

---

### Phase 5: Polish & Package (1 hour)

**5.1 Move to src/gui/**

Organize files:
```
src/
└── gui/
    ├── __init__.py
    ├── pygen_main_window.py   # Renamed from PyGen's main.py
    ├── pygen_bridge.py         # Backend integration
    └── assets/                 # PyGen-generated assets
        └── *.png
```

**5.2 Update main.py**

Update root `main.py` to use PyGen GUI:
```python
import sys
from src.gui.pygen_main_window import main as gui_main

if __name__ == '__main__':
    gui_main()
```

**5.3 Package with PyInstaller**

Update `build.spec` to include PyGen assets:
```python
datas=[
    ('src/gui/assets', 'assets'),
    ('tesseract', 'tesseract'),
],
```

Build:
```bash
pyinstaller build.spec
```

---

## Advantages of Using PyGen

1. ✅ **Exact Figma Design** - Pixel-perfect conversion
2. ✅ **Tkinter Native** - No web dependencies
3. ✅ **Fast Implementation** - Automated code generation
4. ✅ **Maintainable** - Clean Python code
5. ✅ **Keep Backend** - Integrate with existing PayPT code
6. ✅ **Lightweight** - No Electron/web overhead

---

## Comparison with Other Approaches

| Approach | Time | Figma Fidelity | Bundle Size | Complexity |
|----------|------|----------------|-------------|------------|
| **PyGen** | 4-6 hours | 95% | ~60MB | Low |
| PyWebView | 2-3 days | 100% | ~100MB | Medium |
| Flet | 5-7 days | 85% | ~120MB | Medium |
| PyQt6 | 6-8 days | 90% | ~80MB | High |

---

## Next Steps

1. **Get Figma Access**
   - Find your original Figma file URL
   - Create Figma API token

2. **Download PyGen**
   - For Windows: https://proxlightapps.gumroad.com/
   - For macOS: https://proxlightapps.gumroad.com/l/Pygenmaac

3. **Generate Code**
   - Run PyGen with your Figma URL and API token
   - Output to `pygen_output/` folder

4. **Integrate**
   - Create `pygen_bridge.py`
   - Connect PyGen GUI to PayPT backend
   - Test all features

5. **Deploy**
   - Package with PyInstaller
   - Test standalone executable

---

## Estimated Timeline

- **Phase 1:** 30 minutes - Get Figma URL and API token
- **Phase 2:** 1 hour - Generate code with PyGen
- **Phase 3:** 2-3 hours - Integrate with backend
- **Phase 4:** 1-2 hours - Refinement and testing
- **Phase 5:** 1 hour - Polish and package

**Total: 5-7 hours** (same-day implementation possible!)

---

## Troubleshooting

**PyGen Issues:**
- If generation fails: Check Figma file permissions
- If widgets missing: Ensure using supported Figma components
- If layout incorrect: Adjust in Figma and regenerate

**Integration Issues:**
- Widget names: Check PyGen output for actual variable names
- Callbacks: Use `print()` to debug widget references
- Threading: Ensure GUI updates on main thread with `window.after()`

---

## Resources

- PyGen GitHub: https://github.com/Proxlight/Pygen
- Figma API Docs: https://www.figma.com/developers/api
- Tkinter Docs: https://docs.python.org/3/library/tkinter.html
- PayPT Architecture: `ARCHITECTURE.md`

Ready to start? Let's get your Figma file URL and API token!
