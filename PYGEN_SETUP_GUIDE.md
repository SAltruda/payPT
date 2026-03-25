# PyGen Setup Guide for PayPT

## ✅ What's Ready

- **Figma API Token:** Saved in `.env.figma` (secured, not in git)
- **Figma File URL:** https://www.figma.com/make/TaRt77UkB2zS7kcqwiHlZK/Untitled
- **Integration Bridge:** `src/gui/pygen_bridge.py` created and ready
- **Backend:** All PayPT backend components ready (OCR, Storage, Config)

---

## 📋 Step-by-Step Instructions

### Step 1: Download PyGen (5 minutes)

**For Windows:**
1. Go to https://proxlightapps.gumroad.com/
2. Look for "PyGen" or "PyGen for Windows"
3. Download and extract the ZIP file
4. Run `PyGen.exe`

**For macOS:**
1. Go to https://proxlightapps.gumroad.com/l/Pygenmaac
2. Download PyGen for macOS
3. Extract and run the application
4. If blocked, go to System Preferences → Security & Privacy → Allow

---

### Step 2: Verify Your Figma File (2 minutes)

**Important:** Your URL is a "make" project. You may need to use the regular Figma file URL.

1. Open your Figma file in the browser
2. Look at the URL - it should be in this format:
   ```
   https://www.figma.com/file/FILE_ID/File-Name
   OR
   https://www.figma.com/design/FILE_ID/File-Name
   ```
3. If your URL is different, copy the correct one

**Your Current URL:**
```
https://www.figma.com/make/TaRt77UkB2zS7kcqwiHlZK/Untitled?t=AUNXoFWUhfgNInWJ-1
```

**Try this format if the above doesn't work:**
```
https://www.figma.com/file/TaRt77UkB2zS7kcqwiHlZK/Untitled
```

---

### Step 3: Generate Tkinter Code with PyGen (10 minutes)

1. **Open PyGen application**

2. **Enter your credentials:**
   - **Figma File URL:** Paste your Figma URL
   - **Figma API Token:** `figd_Y-COVxxXApDtWQ9GhrtpVTnWUkjqYlLHGRwNbVjI`

3. **Choose output folder:**
   ```
   C:\SPB_Data\git\aesybite-paypt\pygen_output
   ```

4. **Click "Generate"**

5. **Wait for completion** (may take 1-3 minutes)

6. **Check the output folder** - You should see:
   ```
   pygen_output/
   ├── main.py              # Main GUI code
   ├── assets/              # Images/icons (if any)
   │   └── *.png
   └── README.md            # PyGen info
   ```

---

### Step 4: Review Generated Code (5 minutes)

1. **Open `pygen_output/main.py`** in a text editor

2. **Look for widget variable names** - PyGen creates variables like:
   ```python
   button_upload = tk.Button(...)
   entry_payer = tk.Entry(...)
   treeview_history = ttk.Treeview(...)
   # etc.
   ```

3. **Note down the widget names** - You'll need to map them to the bridge

---

### Step 5: Create Widget Mapping (10 minutes)

Create a file: `pygen_output/widget_mapping.py`

```python
"""
Widget mapping for PyGen-generated GUI.
Maps PyGen widget variable names to bridge expectations.
"""

def get_widget_mapping():
    """
    Return dictionary mapping bridge keys to PyGen widget variable names.

    IMPORTANT: Replace the values with actual variable names from PyGen's main.py
    """
    return {
        # Buttons
        'upload_button': 'button_upload',      # Change to actual PyGen name
        'submit_button': 'button_submit',      # Change to actual PyGen name
        'clear_button': 'button_clear',        # Change to actual PyGen name
        'delete_button': 'button_delete',      # Change to actual PyGen name

        # Entry fields (variables)
        'payer_var': 'var_payer',              # StringVar for payer entry
        'date_var': 'var_date',                # StringVar for date entry
        'amount_var': 'var_amount',            # StringVar for amount entry
        'currency_var': 'var_currency',        # StringVar for currency entry
        'vendor_var': 'var_vendor',            # StringVar for vendor entry
        'description_var': 'var_description',  # StringVar for description entry

        # Combobox
        'payment_combo': 'combo_payment',      # Combobox for payment method

        # Table
        'history_table': 'tree_history',       # Treeview for history

        # Progress
        'progress_bar': 'progress_ocr',        # Progressbar
        'progress_label': 'label_progress',    # Label for progress text

        # Character counter
        'char_counter_label': 'label_char_count',  # Label for description counter
    }
```

---

### Step 6: Integrate with PayPT Bridge (15 minutes)

Create a file: `src/gui/pygen_main.py`

```python
"""
PayPT Main GUI using PyGen-generated Tkinter code.
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Import PyGen-generated GUI
# This imports the main.py from pygen_output
pygen_output = project_root / 'pygen_output'
sys.path.insert(0, str(pygen_output))

import main as pygen_main  # PyGen's main.py
from widget_mapping import get_widget_mapping

# Import PayPT bridge
from src.gui.pygen_bridge import PayPTBridge

def integrate_pygen_gui():
    """
    Integrate PyGen-generated GUI with PayPT backend.
    """
    # Create bridge
    bridge = PayPTBridge()

    # Get the window from PyGen (you may need to adjust this)
    # PyGen typically creates a window variable
    window = pygen_main.window  # Or whatever PyGen names it
    bridge.window = window

    # Get widget mapping
    widget_names = get_widget_mapping()

    # Build gui_elements dictionary by looking up actual widgets
    # This maps the PyGen variables to our expected names
    gui_elements = {}

    # Get reference to PyGen's main module namespace
    pygen_namespace = vars(pygen_main)

    for bridge_key, pygen_var_name in widget_names.items():
        if pygen_var_name in pygen_namespace:
            gui_elements[bridge_key] = pygen_namespace[pygen_var_name]
        else:
            print(f"Warning: Widget '{pygen_var_name}' not found in PyGen code")

    # Setup callbacks
    bridge.setup_callbacks(window, gui_elements)

    # Load initial data
    bridge.load_history()

    # Return window for mainloop
    return window

def main():
    """Main entry point."""
    try:
        window = integrate_pygen_gui()
        window.mainloop()
    except Exception as e:
        import traceback
        print("Error starting PyGen GUI:")
        print(traceback.format_exc())
        input("Press Enter to exit...")
        sys.exit(1)

if __name__ == '__main__':
    main()
```

---

### Step 7: Test the Integration (10 minutes)

1. **Run the integrated GUI:**
   ```bash
   cd C:\SPB_Data\git\aesybite-paypt
   python src\gui\pygen_main.py
   ```

2. **Expected result:** GUI window opens with your Figma design

3. **If you get errors:**
   - Check widget mapping in `widget_mapping.py`
   - Look at PyGen's `main.py` for actual variable names
   - Adjust the mapping accordingly

4. **Test features:**
   - [ ] Click Upload button → file dialog opens
   - [ ] Select a receipt → OCR processes
   - [ ] Form fields pre-fill with OCR results
   - [ ] Fill remaining fields → Submit
   - [ ] Check history table → new entry appears
   - [ ] Double-click history → loads in form
   - [ ] Test Delete button

---

## 🔧 Troubleshooting

### Issue: "Module 'main' has no attribute 'window'"

**Solution:** PyGen may name the window differently. Check `pygen_output/main.py`:
```python
# Look for lines like:
root = tk.Tk()
# or
app = tk.Tk()
# or
window = tk.Tk()
```

Update `pygen_main.py` line 29:
```python
window = pygen_main.root  # Use the actual variable name
```

### Issue: "Widget 'button_upload' not found"

**Solution:** PyGen uses different variable names. Open `pygen_output/main.py` and find the actual names:
```python
# PyGen might create:
btn_upload_receipt = tk.Button(...)  # Not button_upload
```

Update `widget_mapping.py`:
```python
'upload_button': 'btn_upload_receipt',  # Use actual PyGen name
```

### Issue: PyGen generation fails

**Possible causes:**
1. **Wrong Figma URL format** - Try both:
   - `https://www.figma.com/file/TaRt77UkB2zS7kcqwiHlZK/Untitled`
   - `https://www.figma.com/design/TaRt77UkB2zS7kcqwiHlZK/Untitled`

2. **Invalid API token** - Verify token is correct in Figma settings

3. **File permissions** - Ensure Figma file is not private/restricted

4. **Unsupported components** - Check if Figma design uses only supported widgets:
   - Buttons ✅
   - Labels ✅
   - Text inputs ✅
   - Frames ✅
   - Complex custom components ❌

### Issue: GUI looks wrong

**Solution:**
1. Check if all assets copied from `pygen_output/assets/` to project
2. Verify fonts are available on your system
3. Adjust layout manually in PyGen's `main.py` if needed

---

## 📁 Final File Structure

After completion, you should have:

```
aesybite-paypt/
├── src/
│   └── gui/
│       ├── pygen_bridge.py      ✅ Integration bridge (created)
│       └── pygen_main.py        📝 Create this in Step 6
├── pygen_output/                📂 PyGen generates this in Step 3
│   ├── main.py                  (PyGen-generated GUI code)
│   ├── assets/                  (Images/icons)
│   └── widget_mapping.py        📝 Create this in Step 5
├── .env.figma                   ✅ Your credentials (secured)
└── main.py                      (Update to use PyGen GUI)
```

---

## 🚀 Next Steps After Integration

Once the GUI works:

1. **Update main.py** to use PyGen GUI by default:
   ```python
   from src.gui.pygen_main import main as gui_main

   if __name__ == '__main__':
       gui_main()
   ```

2. **Test all features thoroughly**

3. **Package with PyInstaller:**
   ```bash
   pyinstaller --name PayPT \
               --windowed \
               --add-data "pygen_output/assets;assets" \
               --add-data "tesseract;tesseract" \
               src/gui/pygen_main.py
   ```

4. **Create standalone executable**

---

## 📞 Need Help?

If you get stuck:

1. **Share the error message** - Copy full traceback
2. **Share PyGen output** - Show `pygen_output/main.py` structure
3. **Describe what happened** - What step failed?

I'm ready to help debug any integration issues!

---

## ⏱️ Estimated Time

- Step 1 (Download PyGen): 5 min
- Step 2 (Verify Figma): 2 min
- Step 3 (Generate code): 10 min
- Step 4 (Review code): 5 min
- Step 5 (Widget mapping): 10 min
- Step 6 (Integration): 15 min
- Step 7 (Testing): 10 min

**Total: ~1 hour**

Let me know when you've generated the PyGen code and I'll help you with the integration!
