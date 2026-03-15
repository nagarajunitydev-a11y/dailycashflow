"""
Settings Screen - Password Change, Backup, Sample Data
Daily Cash Report System
"""

import customtkinter as ctk
import os
from config import COLORS, BACKUP_DIR, APP_NAME, APP_VERSION
from ui_components import (
    StyledEntry, StyledButton, StyledLabel, GradientFrame,
    DataTable, ToastNotification, ConfirmDialog
)
import database


class SettingsScreen(ctk.CTkFrame):
    """Settings screen with password change, backup/restore, and sample data."""

    def __init__(self, master, current_user=None, app_ref=None):
        super().__init__(master, fg_color="transparent")
        self.current_user = current_user
        self.app_ref = app_ref
        self._build_ui()
        self._refresh_backups()

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 16))

        StyledLabel(header, text="Settings", style="title").pack(side="left")
        StyledLabel(
            header, text="Application settings and maintenance",
            style="subtitle"
        ).pack(side="left", padx=(16, 0), pady=(6, 0))

        # Scrollable content
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=COLORS["bg_light"],
            scrollbar_button_hover_color=COLORS["primary"]
        )
        scroll.pack(fill="both", expand=True, padx=4)

        # === CHANGE PASSWORD ===
        pass_card = GradientFrame(scroll)
        pass_card.pack(fill="x", pady=(0, 12))

        pass_inner = ctk.CTkFrame(pass_card, fg_color="transparent")
        pass_inner.pack(fill="x", padx=20, pady=16)

        StyledLabel(pass_inner, text="🔒 Change Password", style="heading").pack(anchor="w", pady=(0, 16))

        # Current password
        ctk.CTkLabel(
            pass_inner, text="Current Password",
            font=("Inter", 11, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.current_pass = StyledEntry(pass_inner, placeholder="Enter current password", width=300)
        self.current_pass.configure(show="●")
        self.current_pass.pack(anchor="w", pady=(0, 12))

        # New password
        ctk.CTkLabel(
            pass_inner, text="New Password",
            font=("Inter", 11, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.new_pass = StyledEntry(pass_inner, placeholder="Enter new password", width=300)
        self.new_pass.configure(show="●")
        self.new_pass.pack(anchor="w", pady=(0, 12))

        # Confirm password
        ctk.CTkLabel(
            pass_inner, text="Confirm New Password",
            font=("Inter", 11, "bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.confirm_pass = StyledEntry(pass_inner, placeholder="Confirm new password", width=300)
        self.confirm_pass.configure(show="●")
        self.confirm_pass.pack(anchor="w", pady=(0, 16))

        StyledButton(
            pass_inner, text="Change Password",
            variant="primary", width=180,
            icon="🔑", command=self._change_password
        ).pack(anchor="w")

        # === BACKUP & RESTORE ===
        backup_card = GradientFrame(scroll)
        backup_card.pack(fill="x", pady=(0, 12))

        backup_inner = ctk.CTkFrame(backup_card, fg_color="transparent")
        backup_inner.pack(fill="x", padx=20, pady=16)

        StyledLabel(backup_inner, text="💾 Backup & Restore", style="heading").pack(anchor="w", pady=(0, 12))

        # Backup buttons
        btn_row = ctk.CTkFrame(backup_inner, fg_color="transparent")
        btn_row.pack(fill="x", pady=(0, 12))

        StyledButton(
            btn_row, text="Create Backup",
            variant="primary", width=150,
            icon="💾", command=self._create_backup
        ).pack(side="left", padx=(0, 8))

        StyledButton(
            btn_row, text="Open Backup Folder",
            variant="outline", width=160,
            icon="📂", command=self._open_backup_folder
        ).pack(side="left", padx=(0, 8))

        StyledButton(
            btn_row, text="Refresh List",
            variant="outline", width=120,
            icon="↻", command=self._refresh_backups
        ).pack(side="left")

        # Backup list
        self.backup_table = DataTable(
            backup_inner,
            columns=["Filename", "Size (KB)", "Date"],
            column_widths=[300, 80, 180]
        )
        self.backup_table.pack(fill="x", pady=(0, 12))

        # Restore button
        StyledButton(
            backup_inner, text="Restore Selected Backup",
            variant="danger", width=200,
            icon="⚠️", command=self._restore_backup
        ).pack(anchor="w")

        # === SAMPLE DATA ===
        sample_card = GradientFrame(scroll)
        sample_card.pack(fill="x", pady=(0, 12))

        sample_inner = ctk.CTkFrame(sample_card, fg_color="transparent")
        sample_inner.pack(fill="x", padx=20, pady=16)

        StyledLabel(sample_inner, text="📊 Sample Data", style="heading").pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(
            sample_inner,
            text="Insert sample persons and daily reports for demonstration purposes.\n"
                 "This will only work if no persons exist in the database.",
            font=("Inter", 11),
            text_color=COLORS["text_muted"],
            wraplength=500,
            justify="left"
        ).pack(anchor="w", pady=(0, 12))

        StyledButton(
            sample_inner, text="Insert Sample Data",
            variant="secondary", width=180,
            icon="📋", command=self._insert_sample_data
        ).pack(anchor="w")

        # === APP INFO ===
        info_card = GradientFrame(scroll)
        info_card.pack(fill="x", pady=(0, 12))

        info_inner = ctk.CTkFrame(info_card, fg_color="transparent")
        info_inner.pack(fill="x", padx=20, pady=16)

        StyledLabel(info_inner, text="ℹ️ About", style="heading").pack(anchor="w", pady=(0, 12))

        info_items = [
            ("Application", APP_NAME),
            ("Version", APP_VERSION),
            ("Platform", "Windows Desktop"),
            ("Database", "SQLite (local)"),
            ("Language", "Python"),
            ("UI Framework", "CustomTkinter"),
        ]

        for label, value in info_items:
            row = ctk.CTkFrame(info_inner, fg_color="transparent")
            row.pack(fill="x", pady=2)

            ctk.CTkLabel(
                row, text=f"{label}:",
                font=("Inter", 11, "bold"),
                text_color=COLORS["text_secondary"],
                width=120, anchor="w"
            ).pack(side="left")

            ctk.CTkLabel(
                row, text=value,
                font=("Inter", 11),
                text_color=COLORS["text_primary"]
            ).pack(side="left")

    def _change_password(self):
        """Handle password change."""
        current = self.current_pass.get().strip()
        new = self.new_pass.get().strip()
        confirm = self.confirm_pass.get().strip()

        if not current or not new or not confirm:
            ToastNotification(self, title="Error", message="All fields are required.", msg_type="warning")
            return

        if new != confirm:
            ToastNotification(self, title="Error", message="New passwords do not match.", msg_type="warning")
            return

        if len(new) < 4:
            ToastNotification(self, title="Error", message="Password must be at least 4 characters.", msg_type="warning")
            return

        username = self.current_user.get("Username", "admin") if self.current_user else "admin"
        success, msg = database.change_password(username, current, new)

        msg_type = "success" if success else "error"
        ToastNotification(self, title="Change Password", message=msg, msg_type=msg_type)

        if success:
            self.current_pass.delete(0, "end")
            self.new_pass.delete(0, "end")
            self.confirm_pass.delete(0, "end")

    def _create_backup(self):
        """Create a database backup."""
        success, msg = database.backup_database()
        msg_type = "success" if success else "error"
        ToastNotification(self, title="Backup", message=msg, msg_type=msg_type)

        if success:
            self._refresh_backups()

    def _refresh_backups(self):
        """Refresh backup list."""
        self.backup_table.clear()
        backups = database.get_backup_list()

        for b in backups:
            self.backup_table.insert_row([
                b["filename"],
                f"{b['size_kb']:.1f}",
                b["date"]
            ])

    def _restore_backup(self):
        """Restore database from selected backup."""
        selected = self.backup_table.get_selected()
        if not selected:
            ToastNotification(self, title="Error", message="Please select a backup to restore.", msg_type="warning")
            return

        dialog = ConfirmDialog(
            self,
            title="Restore Backup",
            message="This will replace the current database with the selected backup. "
                    "Make sure to create a backup first. Continue?",
            confirm_text="Restore",
            cancel_text="Cancel"
        )
        if not dialog.result:
            return

        filename = selected["values"][0]
        backup_path = os.path.join(BACKUP_DIR, filename)
        success, msg = database.restore_database(backup_path)
        msg_type = "success" if success else "error"
        ToastNotification(self, title="Restore", message=msg, msg_type=msg_type)

    def _open_backup_folder(self):
        """Open the backup folder in file explorer."""
        try:
            os.startfile(BACKUP_DIR)
        except Exception:
            ToastNotification(
                self, title="Error",
                message=f"Could not open folder: {BACKUP_DIR}",
                msg_type="error"
            )

    def _insert_sample_data(self):
        """Insert sample data."""
        dialog = ConfirmDialog(
            self,
            title="Insert Sample Data",
            message="This will insert sample persons and reports. Continue?",
            confirm_text="Insert",
            cancel_text="Cancel"
        )
        if not dialog.result:
            return

        success, msg = database.insert_sample_data()
        msg_type = "success" if success else "warning"
        ToastNotification(self, title="Sample Data", message=msg, msg_type=msg_type)

        if success and self.app_ref:
            self.app_ref.refresh_dashboard()

