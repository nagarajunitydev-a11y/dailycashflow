"""
Dashboard Screen
Daily Cash Report System
"""

import customtkinter as ctk
import threading
from datetime import datetime
from config import COLORS, CURRENCY_SYMBOL, DATE_FORMAT
from ui_components import StatCard, StyledLabel, GradientFrame, StyledEntry, StyledButton, DataTable, ToastNotification
from utils import format_currency
import database
import email_service


class DashboardScreen(ctk.CTkFrame):
    """Main dashboard with statistics and Daily Cash Flow report."""

    def __init__(self, master, app_ref=None):
        super().__init__(master, fg_color="transparent")
        self.app_ref = app_ref
        self._build_ui()
        self.refresh_data()

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 20))

        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left")

        StyledLabel(
            title_frame, text="Dashboard",
            style="title"
        ).pack(side="left")

        StyledLabel(
            title_frame, text="Overview of your daily cash operations",
            style="subtitle"
        ).pack(side="left", padx=(16, 0), pady=(6, 0))

        right_frame = ctk.CTkFrame(header, fg_color="transparent")
        right_frame.pack(side="right")

        StyledButton(
            right_frame, text="Monthly Report",
            variant="secondary", width=140, icon="📊",
            command=self._generate_monthly_report
        ).pack(side="right")

        # Stats cards row
        self.stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_frame.pack(fill="x", padx=4, pady=(0, 20))

        self.stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="stat")

        self.card_persons = StatCard(
            self.stats_frame, title="Active Persons",
            value="0", icon_text="👥", color=COLORS["primary"]
        )
        self.card_persons.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        self.card_today = StatCard(
            self.stats_frame, title="Today's Entries",
            value="0", icon_text="📝", color=COLORS["secondary"]
        )
        self.card_today.grid(row=0, column=1, padx=8, sticky="nsew")

        self.card_collection = StatCard(
            self.stats_frame, title="Today's Collection",
            value=f"{CURRENCY_SYMBOL}0", icon_text="💰", color=COLORS["accent"]
        )
        self.card_collection.grid(row=0, column=2, padx=8, sticky="nsew")

        self.card_monthly = StatCard(
            self.stats_frame, title="Monthly Collection",
            value=f"{CURRENCY_SYMBOL}0", icon_text="📊", color="#8B5CF6"
        )
        self.card_monthly.grid(row=0, column=3, padx=(8, 0), sticky="nsew")

        # Second row of stats
        self.stats_frame2 = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_frame2.pack(fill="x", padx=4, pady=(0, 20))
        self.stats_frame2.grid_columnconfigure((0, 1), weight=1, uniform="stat2")

        self.card_expenses = StatCard(
            self.stats_frame2, title="Monthly Expenses",
            value=f"{CURRENCY_SYMBOL}0", icon_text="💸", color=COLORS["danger"]
        )
        self.card_expenses.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        self.card_total_reports = StatCard(
            self.stats_frame2, title="Total Reports",
            value="0", icon_text="📋", color="#0EA5E9"
        )
        self.card_total_reports.grid(row=0, column=1, padx=(8, 0), sticky="nsew")

        # Daily Cash Flow Report section
        cash_flow_card = GradientFrame(self)
        cash_flow_card.pack(fill="both", expand=True, padx=4, pady=(0, 4))
        
        cf_header = ctk.CTkFrame(cash_flow_card, fg_color="transparent")
        cf_header.pack(fill="x", padx=20, pady=(16, 0))
        
        StyledLabel(
            cf_header, text="📅 Daily Cash Flow Report",
            style="heading"
        ).pack(side="left")
        
        # Date selector
        date_frame = ctk.CTkFrame(cf_header, fg_color="transparent")
        date_frame.pack(side="right")
        
        ctk.CTkLabel(
            date_frame, text="Select Date:",
            font=("Inter", 11, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(side="left", padx=(0, 8))
        
        self.date_entry = StyledEntry(date_frame, placeholder="YYYY-MM-DD", width=120)
        self.date_entry.pack(side="left")
        self.date_entry.insert(0, datetime.now().strftime(DATE_FORMAT))
        self.date_entry.bind("<FocusOut>", self._on_date_change)
        self.date_entry.bind("<Return>", self._on_date_change)
        
        from ui_components import DatePickerDialog
        def open_dashboard_date_picker():
            dialog = DatePickerDialog(self, initial_date=self.date_entry.get())
            if dialog.result:
                self.date_entry.delete(0, "end")
                self.date_entry.insert(0, dialog.result)
                self.refresh_data()

        StyledButton(
            date_frame, text="", icon="📅", width=38,
            command=open_dashboard_date_picker, variant="outline"
        ).pack(side="left", padx=(4, 0))
        
        StyledButton(
            date_frame, text="Today",
            variant="outline", width=60,
            command=self._set_today
        ).pack(side="left", padx=(8, 0))
        
        StyledButton(
            date_frame, text="Send Report",
            variant="secondary", width=100, icon="✉️",
            command=self._send_report
        ).pack(side="left", padx=(8, 0))

        # Cash Flow Summary Bar
        self.cf_summary_frame = ctk.CTkFrame(
            cash_flow_card,
            fg_color=COLORS["bg_dark"],
            corner_radius=8
        )
        self.cf_summary_frame.pack(fill="x", padx=20, pady=(12, 12))
        
        cf_inner = ctk.CTkFrame(self.cf_summary_frame, fg_color="transparent")
        cf_inner.pack(fill="x", padx=16, pady=10)
        
        self.cf_labels = {}
        for item, color in [("Opening Balance", "text_primary"), 
                            ("Total Income", "secondary"), 
                            ("Total Expense", "danger"), 
                            ("Closing Balance", "primary")]:
            tf = ctk.CTkFrame(cf_inner, fg_color="transparent")
            tf.pack(side="left", expand=True)
            ctk.CTkLabel(tf, text=item, font=("Inter", 10), text_color=COLORS["text_muted"]).pack()
            lbl = ctk.CTkLabel(tf, text="₹0.00", font=("Inter", 14, "bold"), text_color=COLORS[color])
            lbl.pack()
            self.cf_labels[item] = lbl
            
        # Transactions Table
        self.transactions_table = DataTable(
            cash_flow_card,
            columns=["ID", "Person Name", "Opening", "Income", "Expense", "Closing", "Status"],
            column_widths=[40, 120, 90, 90, 90, 90, 70]
        )
        self.transactions_table.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    def _set_today(self):
        """Set the date filter to today."""
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, datetime.now().strftime(DATE_FORMAT))
        self.refresh_data()
        
    def _generate_monthly_report(self):
        """Show Month/Year picker and generate monthly report."""
        from ui_components import MonthYearPickerDialog
        from pdf_export import export_monthly_summary_pdf
        import os

        dialog = MonthYearPickerDialog(self)
        if dialog.result:
            month, year = dialog.result
            
            # Fetch data
            summary = database.get_monthly_summary(year, month)
            start_date = f"{year}-{month:02d}-01"
            if month == 12:
                end_date = f"{year + 1}-01-01"
            else:
                end_date = f"{year}-{month + 1:02d}-01"
            totals = database.get_grand_totals(start_date, end_date)
            
            if not summary:
                ToastNotification(self, title="Info", message="No records found for the selected month.", msg_type="info")
                return

            try:
                filepath = export_monthly_summary_pdf(summary, year, month, totals)
                os.startfile(filepath)
                ToastNotification(
                    self, title="Success",
                    message="Monthly report generated.",
                    msg_type="success"
                )
            except Exception as e:
                ToastNotification(
                    self, title="Error",
                    message=f"Failed to generate report: {str(e)}",
                    msg_type="error"
                )

    def _on_date_change(self, event=None):
        """Trigger update when date changes."""
        self.refresh_data()

    def _send_report(self):
        """Trigger PDF generation and send email via background thread to prevent UI freezing."""
        date_str = self.date_entry.get().strip()
        try:
            datetime.strptime(date_str, DATE_FORMAT)
        except ValueError:
            date_str = datetime.now().strftime(DATE_FORMAT)

        ToastNotification(self, title="Sending...", message=f"Generating and dispatching report for {date_str}...", msg_type="info", duration=2000)
        
        def dispatch_email():
            success, msg = email_service.send_daily_report_email(date_str, manual=True)
            # Schedule toast on the main thread — Tkinter is NOT thread-safe
            if success:
                self.after(0, lambda: ToastNotification(self, title="Success", message=msg, msg_type="success"))
            else:
                self.after(0, lambda: ToastNotification(self, title="Error", message=msg, msg_type="error", duration=5000))

        # Submit on background thread so SMPT delay doesn't lock UI
        threading.Thread(target=dispatch_email, daemon=True).start()

    def refresh_data(self):
        """Refresh dashboard data and cash flow from database."""
        try:
            # Refresh top stats
            stats = database.get_dashboard_stats()

            self.card_persons.update_value(str(stats["total_persons"]))
            self.card_today.update_value(str(stats["today_entries"]))
            self.card_collection.update_value(format_currency(stats["today_collection"]))
            self.card_monthly.update_value(format_currency(stats["monthly_collection"]))
            self.card_expenses.update_value(format_currency(stats["monthly_expenses"]))
            self.card_total_reports.update_value(str(stats["total_reports"]))
            
            # Refresh Daily Cash Flow
            date_str = self.date_entry.get().strip()
            # Validate basic format
            try:
                datetime.strptime(date_str, DATE_FORMAT)
            except ValueError:
                date_str = datetime.now().strftime(DATE_FORMAT) # fallback safely
                
            cf_data = database.get_daily_cash_flow(date_str)
            
            self.cf_labels["Opening Balance"].configure(text=format_currency(cf_data["OpeningBalance"]))
            self.cf_labels["Total Income"].configure(text=format_currency(cf_data["TotalIncome"]))
            self.cf_labels["Total Expense"].configure(text=format_currency(cf_data["TotalExpense"]))
            self.cf_labels["Closing Balance"].configure(text=format_currency(cf_data["ClosingBalance"]))
            
            self.transactions_table.clear()
            
            if not cf_data["transactions"]:
                # Insert empty state
                self.transactions_table.insert_row(["-", "No transactions found for this date", "-", "-", "-", "-", "-"])
            else:
                for t in cf_data["transactions"]:
                    self.transactions_table.insert_row([
                        t.get("ReportID", ""),
                        t.get("PersonName", ""),
                        format_currency(t.get("OpeningBalance", 0)),
                        format_currency(t.get("TotalCollection", 0)), # Income
                        format_currency(t.get("Expenses", 0)),
                        format_currency(t.get("ClosingBalance", 0)),
                        t.get("Status", "").title()
                    ])

        except Exception as e:
            print(f"Dashboard refresh error: {e}")
