"""
Persons Management Screen
Daily Cash Report System
"""

import customtkinter as ctk
from config import COLORS
from ui_components import (
    StyledEntry, StyledButton, StyledLabel, GradientFrame,
    DataTable, ToastNotification, ConfirmDialog
)
import database


class PersonsScreen(ctk.CTkFrame):
    """Screen for managing persons (Add, Edit, Delete)."""

    def __init__(self, master, app_ref=None):
        super().__init__(master, fg_color="transparent")
        self.app_ref = app_ref
        self.selected_person_id = None
        self._build_ui()
        self._refresh_table()

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 16))

        StyledLabel(header, text="Manage Persons", style="title").pack(side="left")
        StyledLabel(
            header, text="Add, edit, or remove persons",
            style="subtitle"
        ).pack(side="left", padx=(16, 0), pady=(6, 0))

        # Main content layout
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=4)
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        # Left: Add/Edit form
        form_card = GradientFrame(content)
        form_card.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        form_inner = ctk.CTkFrame(form_card, fg_color="transparent")
        form_inner.pack(fill="both", expand=True, padx=20, pady=20)

        StyledLabel(form_inner, text="👤 Person Details", style="heading").pack(anchor="w", pady=(0, 16))

        # Name field
        ctk.CTkLabel(
            form_inner, text="Person Name *",
            font=("Inter", 11, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.name_entry = StyledEntry(form_inner, placeholder="Enter person name", width=280)
        self.name_entry.pack(fill="x", pady=(0, 16))

        # Buttons
        btn_frame = ctk.CTkFrame(form_inner, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 16))

        StyledButton(
            btn_frame, text="Add Person",
            variant="primary", width=140,
            icon="➕", command=self._add_person
        ).pack(fill="x", pady=(0, 8))

        StyledButton(
            btn_frame, text="Update Person",
            variant="secondary", width=140,
            icon="✏️", command=self._update_person
        ).pack(fill="x", pady=(0, 8))

        StyledButton(
            btn_frame, text="Deactivate",
            variant="danger", width=140,
            icon="🚫", command=self._deactivate_person
        ).pack(fill="x", pady=(0, 8))

        StyledButton(
            btn_frame, text="Delete Permanently",
            variant="outline", width=140,
            icon="🗑", command=self._delete_person
        ).pack(fill="x", pady=(0, 8))

        # Info
        info_frame = ctk.CTkFrame(
            form_inner,
            fg_color=COLORS["bg_dark"],
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"]
        )
        info_frame.pack(fill="x", pady=(8, 0))

        ctk.CTkLabel(
            info_frame,
            text="ℹ️ Click on a person in the table\nto select and edit them.",
            font=("Inter", 10),
            text_color=COLORS["text_muted"],
            wraplength=200,
            justify="left"
        ).pack(padx=12, pady=12)

        # Selected person indicator
        self.selected_label = ctk.CTkLabel(
            form_inner,
            text="No person selected",
            font=("Inter", 11),
            text_color=COLORS["text_muted"]
        )
        self.selected_label.pack(anchor="w", pady=(12, 0))

        # Right: Persons table
        table_card = GradientFrame(content)
        table_card.grid(row=0, column=1, padx=(8, 0), sticky="nsew")

        table_inner = ctk.CTkFrame(table_card, fg_color="transparent")
        table_inner.pack(fill="both", expand=True, padx=16, pady=16)

        table_header = ctk.CTkFrame(table_inner, fg_color="transparent")
        table_header.pack(fill="x", pady=(0, 12))

        StyledLabel(table_header, text="📋 Persons List", style="heading").pack(side="left")

        # Show inactive toggle
        self.show_inactive_var = ctk.BooleanVar(value=False)
        show_cb = ctk.CTkCheckBox(
            table_header, text="Show inactive",
            variable=self.show_inactive_var,
            command=self._refresh_table,
            font=("Inter", 11),
            text_color=COLORS["text_muted"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            border_color=COLORS["border"],
            checkmark_color="white",
            height=24
        )
        show_cb.pack(side="right")

        StyledButton(
            table_header, text="Refresh",
            variant="outline", width=80,
            icon="↻",
            command=self._refresh_table
        ).pack(side="right", padx=(0, 8))

        # Data table
        self.table = DataTable(
            table_inner,
            columns=["ID", "Name", "Status", "Created At"],
            column_widths=[50, 200, 80, 150]
        )
        self.table.pack(fill="both", expand=True)
        self.table.bind_select(self._on_select)

    def _refresh_table(self):
        """Refresh persons table."""
        self.table.clear()
        active_only = not self.show_inactive_var.get()
        persons = database.get_all_persons(active_only=active_only)

        for p in persons:
            status = "Active" if p.get("IsActive", 1) else "Inactive"
            self.table.insert_row([
                p["PersonID"],
                p["PersonName"],
                status,
                p.get("CreatedAt", "N/A")
            ])

    def _on_select(self, event):
        """Handle table row selection."""
        selected = self.table.get_selected()
        if selected:
            values = selected["values"]
            self.selected_person_id = values[0]
            self.name_entry.delete(0, "end")
            self.name_entry.insert(0, values[1])
            self.selected_label.configure(
                text=f"Selected: {values[1]} (ID: {values[0]})",
                text_color=COLORS["primary"]
            )

    def _add_person(self):
        """Add a new person."""
        name = self.name_entry.get().strip()
        if not name:
            ToastNotification(self, title="Error", message="Please enter a person name.", msg_type="warning")
            return

        success, msg = database.add_person(name)
        msg_type = "success" if success else "error"
        ToastNotification(self, title="Add Person", message=msg, msg_type=msg_type)

        if success:
            self.name_entry.delete(0, "end")
            self._refresh_table()
            self.selected_person_id = None
            self.selected_label.configure(text="No person selected", text_color=COLORS["text_muted"])

    def _update_person(self):
        """Update selected person."""
        if not self.selected_person_id:
            ToastNotification(self, title="Error", message="Please select a person to update.", msg_type="warning")
            return

        name = self.name_entry.get().strip()
        if not name:
            ToastNotification(self, title="Error", message="Please enter a person name.", msg_type="warning")
            return

        success, msg = database.update_person(self.selected_person_id, name)
        msg_type = "success" if success else "error"
        ToastNotification(self, title="Update Person", message=msg, msg_type=msg_type)

        if success:
            self._refresh_table()

    def _deactivate_person(self):
        """Deactivate selected person."""
        if not self.selected_person_id:
            ToastNotification(self, title="Error", message="Please select a person.", msg_type="warning")
            return

        dialog = ConfirmDialog(
            self,
            title="Deactivate Person",
            message="Are you sure you want to deactivate this person? They will be hidden from dropdowns.",
            confirm_text="Deactivate",
            cancel_text="Cancel"
        )
        if not dialog.result:
            return

        success, msg = database.delete_person(self.selected_person_id)
        msg_type = "success" if success else "error"
        ToastNotification(self, title="Deactivate Person", message=msg, msg_type=msg_type)

        if success:
            self._refresh_table()
            self.selected_person_id = None
            self.name_entry.delete(0, "end")
            self.selected_label.configure(text="No person selected", text_color=COLORS["text_muted"])

    def _delete_person(self):
        """Permanently delete selected person."""
        if not self.selected_person_id:
            ToastNotification(self, title="Error", message="Please select a person.", msg_type="warning")
            return

        dialog = ConfirmDialog(
            self,
            title="Delete Person",
            message="This will permanently delete the person. This cannot be undone. Are you sure?",
            confirm_text="Delete Forever",
            cancel_text="Cancel"
        )
        if not dialog.result:
            return

        success, msg = database.hard_delete_person(self.selected_person_id)
        msg_type = "success" if success else "error"
        ToastNotification(self, title="Delete Person", message=msg, msg_type=msg_type)

        if success:
            self._refresh_table()
            self.selected_person_id = None
            self.name_entry.delete(0, "end")
            self.selected_label.configure(text="No person selected", text_color=COLORS["text_muted"])

