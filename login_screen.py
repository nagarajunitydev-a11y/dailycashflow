"""
Login Screen
Daily Cash Report System
"""

import customtkinter as ctk
from config import COLORS, APP_NAME, APP_VERSION
from ui_components import StyledEntry, StyledButton, StyledLabel
import database


class LoginScreen(ctk.CTkFrame):
    """Login screen with authentication."""

    def __init__(self, master, on_login_success):
        super().__init__(master, fg_color=COLORS["bg_dark"])
        self.on_login_success = on_login_success
        self._build_ui()

    def _build_ui(self):
        # Center container
        center_frame = ctk.CTkFrame(self, fg_color="transparent")
        center_frame.place(relx=0.5, rely=0.5, anchor="center")

        # Login card
        card = ctk.CTkFrame(
            center_frame,
            fg_color=COLORS["bg_card"],
            corner_radius=16,
            border_width=1,
            border_color=COLORS["border"],
            width=420,
            height=520
        )
        card.pack()
        card.pack_propagate(False)

        # Inner padding
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=36, pady=32)

        # App Icon / Logo area
        icon_frame = ctk.CTkFrame(
            inner, width=64, height=64,
            corner_radius=16,
            fg_color=COLORS["primary"]
        )
        icon_frame.pack(pady=(0, 16))
        icon_frame.pack_propagate(False)

        icon_label = ctk.CTkLabel(
            icon_frame, text="💰",
            font=("Segoe UI Emoji", 28),
            text_color="white"
        )
        icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # App Name
        title = ctk.CTkLabel(
            inner, text=APP_NAME,
            font=("Inter", 22, "bold"),
            text_color=COLORS["text_primary"]
        )
        title.pack(pady=(0, 4))

        subtitle = ctk.CTkLabel(
            inner, text="Sign in to your account",
            font=("Inter", 12),
            text_color=COLORS["text_muted"]
        )
        subtitle.pack(pady=(0, 28))

        # Username field
        user_label = ctk.CTkLabel(
            inner, text="Username",
            font=("Inter", 12, "bold"),
            text_color=COLORS["text_secondary"],
            anchor="w"
        )
        user_label.pack(fill="x", pady=(0, 6))

        self.username_entry = StyledEntry(
            inner, placeholder="Enter your username",
            width=340
        )
        self.username_entry.pack(fill="x", pady=(0, 16))

        # Password field
        pass_label = ctk.CTkLabel(
            inner, text="Password",
            font=("Inter", 12, "bold"),
            text_color=COLORS["text_secondary"],
            anchor="w"
        )
        pass_label.pack(fill="x", pady=(0, 6))

        self.password_entry = StyledEntry(
            inner, placeholder="Enter your password",
            width=340
        )
        self.password_entry.configure(show="●")
        self.password_entry.pack(fill="x", pady=(0, 8))

        # Show password toggle
        self.show_pass_var = ctk.BooleanVar(value=False)
        show_pass_cb = ctk.CTkCheckBox(
            inner, text="Show password",
            variable=self.show_pass_var,
            command=self._toggle_password,
            font=("Inter", 11),
            text_color=COLORS["text_muted"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            border_color=COLORS["border"],
            checkmark_color="white",
            height=24
        )
        show_pass_cb.pack(anchor="w", pady=(0, 24))

        # Error message label
        self.error_label = ctk.CTkLabel(
            inner, text="",
            font=("Inter", 11),
            text_color=COLORS["danger"],
            wraplength=320
        )
        self.error_label.pack(pady=(0, 8))

        # Login button
        login_btn = StyledButton(
            inner, text="Sign In",
            command=self._handle_login,
            variant="primary",
            width=340,
            icon="🔐"
        )
        login_btn.pack(fill="x", pady=(0, 16))

        # Version info
        version_label = ctk.CTkLabel(
            inner, text=f"v{APP_VERSION}",
            font=("Inter", 10),
            text_color=COLORS["text_muted"]
        )
        version_label.pack(side="bottom")

        # Bind Enter key
        self.username_entry.bind("<Return>", lambda e: self.password_entry.focus())
        self.password_entry.bind("<Return>", lambda e: self._handle_login())

        # Focus username
        self.username_entry.focus()

    def _toggle_password(self):
        if self.show_pass_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="●")

    def _handle_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username:
            self.error_label.configure(text="Please enter your username.")
            self.username_entry.focus()
            return

        if not password:
            self.error_label.configure(text="Please enter your password.")
            self.password_entry.focus()
            return

        user = database.authenticate_user(username, password)
        if user:
            self.error_label.configure(text="")
            self.on_login_success(user)
        else:
            self.error_label.configure(text="Invalid username or password. Please try again.")
            self.password_entry.delete(0, "end")
            self.password_entry.focus()
