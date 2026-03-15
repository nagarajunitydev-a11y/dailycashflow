"""
Daily Entry Screen - Cash Entry Form
Daily Cash Report System
"""

import customtkinter as ctk
from datetime import datetime, date
from config import COLORS, DENOMINATIONS, DATE_FORMAT
from ui_components import (
    StyledEntry, StyledButton, StyledLabel, GradientFrame,
    ToastNotification, ConfirmDialog
)
from utils import format_currency, calculate_total_cash, validate_integer, validate_numeric
import database
import os


class DailyEntryScreen(ctk.CTkFrame):
    """Daily cash entry form with denomination fields and auto-calculations."""

    def __init__(self, master, app_ref=None):
        super().__init__(master, fg_color="transparent")
        self.app_ref = app_ref
        self.denomination_entries = {}
        self.current_report_id = None
        self._build_ui()
        self._refresh_persons()

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 16))

        StyledLabel(header, text="Daily Cash Entry", style="title").pack(side="left")
        StyledLabel(
            header, text="Enter daily cash denomination details",
            style="subtitle"
        ).pack(side="left", padx=(16, 0), pady=(6, 0))

        # === FIXED BOTTOM PANEL (pack BEFORE scroll so it claims bottom space) ===
        bottom_panel = ctk.CTkFrame(self, fg_color="transparent")
        bottom_panel.pack(side="bottom", fill="x", padx=4, pady=(0, 4))
        self._build_bottom_panel(bottom_panel)

        # Main scrollable content (fills remaining space between header and bottom)
        scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=COLORS["bg_light"],
            scrollbar_button_hover_color=COLORS["primary"]
        )
        scroll_frame.pack(fill="both", expand=True, padx=4)

        # === BASIC INFO CARD ===
        basic_card = GradientFrame(scroll_frame)
        basic_card.pack(fill="x", pady=(0, 12))

        basic_inner = ctk.CTkFrame(basic_card, fg_color="transparent")
        basic_inner.pack(fill="x", padx=20, pady=16)

        StyledLabel(basic_inner, text="📋 Basic Information", style="heading").pack(anchor="w", pady=(0, 12))

        # Row: Date + Person
        row1 = ctk.CTkFrame(basic_inner, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 12))
        row1.grid_columnconfigure((0, 1), weight=1, uniform="basic")

        # Date field
        date_frame = ctk.CTkFrame(row1, fg_color="transparent")
        date_frame.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        ctk.CTkLabel(
            date_frame, text="Date *",
            font=("Inter", 11, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.date_entry = StyledEntry(date_frame, placeholder="YYYY-MM-DD", width=280)
        self.date_entry.pack(fill="x")
        self.date_entry.insert(0, datetime.now().strftime(DATE_FORMAT))
        self.date_entry.bind("<FocusOut>", self._on_date_or_person_change)

        # Today button
        today_btn = ctk.CTkButton(
            date_frame, text="Today",
            width=60, height=28,
            font=("Inter", 10),
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["primary"],
            corner_radius=6,
            command=self._set_today
        )
        today_btn.pack(anchor="w", pady=(4, 0))

        # Person dropdown
        person_frame = ctk.CTkFrame(row1, fg_color="transparent")
        person_frame.grid(row=0, column=1, padx=(8, 0), sticky="nsew")

        ctk.CTkLabel(
            person_frame, text="Person Name *",
            font=("Inter", 11, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.person_var = ctk.StringVar(value="-- Select Person --")
        self.person_dropdown = ctk.CTkOptionMenu(
            person_frame,
            variable=self.person_var,
            values=["-- Select Person --"],
            width=280, height=38,
            font=("Inter", 12),
            fg_color=COLORS["input_bg"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_medium"],
            dropdown_hover_color=COLORS["primary"],
            dropdown_text_color=COLORS["text_primary"],
            corner_radius=8,
            command=self._on_person_selected
        )
        self.person_dropdown.pack(fill="x")

        # Refresh persons button
        refresh_btn = ctk.CTkButton(
            person_frame, text="↻ Refresh",
            width=80, height=28,
            font=("Inter", 10),
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["primary"],
            corner_radius=6,
            command=self._refresh_persons
        )
        refresh_btn.pack(anchor="w", pady=(4, 0))

        # Opening Balance (read-only)
        opening_frame = ctk.CTkFrame(basic_inner, fg_color="transparent")
        opening_frame.pack(fill="x", pady=(0, 4))

        ctk.CTkLabel(
            opening_frame, text="Opening Balance (auto-filled from previous closing)",
            font=("Inter", 11, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.opening_entry = StyledEntry(opening_frame, placeholder="0.00", width=280)
        self.opening_entry.pack(anchor="w")
        self.opening_entry.insert(0, "0.00")
        self.opening_entry.bind("<KeyRelease>", self._calculate_all)

        # === DENOMINATION CARD ===
        den_card = GradientFrame(scroll_frame)
        den_card.pack(fill="x", pady=(0, 12))

        den_inner = ctk.CTkFrame(den_card, fg_color="transparent")
        den_inner.pack(fill="x", padx=20, pady=16)

        StyledLabel(den_inner, text="💵 Cash Denominations", style="heading").pack(anchor="w", pady=(0, 12))

        # Denomination grid
        den_grid = ctk.CTkFrame(den_inner, fg_color="transparent")
        den_grid.pack(fill="x")
        den_grid.grid_columnconfigure((0, 1), weight=1, uniform="den")

        for i, den in enumerate(DENOMINATIONS):
            col = i % 2
            row = i // 2

            den_item = ctk.CTkFrame(den_grid, fg_color="transparent")
            den_item.grid(row=row, column=col, padx=8, pady=4, sticky="nsew")

            item_inner = ctk.CTkFrame(
                den_item,
                fg_color=COLORS["bg_dark"],
                corner_radius=8,
                border_width=1,
                border_color=COLORS["border"]
            )
            item_inner.pack(fill="x")

            item_content = ctk.CTkFrame(item_inner, fg_color="transparent")
            item_content.pack(fill="x", padx=12, pady=8)

            # Icon indicator
            icon = "💵" if den["type"] == "note" else "🪙"
            ctk.CTkLabel(
                item_content, text=f"{icon} {den['label']}",
                font=("Inter", 11, "bold"),
                text_color=COLORS["text_primary"]
            ).pack(side="left")

            # Count entry
            entry = StyledEntry(item_content, placeholder="0", width=80)
            entry.pack(side="right")
            entry.insert(0, "0")
            entry.bind("<KeyRelease>", self._calculate_all)

            # Only allow numeric input
            vcmd = (self.register(self._validate_int_input), '%P')
            entry.configure(validate="key", validatecommand=vcmd)

            self.denomination_entries[den["key"]] = entry

            # Amount label
            amount_label = ctk.CTkLabel(
                item_content, text="= ₹0",
                font=("Inter", 10),
                text_color=COLORS["secondary"],
                width=80
            )
            amount_label.pack(side="right", padx=(0, 8))
            den["amount_label"] = amount_label

        # Total Cash (auto-calculated)
        total_cash_frame = ctk.CTkFrame(
            den_inner,
            fg_color=COLORS["primary"],
            corner_radius=8
        )
        total_cash_frame.pack(fill="x", pady=(12, 0))

        total_cash_inner = ctk.CTkFrame(total_cash_frame, fg_color="transparent")
        total_cash_inner.pack(fill="x", padx=16, pady=10)

        ctk.CTkLabel(
            total_cash_inner, text="💰 Total Cash Amount",
            font=("Inter", 13, "bold"),
            text_color="white"
        ).pack(side="left")

        self.total_cash_label = ctk.CTkLabel(
            total_cash_inner, text="₹0.00",
            font=("Inter", 16, "bold"),
            text_color="white"
        )
        self.total_cash_label.pack(side="right")

        # === COLLECTION CARD ===
        coll_card = GradientFrame(scroll_frame)
        coll_card.pack(fill="x", pady=(0, 12))

        coll_inner = ctk.CTkFrame(coll_card, fg_color="transparent")
        coll_inner.pack(fill="x", padx=20, pady=16)

        StyledLabel(coll_inner, text="📱 Collection & Expenses", style="heading").pack(anchor="w", pady=(0, 12))

        coll_grid = ctk.CTkFrame(coll_inner, fg_color="transparent")
        coll_grid.pack(fill="x")
        coll_grid.grid_columnconfigure((0, 1), weight=1, uniform="coll")

        # GPay Amount
        gpay_frame = ctk.CTkFrame(coll_grid, fg_color="transparent")
        gpay_frame.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        ctk.CTkLabel(
            gpay_frame, text="📱 GPay / UPI Amount",
            font=("Inter", 11, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.gpay_entry = StyledEntry(gpay_frame, placeholder="0.00", width=280)
        self.gpay_entry.pack(fill="x")
        self.gpay_entry.insert(0, "0.00")
        self.gpay_entry.bind("<KeyRelease>", self._calculate_all)

        # Expenses
        exp_frame = ctk.CTkFrame(coll_grid, fg_color="transparent")
        exp_frame.grid(row=0, column=1, padx=(8, 0), sticky="nsew")

        ctk.CTkLabel(
            exp_frame, text="💸 Expenses",
            font=("Inter", 11, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.expenses_entry = StyledEntry(exp_frame, placeholder="0.00", width=280)
        self.expenses_entry.pack(fill="x")
        self.expenses_entry.insert(0, "0.00")
        self.expenses_entry.bind("<KeyRelease>", self._calculate_all)

    def _build_bottom_panel(self, parent):
        """Build the fixed bottom panel with summary and action buttons."""

        # Summary strip — always visible at the bottom
        summary_frame = ctk.CTkFrame(
            parent,
            fg_color=COLORS["bg_dark"],
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"]
        )
        summary_frame.pack(fill="x", pady=(0, 8))

        summary_inner = ctk.CTkFrame(summary_frame, fg_color="transparent")
        summary_inner.pack(fill="x", padx=16, pady=10)
        summary_inner.grid_columnconfigure((0, 1, 2), weight=1, uniform="summary")

        # Total Collection
        tc_frame = ctk.CTkFrame(summary_inner, fg_color="transparent")
        tc_frame.grid(row=0, column=0, sticky="nsew")

        ctk.CTkLabel(
            tc_frame, text="Total Collection",
            font=("Inter", 10),
            text_color=COLORS["text_muted"]
        ).pack()
        self.total_collection_label = ctk.CTkLabel(
            tc_frame, text="₹0.00",
            font=("Inter", 15, "bold"),
            text_color=COLORS["secondary"]
        )
        self.total_collection_label.pack()

        # Expenses display
        exp_display = ctk.CTkFrame(summary_inner, fg_color="transparent")
        exp_display.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(
            exp_display, text="Expenses",
            font=("Inter", 10),
            text_color=COLORS["text_muted"]
        ).pack()
        self.expenses_display_label = ctk.CTkLabel(
            exp_display, text="₹0.00",
            font=("Inter", 15, "bold"),
            text_color=COLORS["danger"]
        )
        self.expenses_display_label.pack()

        # Closing Balance
        cb_frame = ctk.CTkFrame(summary_inner, fg_color="transparent")
        cb_frame.grid(row=0, column=2, sticky="nsew")

        ctk.CTkLabel(
            cb_frame, text="Closing Balance",
            font=("Inter", 10),
            text_color=COLORS["text_muted"]
        ).pack()
        self.closing_balance_label = ctk.CTkLabel(
            cb_frame, text="₹0.00",
            font=("Inter", 15, "bold"),
            text_color=COLORS["primary"]
        )
        self.closing_balance_label.pack()

        # Action buttons — always visible at the bottom
        action_frame = ctk.CTkFrame(parent, fg_color="transparent")
        action_frame.pack(fill="x")

        # Left: Clear button
        StyledButton(
            action_frame, text="Clear Form",
            variant="outline", width=120,
            icon="🗑", command=self._clear_form
        ).pack(side="left", padx=(0, 8))

        # Load existing entry
        StyledButton(
            action_frame, text="Load Entry",
            variant="outline", width=120,
            icon="📂", command=self._load_existing
        ).pack(side="left", padx=(0, 8))

        # Right: Action buttons
        StyledButton(
            action_frame, text="Print",
            variant="outline", width=100,
            icon="🖨", command=self._print_report
        ).pack(side="right", padx=(8, 0))

        StyledButton(
            action_frame, text="Submit",
            variant="secondary", width=120,
            icon="✅", command=lambda: self._save_report("submitted")
        ).pack(side="right", padx=(8, 0))

        StyledButton(
            action_frame, text="Save Draft",
            variant="primary", width=120,
            icon="💾", command=lambda: self._save_report("saved")
        ).pack(side="right")

    def _validate_int_input(self, value):
        """Validate input is numeric."""
        if value == "":
            return True
        try:
            int(value)
            return True
        except ValueError:
            return False

    def _set_today(self):
        """Set date to today."""
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, datetime.now().strftime(DATE_FORMAT))
        self._on_date_or_person_change()

    def _refresh_persons(self):
        """Refresh the persons dropdown."""
        persons = database.get_all_persons()
        self._persons_data = {p["PersonName"]: p["PersonID"] for p in persons}
        names = ["-- Select Person --"] + list(self._persons_data.keys())
        self.person_dropdown.configure(values=names)

    def _on_person_selected(self, value):
        """Handle person selection change."""
        self._on_date_or_person_change()

    def _on_date_or_person_change(self, event=None):
        """When date or person changes, check DB and load or reset form."""
        date_str = self.date_entry.get().strip()
        person_name = self.person_var.get()

        if person_name == "-- Select Person --" or not date_str:
            return

        # Validate date format before querying
        try:
            datetime.strptime(date_str, DATE_FORMAT)
        except ValueError:
            return

        person_id = self._persons_data.get(person_name)
        if not person_id:
            return

        # Check if an entry already exists for this person + date
        existing = database.get_daily_report(date_str, person_id)

        if existing:
            # Record found — populate all fields from stored data
            self._populate_form(existing)
            self.current_report_id = existing.get("ReportID")
        else:
            # No record — reset form to defaults and fetch opening balance
            self._reset_form_defaults()
            opening = database.get_opening_balance(person_id, date_str)
            self.opening_entry.delete(0, "end")
            self.opening_entry.insert(0, f"{opening:.2f}")
            self.current_report_id = None

        self._calculate_all()

    def _reset_form_defaults(self):
        """Reset all form fields to their default values (zeros)."""
        # Reset opening balance
        self.opening_entry.delete(0, "end")
        self.opening_entry.insert(0, "0.00")

        # Reset all denomination entries to 0
        for entry in self.denomination_entries.values():
            entry.delete(0, "end")
            entry.insert(0, "0")

        # Reset denomination amount labels
        for den in DENOMINATIONS:
            if "amount_label" in den:
                den["amount_label"].configure(text="= ₹0")

        # Reset GPay
        self.gpay_entry.delete(0, "end")
        self.gpay_entry.insert(0, "0.00")

        # Reset Expenses
        self.expenses_entry.delete(0, "end")
        self.expenses_entry.insert(0, "0.00")

    def _populate_form(self, report):
        """Populate form with existing report data."""
        field_mapping = {
            "den_500": "Den500", "den_200": "Den200", "den_100": "Den100",
            "den_50": "Den50", "den_20": "Den20", "den_10": "Den10",
            "coin_10": "Coin10", "coin_5": "Coin5", "coin_2": "Coin2", "coin_1": "Coin1"
        }

        # Opening balance
        self.opening_entry.delete(0, "end")
        self.opening_entry.insert(0, f"{report.get('OpeningBalance', 0):.2f}")

        # Denominations
        for form_key, db_key in field_mapping.items():
            entry = self.denomination_entries.get(form_key)
            if entry:
                entry.delete(0, "end")
                entry.insert(0, str(report.get(db_key, 0)))

        # GPay
        self.gpay_entry.delete(0, "end")
        self.gpay_entry.insert(0, f"{report.get('GPay', 0):.2f}")

        # Expenses
        self.expenses_entry.delete(0, "end")
        self.expenses_entry.insert(0, f"{report.get('Expenses', 0):.2f}")

        self._calculate_all()

    def _calculate_all(self, event=None):
        """Recalculate all totals."""
        # Calculate denomination amounts and total cash
        total_cash = 0.0
        for den in DENOMINATIONS:
            entry = self.denomination_entries.get(den["key"])
            if entry:
                try:
                    count = int(entry.get() or 0)
                except ValueError:
                    count = 0
                amount = den["value"] * count
                total_cash += amount

                # Update amount label
                if "amount_label" in den:
                    den["amount_label"].configure(text=f"= ₹{amount:,}")

        self.total_cash_label.configure(text=format_currency(total_cash))

        # GPay
        try:
            gpay = float(self.gpay_entry.get() or 0)
        except ValueError:
            gpay = 0

        # Total Collection
        total_collection = total_cash + gpay
        self.total_collection_label.configure(text=format_currency(total_collection))

        # Expenses
        try:
            expenses = float(self.expenses_entry.get() or 0)
        except ValueError:
            expenses = 0
        self.expenses_display_label.configure(text=format_currency(expenses))

        # Opening Balance
        try:
            opening = float(self.opening_entry.get() or 0)
        except ValueError:
            opening = 0

        # Closing Balance
        closing = opening + total_collection - expenses
        self.closing_balance_label.configure(text=format_currency(closing))

    def _get_form_data(self, status="saved"):
        """Get all form data as a dictionary."""
        date_str = self.date_entry.get().strip()
        person_name = self.person_var.get()

        # Validation
        if not date_str:
            return None, "Please select a date."

        try:
            datetime.strptime(date_str, DATE_FORMAT)
        except ValueError:
            return None, "Invalid date format. Use YYYY-MM-DD."

        if person_name == "-- Select Person --":
            return None, "Please select a person."

        person_id = self._persons_data.get(person_name)
        if not person_id:
            return None, "Invalid person selected."

        # Get denomination values
        den_values = {}
        for den in DENOMINATIONS:
            entry = self.denomination_entries.get(den["key"])
            try:
                val = int(entry.get() or 0)
            except ValueError:
                val = 0
            den_values[den["key"]] = val

        # Calculate totals
        total_cash = sum(
            d["value"] * den_values.get(d["key"], 0) for d in DENOMINATIONS
        )

        try:
            gpay = float(self.gpay_entry.get() or 0)
        except ValueError:
            gpay = 0

        total_collection = total_cash + gpay

        try:
            expenses = float(self.expenses_entry.get() or 0)
        except ValueError:
            expenses = 0

        try:
            opening = float(self.opening_entry.get() or 0)
        except ValueError:
            opening = 0

        closing = opening + total_collection - expenses

        data = {
            "date": date_str,
            "person_id": person_id,
            "opening_balance": opening,
            "total_cash": total_cash,
            "gpay": gpay,
            "total_collection": total_collection,
            "expenses": expenses,
            "closing_balance": closing,
            "status": status,
        }
        data.update(den_values)

        return data, None

    def _save_report(self, status="saved"):
        """Save or submit the daily report."""
        data, error = self._get_form_data(status)
        if error:
            ToastNotification(self, title="Validation Error", message=error, msg_type="warning")
            return

        success, msg, report_id = database.save_daily_report(data)
        if success:
            self.current_report_id = report_id
            msg_type = "success"
            # Refresh dashboard if available
            if self.app_ref:
                self.app_ref.refresh_dashboard()
        else:
            msg_type = "error"

        ToastNotification(self, title="Save Report", message=msg, msg_type=msg_type)

    def _load_existing(self):
        """Load an existing report for editing."""
        date_str = self.date_entry.get().strip()
        person_name = self.person_var.get()

        if person_name == "-- Select Person --" or not date_str:
            ToastNotification(
                self, title="Load Entry",
                message="Please select a date and person first.",
                msg_type="warning"
            )
            return

        person_id = self._persons_data.get(person_name)
        if not person_id:
            return

        existing = database.get_daily_report(date_str, person_id)
        if existing:
            self._populate_form(existing)
            self.current_report_id = existing.get("ReportID")
            ToastNotification(
                self, title="Load Entry",
                message="Entry loaded successfully.",
                msg_type="success"
            )
        else:
            ToastNotification(
                self, title="Load Entry",
                message="No entry found for this date and person.",
                msg_type="info"
            )

    def _clear_form(self):
        """Clear all form fields."""
        dialog = ConfirmDialog(
            self,
            title="Clear Form",
            message="Are you sure you want to clear all fields?",
            confirm_text="Clear",
            cancel_text="Cancel"
        )
        if not dialog.result:
            return

        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, datetime.now().strftime(DATE_FORMAT))
        self.person_var.set("-- Select Person --")
        self.opening_entry.delete(0, "end")
        self.opening_entry.insert(0, "0.00")

        for entry in self.denomination_entries.values():
            entry.delete(0, "end")
            entry.insert(0, "0")

        self.gpay_entry.delete(0, "end")
        self.gpay_entry.insert(0, "0.00")
        self.expenses_entry.delete(0, "end")
        self.expenses_entry.insert(0, "0.00")

        self.current_report_id = None
        self._calculate_all()

    def _print_report(self):
        """Export current report to PDF and open it."""
        data, error = self._get_form_data()
        if error:
            ToastNotification(self, title="Print Error", message=error, msg_type="warning")
            return

        person_name = self.person_var.get()
        date_str = self.date_entry.get().strip()
        person_id = self._persons_data.get(person_name)

        # Build report data dict matching database format
        report_data = {
            "Date": date_str,
            "PersonName": person_name,
            "OpeningBalance": data["opening_balance"],
            "Den500": data.get("den_500", 0),
            "Den200": data.get("den_200", 0),
            "Den100": data.get("den_100", 0),
            "Den50": data.get("den_50", 0),
            "Den20": data.get("den_20", 0),
            "Den10": data.get("den_10", 0),
            "Coin10": data.get("coin_10", 0),
            "Coin5": data.get("coin_5", 0),
            "Coin2": data.get("coin_2", 0),
            "Coin1": data.get("coin_1", 0),
            "TotalCash": data["total_cash"],
            "GPay": data["gpay"],
            "TotalCollection": data["total_collection"],
            "Expenses": data["expenses"],
            "ClosingBalance": data["closing_balance"],
            "Status": data["status"],
        }

        try:
            from pdf_export import export_daily_report_pdf
            filepath = export_daily_report_pdf(report_data, person_name)
            # Open PDF
            os.startfile(filepath)
            ToastNotification(
                self, title="Print",
                message=f"Report exported and opened.\n\nFile: {os.path.basename(filepath)}",
                msg_type="success"
            )
        except Exception as e:
            ToastNotification(
                self, title="Print Error",
                message=f"Failed to generate PDF: {str(e)}",
                msg_type="error"
            )

