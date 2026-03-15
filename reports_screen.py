"""
Reports Screen
Daily Cash Report System
"""

import customtkinter as ctk
from datetime import datetime, timedelta
import calendar
import os
from config import COLORS, DATE_FORMAT
from ui_components import (
    StyledEntry, StyledButton, StyledLabel, GradientFrame,
    DataTable, ToastNotification
)
from utils import format_currency
import database


class ReportsScreen(ctk.CTkFrame):
    """Reports screen with filtering, viewing, and export capabilities."""

    def __init__(self, master, app_ref=None):
        super().__init__(master, fg_color="transparent")
        self.app_ref = app_ref
        self.current_reports = []
        self._build_ui()

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 16))

        StyledLabel(header, text="Reports", style="title").pack(side="left")
        StyledLabel(
            header, text="View, filter, and export reports",
            style="subtitle"
        ).pack(side="left", padx=(16, 0), pady=(6, 0))

        # Tab selector
        tab_frame = ctk.CTkFrame(self, fg_color="transparent")
        tab_frame.pack(fill="x", padx=4, pady=(0, 12))

        self.tab_var = ctk.StringVar(value="daily")

        self.daily_tab = ctk.CTkButton(
            tab_frame, text="📋 Daily Reports",
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            font=("Inter", 12, "bold"), height=36, corner_radius=8,
            command=lambda: self._switch_tab("daily")
        )
        self.daily_tab.pack(side="left", padx=(0, 4))

        self.monthly_tab = ctk.CTkButton(
            tab_frame, text="📊 Monthly Summary",
            fg_color=COLORS["bg_light"], hover_color=COLORS["primary_hover"],
            font=("Inter", 12), height=36, corner_radius=8,
            command=lambda: self._switch_tab("monthly")
        )
        self.monthly_tab.pack(side="left", padx=4)

        # Main content
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=4)

        # Build both views
        self._build_daily_view()
        self._build_monthly_view()

        # Show daily by default
        self._switch_tab("daily")

    def _build_daily_view(self):
        """Build the daily reports view."""
        self.daily_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")

        # Filters card
        filter_card = GradientFrame(self.daily_frame)
        filter_card.pack(fill="x", pady=(0, 12))

        filter_inner = ctk.CTkFrame(filter_card, fg_color="transparent")
        filter_inner.pack(fill="x", padx=20, pady=16)

        StyledLabel(filter_inner, text="🔍 Filters", style="heading").pack(anchor="w", pady=(0, 12))

        filter_row = ctk.CTkFrame(filter_inner, fg_color="transparent")
        filter_row.pack(fill="x")

        # Date selector
        date_frame = ctk.CTkFrame(filter_row, fg_color="transparent")
        date_frame.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(
            date_frame, text="Select Date",
            font=("Inter", 10, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w")

        date_inner = ctk.CTkFrame(date_frame, fg_color="transparent")
        date_inner.pack(fill="x")

        self.report_date_entry = StyledEntry(date_inner, placeholder="YYYY-MM-DD", width=120)
        self.report_date_entry.pack(side="left", padx=(0, 4))
        self.report_date_entry.insert(0, datetime.now().strftime(DATE_FORMAT))

        from ui_components import DatePickerDialog
        def open_date_picker():
            dialog = DatePickerDialog(self, initial_date=self.report_date_entry.get())
            if dialog.result:
                self.report_date_entry.delete(0, "end")
                self.report_date_entry.insert(0, dialog.result)

        StyledButton(
            date_inner, text="", icon="📅", width=38,
            command=open_date_picker, variant="outline"
        ).pack(side="left")

        # Person filter
        pf_frame = ctk.CTkFrame(filter_row, fg_color="transparent")
        pf_frame.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(
            pf_frame, text="Person",
            font=("Inter", 10, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w")

        persons = database.get_all_persons()
        person_names = ["All Persons"] + [p["PersonName"] for p in persons]
        self._persons_data = {p["PersonName"]: p["PersonID"] for p in persons}

        self.report_person_var = ctk.StringVar(value="All Persons")
        self.report_person_dropdown = ctk.CTkOptionMenu(
            pf_frame,
            variable=self.report_person_var,
            values=person_names,
            width=180, height=38,
            font=("Inter", 11),
            fg_color=COLORS["input_bg"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_medium"],
            dropdown_hover_color=COLORS["primary"],
            dropdown_text_color=COLORS["text_primary"],
            corner_radius=8
        )
        self.report_person_dropdown.pack()

        # Buttons
        btn_frame = ctk.CTkFrame(filter_row, fg_color="transparent")
        btn_frame.pack(side="left", padx=(12, 0), pady=(14, 0))

        StyledButton(
            btn_frame, text="Search",
            variant="primary", width=100,
            icon="🔍", command=self._search_daily
        ).pack(side="left", padx=(0, 8))

        StyledButton(
            btn_frame, text="Export PDF",
            variant="secondary", width=110,
            icon="📄", command=self._export_daily_pdf
        ).pack(side="left", padx=(0, 8))

        StyledButton(
            btn_frame, text="Delete",
            variant="danger", width=90,
            icon="🗑", command=self._delete_report
        ).pack(side="left")

        # Wrapper for table + totals with proper bottom pinning
        daily_content = ctk.CTkFrame(self.daily_frame, fg_color="transparent")
        daily_content.pack(fill="both", expand=True, pady=(0, 4))

        # Grand totals bar (pack to BOTTOM first so it stays pinned)
        self.totals_frame = ctk.CTkFrame(
            daily_content,
            fg_color=COLORS["primary"],
            corner_radius=8
        )
        self.totals_frame.pack(side="bottom", fill="x", pady=(8, 0))

        totals_inner = ctk.CTkFrame(self.totals_frame, fg_color="transparent")
        totals_inner.pack(fill="x", padx=16, pady=10)

        self.totals_labels = {}
        for item in ["Entries", "Total Cash", "GPay", "Collection", "Expenses"]:
            tf = ctk.CTkFrame(totals_inner, fg_color="transparent")
            tf.pack(side="left", expand=True)
            ctk.CTkLabel(tf, text=item, font=("Inter", 9), text_color="#E2E8F0").pack()
            lbl = ctk.CTkLabel(tf, text="0", font=("Inter", 12, "bold"), text_color="white")
            lbl.pack()
            self.totals_labels[item] = lbl

        # Results table (fills remaining space above totals)
        self.daily_table = DataTable(
            daily_content,
            columns=["ID", "Date", "Person", "Opening", "Total Cash", "GPay",
                      "Collection", "Expenses", "Closing", "Status"],
            column_widths=[40, 85, 100, 80, 80, 70, 85, 70, 85, 65]
        )
        self.daily_table.pack(fill="both", expand=True)

    def _build_monthly_view(self):
        """Build the monthly summary view."""
        self.monthly_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")

        # Month/Year selector
        selector_card = GradientFrame(self.monthly_frame)
        selector_card.pack(fill="x", pady=(0, 12))

        selector_inner = ctk.CTkFrame(selector_card, fg_color="transparent")
        selector_inner.pack(fill="x", padx=20, pady=16)

        StyledLabel(selector_inner, text="📊 Monthly Summary", style="heading").pack(anchor="w", pady=(0, 12))

        sel_row = ctk.CTkFrame(selector_inner, fg_color="transparent")
        sel_row.pack(fill="x")

        # Month dropdown
        m_frame = ctk.CTkFrame(sel_row, fg_color="transparent")
        m_frame.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(
            m_frame, text="Month",
            font=("Inter", 10, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w")

        months = [calendar.month_name[i] for i in range(1, 13)]
        self.month_var = ctk.StringVar(value=calendar.month_name[datetime.now().month])
        ctk.CTkOptionMenu(
            m_frame,
            variable=self.month_var,
            values=months,
            width=140, height=38,
            font=("Inter", 11),
            fg_color=COLORS["input_bg"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_medium"],
            dropdown_hover_color=COLORS["primary"],
            dropdown_text_color=COLORS["text_primary"],
            corner_radius=8
        ).pack()

        # Year dropdown
        y_frame = ctk.CTkFrame(sel_row, fg_color="transparent")
        y_frame.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(
            y_frame, text="Year",
            font=("Inter", 10, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w")

        current_year = datetime.now().year
        years = [str(y) for y in range(current_year - 5, current_year + 2)]
        self.year_var = ctk.StringVar(value=str(current_year))
        ctk.CTkOptionMenu(
            y_frame,
            variable=self.year_var,
            values=years,
            width=100, height=38,
            font=("Inter", 11),
            fg_color=COLORS["input_bg"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_medium"],
            dropdown_hover_color=COLORS["primary"],
            dropdown_text_color=COLORS["text_primary"],
            corner_radius=8
        ).pack()

        # Person filter for monthly
        mpf_frame = ctk.CTkFrame(sel_row, fg_color="transparent")
        mpf_frame.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(
            mpf_frame, text="Person",
            font=("Inter", 10, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w")

        persons = database.get_all_persons()
        person_names = ["All Persons"] + [p["PersonName"] for p in persons]

        self.monthly_person_var = ctk.StringVar(value="All Persons")
        ctk.CTkOptionMenu(
            mpf_frame,
            variable=self.monthly_person_var,
            values=person_names,
            width=180, height=38,
            font=("Inter", 11),
            fg_color=COLORS["input_bg"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_medium"],
            dropdown_hover_color=COLORS["primary"],
            dropdown_text_color=COLORS["text_primary"],
            corner_radius=8
        ).pack()

        # Buttons
        mbtn_frame = ctk.CTkFrame(sel_row, fg_color="transparent")
        mbtn_frame.pack(side="left", padx=(12, 0), pady=(14, 0))

        StyledButton(
            mbtn_frame, text="Generate",
            variant="primary", width=100,
            icon="📊", command=self._generate_monthly
        ).pack(side="left", padx=(0, 8))

        StyledButton(
            mbtn_frame, text="Export PDF",
            variant="secondary", width=110,
            icon="📄", command=self._export_monthly_pdf
        ).pack(side="left")

        # Wrapper for table + totals with proper bottom pinning
        monthly_content = ctk.CTkFrame(self.monthly_frame, fg_color="transparent")
        monthly_content.pack(fill="both", expand=True, pady=(0, 4))

        # Monthly grand totals (pack to BOTTOM first so it stays pinned)
        self.monthly_totals_frame = ctk.CTkFrame(
            monthly_content,
            fg_color=COLORS["secondary"],
            corner_radius=8
        )
        self.monthly_totals_frame.pack(side="bottom", fill="x", pady=(8, 0))

        mt_inner = ctk.CTkFrame(self.monthly_totals_frame, fg_color="transparent")
        mt_inner.pack(fill="x", padx=16, pady=10)

        self.monthly_totals_labels = {}
        for item in ["Total Entries", "Total Cash", "Total GPay", "Total Collection", "Total Expenses"]:
            tf = ctk.CTkFrame(mt_inner, fg_color="transparent")
            tf.pack(side="left", expand=True)
            ctk.CTkLabel(tf, text=item, font=("Inter", 9), text_color="#E2E8F0").pack()
            lbl = ctk.CTkLabel(tf, text="0", font=("Inter", 12, "bold"), text_color="white")
            lbl.pack()
            self.monthly_totals_labels[item] = lbl

        # Monthly summary table (fills remaining space above totals)
        self.monthly_table = DataTable(
            monthly_content,
            columns=["Person Name", "Total Cash Collection", "Total GPay Collection", "Grand Total"],
            column_widths=[150, 150, 150, 150]
        )
        self.monthly_table.pack(fill="both", expand=True)

    def _switch_tab(self, tab):
        """Switch between daily and monthly views."""
        self.tab_var.set(tab)

        if tab == "daily":
            self.daily_tab.configure(fg_color=COLORS["primary"], font=("Inter", 12, "bold"))
            self.monthly_tab.configure(fg_color=COLORS["bg_light"], font=("Inter", 12))
            self.monthly_frame.pack_forget()
            self.daily_frame.pack(fill="both", expand=True)
        else:
            self.monthly_tab.configure(fg_color=COLORS["primary"], font=("Inter", 12, "bold"))
            self.daily_tab.configure(fg_color=COLORS["bg_light"], font=("Inter", 12))
            self.daily_frame.pack_forget()
            self.monthly_frame.pack(fill="both", expand=True)

    def _search_daily(self):
        """Search daily reports with filters."""
        selected_date = self.report_date_entry.get().strip()

        if not selected_date:
            ToastNotification(self, title="Error", message="Please select a date.", msg_type="warning")
            return

        person_name = self.report_person_var.get()
        person_id = self._persons_data.get(person_name) if person_name != "All Persons" else None

        self.current_reports = database.get_reports_by_date_range(selected_date, selected_date, person_id)
        self.daily_table.clear()

        for r in self.current_reports:
            self.daily_table.insert_row([
                r.get("ReportID", ""),
                r.get("Date", ""),
                r.get("PersonName", ""),
                format_currency(r.get("OpeningBalance", 0)),
                format_currency(r.get("TotalCash", 0)),
                format_currency(r.get("GPay", 0)),
                format_currency(r.get("TotalCollection", 0)),
                format_currency(r.get("Expenses", 0)),
                format_currency(r.get("ClosingBalance", 0)),
                r.get("Status", "").title()
            ])

        # Update totals
        totals = database.get_grand_totals(selected_date, selected_date, person_id)
        if totals:
            self.totals_labels["Entries"].configure(text=str(totals.get("TotalEntries", 0)))
            self.totals_labels["Total Cash"].configure(text=format_currency(totals.get("GrandTotalCash", 0)))
            self.totals_labels["GPay"].configure(text=format_currency(totals.get("GrandTotalGPay", 0)))
            self.totals_labels["Collection"].configure(text=format_currency(totals.get("GrandTotalCollection", 0)))
            self.totals_labels["Expenses"].configure(text=format_currency(totals.get("GrandTotalExpenses", 0)))

    def _delete_report(self):
        """Delete the selected report."""
        selected = self.daily_table.get_selected()
        if not selected:
            ToastNotification(self, title="Error", message="Please select a report to delete.", msg_type="warning")
            return

        from ui_components import ConfirmDialog
        dialog = ConfirmDialog(
            self,
            title="Delete Report",
            message="Are you sure you want to delete this report? This cannot be undone.",
            confirm_text="Delete",
            cancel_text="Cancel"
        )
        if not dialog.result:
            return

        report_id = selected["values"][0]
        success, msg = database.delete_daily_report(report_id)
        msg_type = "success" if success else "error"
        ToastNotification(self, title="Delete Report", message=msg, msg_type=msg_type)

        if success:
            self._search_daily()
            if self.app_ref:
                self.app_ref.refresh_dashboard()

    def _export_daily_pdf(self):
        """Export daily reports to PDF."""
        if not self.current_reports:
            ToastNotification(self, title="Error", message="No reports to export. Please search first.", msg_type="warning")
            return

        try:
            from pdf_export import export_reports_list_pdf

            selected_date = self.report_date_entry.get().strip()
            filepath = export_reports_list_pdf(
                self.current_reports,
                selected_date=selected_date
            )
            os.startfile(filepath)
            ToastNotification(
                self, title="Export PDF",
                message=f"PDF exported successfully.\n\nFile: {os.path.basename(filepath)}",
                msg_type="success"
            )
        except Exception as e:
            ToastNotification(
                self, title="Export Error",
                message=f"Failed to export PDF: {str(e)}",
                msg_type="error"
            )

    def _generate_monthly(self):
        """Generate monthly summary."""
        month_name = self.month_var.get()
        month = list(calendar.month_name).index(month_name)
        year = int(self.year_var.get())

        person_name = self.monthly_person_var.get()
        person_id = self._persons_data.get(person_name) if person_name != "All Persons" else None

        summary = database.get_monthly_summary(year, month, person_id)
        self.monthly_summary_data = summary

        self.monthly_table.clear()

        for s in summary:
            self.monthly_table.insert_row([
                s.get("PersonName", ""),
                format_currency(s.get("TotalCash", 0)),
                format_currency(s.get("TotalGPay", 0)),
                format_currency(s.get("TotalCollection", 0)),
            ])

        # Update totals
        start_date = f"{year}-{month:02d}-01"
        if month == 12:
            end_date = f"{year + 1}-01-01"
        else:
            end_date = f"{year}-{month + 1:02d}-01"

        totals = database.get_grand_totals(start_date, end_date, person_id)
        if totals:
            self.monthly_totals_labels["Total Entries"].configure(text=str(totals.get("TotalEntries", 0)))
            self.monthly_totals_labels["Total Cash"].configure(text=format_currency(totals.get("GrandTotalCash", 0)))
            self.monthly_totals_labels["Total GPay"].configure(text=format_currency(totals.get("GrandTotalGPay", 0)))
            self.monthly_totals_labels["Total Collection"].configure(
                text=format_currency(totals.get("GrandTotalCollection", 0)))
            self.monthly_totals_labels["Total Expenses"].configure(
                text=format_currency(totals.get("GrandTotalExpenses", 0)))

        self._monthly_totals = totals

    def _export_monthly_pdf(self):
        """Export monthly summary to PDF."""
        if not hasattr(self, 'monthly_summary_data') or not self.monthly_summary_data:
            ToastNotification(
                self, title="Error",
                message="No summary data. Please generate the monthly summary first.",
                msg_type="warning"
            )
            return

        try:
            from pdf_export import export_monthly_summary_pdf

            month_name = self.month_var.get()
            month = list(calendar.month_name).index(month_name)
            year = int(self.year_var.get())

            grand_totals = getattr(self, '_monthly_totals', None)

            filepath = export_monthly_summary_pdf(
                self.monthly_summary_data, year, month, grand_totals
            )
            os.startfile(filepath)
            ToastNotification(
                self, title="Export PDF",
                message=f"Monthly summary PDF exported.\n\nFile: {os.path.basename(filepath)}",
                msg_type="success"
            )
        except Exception as e:
            ToastNotification(
                self, title="Export Error",
                message=f"Failed to export PDF: {str(e)}",
                msg_type="error"
            )

    def refresh_persons(self):
        """Refresh person dropdowns."""
        persons = database.get_all_persons()
        self._persons_data = {p["PersonName"]: p["PersonID"] for p in persons}
        person_names = ["All Persons"] + list(self._persons_data.keys())
        self.report_person_dropdown.configure(values=person_names)

