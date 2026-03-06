"""Main GUI window for PayPT application."""

from __future__ import annotations

import logging
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Optional

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DRAG_DROP_AVAILABLE = True
except ImportError:
    DRAG_DROP_AVAILABLE = False
    # Fallback to regular Tk if tkinterdnd2 not available
    class TkinterDnD:
        class Tk(tk.Tk):
            pass

from src.models.expense import Expense
from src.models.payment_method import PaymentMethod


logger = logging.getLogger(__name__)


# Common currency codes
COMMON_CURRENCIES = ["USD", "EUR", "GBP", "CHF", "AUD", "CAD", "JPY", "CNY", "INR"]


class MainWindow(TkinterDnD.Tk if DRAG_DROP_AVAILABLE else tk.Tk):
    """Main application window with drag-drop, OCR, and expense management."""

    def __init__(self, config_manager, storage_manager, receipt_processor):
        """Initialize the main window.

        Args:
            config_manager: ConfigManager instance
            storage_manager: StorageManager instance
            receipt_processor: ReceiptProcessor instance
        """
        super().__init__()

        self.config_manager = config_manager
        self.storage_manager = storage_manager
        self.ocr_processor = receipt_processor

        # Current state
        self.current_expense_id: Optional[str] = None
        self.current_receipt_path: Optional[Path] = None
        self.is_processing = False

        # Configure window
        self.title("PayPT - Expense Tracker")
        self.geometry("900x700")

        # Create UI sections
        self._create_upload_section()
        self._create_progress_section()
        self._create_form_section()
        self._create_history_section()

        # Initial UI state
        self._hide_progress()
        self._set_mode_create()
        self._load_history()

    def _create_upload_section(self):
        """Create file upload section with drag-drop and file picker."""
        upload_frame = ttk.LabelFrame(self, text="Upload Receipt", padding=10)
        upload_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=5)

        # Drag-drop area
        if DRAG_DROP_AVAILABLE:
            drop_label = ttk.Label(
                upload_frame,
                text="Drag & Drop Receipt Here\n(PDF, JPG, PNG)",
                relief="solid",
                padding=20,
                background="#f0f0f0",
            )
            drop_label.pack(side="left", fill="x", expand=True, padx=(0, 5))

            # Register drag-drop
            self.drop_target_register(DND_FILES)
            self.dnd_bind('<<Drop>>', self._on_file_drop)
        else:
            drop_label = ttk.Label(
                upload_frame,
                text="Click 'Browse' to Select Receipt\n(PDF, JPG, PNG)",
                padding=20,
            )
            drop_label.pack(side="left", fill="x", expand=True, padx=(0, 5))

        # File picker button
        self.browse_button = ttk.Button(
            upload_frame,
            text="Browse...",
            command=self._on_browse_file,
        )
        self.browse_button.pack(side="right")

    def _create_progress_section(self):
        """Create OCR progress section (initially hidden)."""
        self.progress_frame = ttk.Frame(self)
        self.progress_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=5)

        ttk.Label(self.progress_frame, text="Processing receipt...").pack(side="left", padx=5)

        self.progress_bar = ttk.Progressbar(
            self.progress_frame,
            mode="indeterminate",
            length=300,
        )
        self.progress_bar.pack(side="left", fill="x", expand=True, padx=5)

    def _create_form_section(self):
        """Create expense entry form section."""
        form_frame = ttk.LabelFrame(self, text="Expense Details", padding=10)
        form_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=5)

        # String variables for form fields
        self.payer_var = tk.StringVar()
        self.date_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.currency_var = tk.StringVar(value="USD")
        self.vendor_var = tk.StringVar()
        self.description_var = tk.StringVar()
        self.payment_method_var = tk.StringVar(value=PaymentMethod.COMPANY_CREDIT_CARD.value)
        self.receipt_file_var = tk.StringVar()

        # Character counter for description
        self.char_count_var = tk.StringVar(value="0/50")
        self.description_var.trace_add("write", self._update_char_count)

        row = 0

        # Payer Name
        ttk.Label(form_frame, text="Payer Name:").grid(row=row, column=0, sticky="w", pady=2)
        ttk.Entry(form_frame, textvariable=self.payer_var, width=40).grid(row=row, column=1, sticky="ew", pady=2, padx=5)
        row += 1

        # Transaction Date
        ttk.Label(form_frame, text="Transaction Date:").grid(row=row, column=0, sticky="w", pady=2)
        ttk.Entry(form_frame, textvariable=self.date_var, width=40).grid(row=row, column=1, sticky="ew", pady=2, padx=5)
        ttk.Label(form_frame, text="(YYYY-MM-DD)", font=("", 8)).grid(row=row, column=2, sticky="w", pady=2)
        row += 1

        # Amount
        ttk.Label(form_frame, text="Amount:").grid(row=row, column=0, sticky="w", pady=2)
        ttk.Entry(form_frame, textvariable=self.amount_var, width=40).grid(row=row, column=1, sticky="ew", pady=2, padx=5)
        ttk.Label(form_frame, text="(e.g., 123.45)", font=("", 8)).grid(row=row, column=2, sticky="w", pady=2)
        row += 1

        # Currency
        ttk.Label(form_frame, text="Currency:").grid(row=row, column=0, sticky="w", pady=2)
        currency_combo = ttk.Combobox(
            form_frame,
            textvariable=self.currency_var,
            values=COMMON_CURRENCIES,
            width=37,
            state="readonly",
        )
        currency_combo.grid(row=row, column=1, sticky="ew", pady=2, padx=5)
        row += 1

        # Vendor
        ttk.Label(form_frame, text="Vendor:").grid(row=row, column=0, sticky="w", pady=2)
        ttk.Entry(form_frame, textvariable=self.vendor_var, width=40).grid(row=row, column=1, sticky="ew", pady=2, padx=5)
        row += 1

        # Description with character counter
        ttk.Label(form_frame, text="Description:").grid(row=row, column=0, sticky="w", pady=2)
        ttk.Entry(form_frame, textvariable=self.description_var, width=40).grid(row=row, column=1, sticky="ew", pady=2, padx=5)
        ttk.Label(form_frame, textvariable=self.char_count_var, font=("", 8)).grid(row=row, column=2, sticky="w", pady=2)
        row += 1

        # Payment Method
        ttk.Label(form_frame, text="Payment Method:").grid(row=row, column=0, sticky="w", pady=2)
        payment_combo = ttk.Combobox(
            form_frame,
            textvariable=self.payment_method_var,
            values=[pm.value for pm in PaymentMethod],
            width=37,
            state="readonly",
        )
        payment_combo.grid(row=row, column=1, sticky="ew", pady=2, padx=5)
        row += 1

        # Receipt file (read-only display)
        ttk.Label(form_frame, text="Receipt:").grid(row=row, column=0, sticky="w", pady=2)
        ttk.Entry(form_frame, textvariable=self.receipt_file_var, width=40, state="readonly").grid(row=row, column=1, sticky="ew", pady=2, padx=5)
        row += 1

        # Buttons
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=row, column=0, columnspan=3, pady=10)

        self.submit_button = ttk.Button(button_frame, text="Submit", command=self._on_submit)
        self.submit_button.pack(side="left", padx=5)

        self.clear_button = ttk.Button(button_frame, text="Clear", command=self._on_clear)
        self.clear_button.pack(side="left", padx=5)

        self.delete_button = ttk.Button(button_frame, text="Delete", command=self._on_delete)
        self.delete_button.pack(side="left", padx=5)

        # Configure column weights
        form_frame.columnconfigure(1, weight=1)

    def _create_history_section(self):
        """Create expense history table section."""
        history_frame = ttk.LabelFrame(self, text="Expense History", padding=10)
        history_frame.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=10, pady=5)

        # Treeview with scrollbar
        tree_scroll = ttk.Scrollbar(history_frame)
        tree_scroll.pack(side="right", fill="y")

        self.history_tree = ttk.Treeview(
            history_frame,
            columns=("Date", "Vendor", "Amount", "Currency", "Payer", "Description"),
            show="headings",
            yscrollcommand=tree_scroll.set,
        )
        tree_scroll.config(command=self.history_tree.yview)

        # Column headings
        self.history_tree.heading("Date", text="Date")
        self.history_tree.heading("Vendor", text="Vendor")
        self.history_tree.heading("Amount", text="Amount")
        self.history_tree.heading("Currency", text="Currency")
        self.history_tree.heading("Payer", text="Payer")
        self.history_tree.heading("Description", text="Description")

        # Column widths
        self.history_tree.column("Date", width=100)
        self.history_tree.column("Vendor", width=150)
        self.history_tree.column("Amount", width=100)
        self.history_tree.column("Currency", width=80)
        self.history_tree.column("Payer", width=120)
        self.history_tree.column("Description", width=200)

        self.history_tree.pack(fill="both", expand=True)

        # Double-click to edit
        self.history_tree.bind("<Double-Button-1>", self._on_history_double_click)

        # Refresh button
        ttk.Button(history_frame, text="Refresh", command=self._load_history).pack(pady=5)

        # Configure grid weights
        self.rowconfigure(3, weight=1)
        self.columnconfigure(0, weight=1)

    def _on_browse_file(self):
        """Handle file browser button click."""
        file_path = filedialog.askopenfilename(
            title="Select Receipt",
            filetypes=[
                ("Image and PDF files", "*.jpg *.jpeg *.png *.pdf"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("PNG files", "*.png"),
                ("PDF files", "*.pdf"),
                ("All files", "*.*"),
            ],
        )

        if file_path:
            self._process_receipt_file(file_path)

    def _on_file_drop(self, event):
        """Handle drag-drop file event."""
        # tkinterdnd2 returns file paths in curly braces
        files = self.tk.splitlist(event.data)
        if files:
            file_path = files[0]
            self._process_receipt_file(file_path)

    def _process_receipt_file(self, file_path: str):
        """Process receipt file with OCR in background thread."""
        if self.is_processing:
            messagebox.showwarning("Processing", "Please wait for current OCR to complete")
            return

        file_path_obj = Path(file_path)

        if not file_path_obj.exists():
            messagebox.showerror("Error", "File not found")
            return

        # Check file extension
        if file_path_obj.suffix.lower() not in [".jpg", ".jpeg", ".png", ".pdf"]:
            messagebox.showerror("Error", "Unsupported file type. Please use JPG, PNG, or PDF")
            return

        self.current_receipt_path = file_path_obj
        self.receipt_file_var.set(file_path_obj.name)

        # Start OCR in background
        self._show_progress()
        self.is_processing = True

        threading.Thread(
            target=self._ocr_worker,
            args=(str(file_path_obj),),
            daemon=True,
        ).start()

    def _ocr_worker(self, file_path: str):
        """Background OCR processing worker."""
        try:
            result = self.ocr_processor.process_receipt(file_path)

            # Update UI from main thread
            self.after(0, self._on_ocr_complete, result)
        except Exception as e:
            logger.error(f"OCR error: {e}")
            self.after(0, self._on_ocr_error, str(e))

    def _on_ocr_complete(self, result):
        """Handle OCR completion (runs on main thread)."""
        self._hide_progress()
        self.is_processing = False

        # Pre-fill form with OCR results
        if result.date:
            self.date_var.set(result.date)

        if result.amount is not None:
            self.amount_var.set(str(result.amount))

        if result.currency:
            self.currency_var.set(result.currency)

        if result.vendor:
            self.vendor_var.set(result.vendor)

        messagebox.showinfo(
            "OCR Complete",
            "Receipt processed. Please verify and complete the form.",
        )

    def _on_ocr_error(self, error_msg: str):
        """Handle OCR error (runs on main thread)."""
        self._hide_progress()
        self.is_processing = False

        messagebox.showerror(
            "OCR Error",
            f"Failed to process receipt:\n{error_msg}\n\nPlease enter details manually.",
        )

    def _on_submit(self):
        """Handle submit button click."""
        # Validate all fields
        errors = []

        payer = self.payer_var.get().strip()
        if not payer:
            errors.append("Payer Name is required")

        date_str = self.date_var.get().strip()
        try:
            if date_str:
                trans_date = date.fromisoformat(date_str)
            else:
                errors.append("Transaction Date is required")
                trans_date = None
        except ValueError:
            errors.append("Transaction Date must be in YYYY-MM-DD format")
            trans_date = None

        amount_str = self.amount_var.get().strip()
        try:
            if amount_str:
                amount = Decimal(amount_str)
                if amount <= 0:
                    errors.append("Amount must be greater than 0")
            else:
                errors.append("Amount is required")
                amount = None
        except (ValueError, InvalidOperation):
            errors.append("Amount must be a valid number")
            amount = None

        currency = self.currency_var.get().strip()
        if not currency:
            errors.append("Currency is required")

        vendor = self.vendor_var.get().strip()
        if not vendor:
            errors.append("Vendor is required")

        description = self.description_var.get().strip()
        if len(description) > 50:
            errors.append("Description must be 50 characters or less")

        payment_method = self.payment_method_var.get().strip()
        if not payment_method:
            errors.append("Payment Method is required")

        if not self.current_receipt_path:
            errors.append("Receipt file is required")

        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        # Create or update expense
        if self.current_expense_id:
            # Update existing
            expense = self.storage_manager.get_expense_by_id(self.current_expense_id)
            if not expense:
                messagebox.showerror("Error", "Expense not found")
                return

            expense.payer_name = payer
            expense.transaction_date = trans_date
            expense.amount = amount
            expense.currency = currency
            expense.vendor = vendor
            expense.description = description
            expense.payment_method = payment_method

            success = self.storage_manager.update_expense(expense, self.current_receipt_path)

            if success:
                messagebox.showinfo("Success", "Expense updated successfully")
                self._on_clear()
                self._load_history()
            else:
                messagebox.showerror("Error", "Failed to update expense")
        else:
            # Create new
            expense = Expense(
                payer_name=payer,
                transaction_date=trans_date,
                amount=amount,
                currency=currency,
                vendor=vendor,
                description=description,
                payment_method=payment_method,
            )

            success = self.storage_manager.save_expense(expense, self.current_receipt_path)

            if success:
                messagebox.showinfo("Success", "Expense saved successfully")
                self._on_clear()
                self._load_history()
            else:
                messagebox.showerror("Error", "Failed to save expense")

    def _on_clear(self):
        """Handle clear button click."""
        self.payer_var.set("")
        self.date_var.set("")
        self.amount_var.set("")
        self.currency_var.set("USD")
        self.vendor_var.set("")
        self.description_var.set("")
        self.payment_method_var.set(PaymentMethod.COMPANY_CREDIT_CARD.value)
        self.receipt_file_var.set("")

        self.current_expense_id = None
        self.current_receipt_path = None

        self._set_mode_create()

    def _on_delete(self):
        """Handle delete button click."""
        if not self.current_expense_id:
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this expense?",
        )

        if confirm:
            success = self.storage_manager.delete_expense(self.current_expense_id)

            if success:
                messagebox.showinfo("Success", "Expense deleted successfully")
                self._on_clear()
                self._load_history()
            else:
                messagebox.showerror("Error", "Failed to delete expense")

    def _on_history_double_click(self, event):
        """Handle double-click on history table row."""
        selection = self.history_tree.selection()
        if not selection:
            return

        # The item ID is the expense ID
        expense_id = selection[0]

        expense = self.storage_manager.get_expense_by_id(expense_id)
        if not expense:
            messagebox.showerror("Error", "Expense not found")
            return

        # Load into form
        self.current_expense_id = expense.id
        self.payer_var.set(expense.payer_name)
        self.date_var.set(expense.transaction_date.isoformat() if expense.transaction_date else "")
        self.amount_var.set(str(expense.amount) if expense.amount else "")
        self.currency_var.set(expense.currency)
        self.vendor_var.set(expense.vendor)
        self.description_var.set(expense.description)
        self.payment_method_var.set(expense.payment_method)
        self.receipt_file_var.set(expense.receipt_path)

        if expense.receipt_path:
            self.current_receipt_path = Path(expense.receipt_path)

        self._set_mode_edit()

    def _load_history(self):
        """Load expense history into table."""
        # Clear existing
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        # Load all expenses
        expenses = self.storage_manager.load_all_expenses()

        for expense in expenses:
            date_str = expense.transaction_date.isoformat() if expense.transaction_date else ""
            amount_str = str(expense.amount) if expense.amount else ""

            # Use expense ID as the item identifier (iid)
            self.history_tree.insert(
                "",
                "end",
                iid=expense.id,  # Store ID as item identifier
                values=(
                    date_str,
                    expense.vendor,
                    amount_str,
                    expense.currency,
                    expense.payer_name,
                    expense.description,
                ),
            )

    def _update_char_count(self, *args):
        """Update character counter for description field."""
        desc = self.description_var.get()
        count = len(desc)
        self.char_count_var.set(f"{count}/50")

    def _show_progress(self):
        """Show OCR progress bar."""
        self.progress_frame.grid()
        self.progress_bar.start(10)

    def _hide_progress(self):
        """Hide OCR progress bar."""
        self.progress_bar.stop()
        self.progress_frame.grid_remove()

    def _set_mode_create(self):
        """Set UI to create mode."""
        self.submit_button.config(text="Submit")
        self.delete_button.config(state="disabled")

    def _set_mode_edit(self):
        """Set UI to edit mode."""
        self.submit_button.config(text="Update")
        self.delete_button.config(state="normal")
