"""
Main Application - Daily Cash Report System
Entry point for the application.

A comprehensive daily cash report management system
designed for small businesses in India.

Author: Daily Cash Report System
Version: 1.0.0
"""

import customtkinter as ctk
import sys
import os

# Resolve base directory for both normal and frozen (PyInstaller) mode
if getattr(sys, 'frozen', False):
    # Running as compiled .exe
    _APP_DIR = os.path.dirname(sys.executable)
    # PyInstaller extracts bundled files to sys._MEIPASS
    _BUNDLE_DIR = getattr(sys, '_MEIPASS', _APP_DIR)
else:
    _APP_DIR = os.path.dirname(os.path.abspath(__file__))
    _BUNDLE_DIR = _APP_DIR

# Add the bundle directory to path so Python can find our modules
if _BUNDLE_DIR not in sys.path:
    sys.path.insert(0, _BUNDLE_DIR)
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from config import (
    COLORS, APP_NAME, APP_VERSION,
    WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT, SIDEBAR_WIDTH
)
from ui_components import SidebarButton, StyledLabel
import database

# Import screens
from login_screen import LoginScreen
from dashboard_screen import DashboardScreen
from entry_screen import DailyEntryScreen
from persons_screen import PersonsScreen
from reports_screen import ReportsScreen
from settings_screen import SettingsScreen
import scheduler


class DailyCashReportApp:
    """Main application class."""

    def __init__(self):
        # Initialize database
        database.initialize_database()

        # Start background tasks
        scheduler.start_scheduler()

        # Configure CustomTkinter
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        # Create main window
        self.root = ctk.CTk()
        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        self.root.geometry(f"{WINDOW_MIN_WIDTH}x{WINDOW_MIN_HEIGHT}")
        self.root.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.root.configure(fg_color=COLORS["bg_dark"])

        # Try to set icon
        try:
            icon_path = os.path.join(_APP_DIR, "assets", "icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception:
            pass

        # Center window on screen
        self.root.update_idletasks()
        width = WINDOW_MIN_WIDTH
        height = WINDOW_MIN_HEIGHT
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

        # State
        self.current_user = None
        self.current_screen = None
        self.sidebar_buttons = {}
        self.screens = {}

        # Show login screen
        self._show_login()

    def _show_login(self):
        """Display the login screen."""
        # Clear everything
        for widget in self.root.winfo_children():
            widget.destroy()

        self.login_screen = LoginScreen(self.root, on_login_success=self._on_login_success)
        self.login_screen.pack(fill="both", expand=True)

    def _on_login_success(self, user):
        """Handle successful login."""
        self.current_user = user
        self._build_main_layout()

    def _build_main_layout(self):
        """Build the main application layout with sidebar navigation."""
        # Clear login screen
        for widget in self.root.winfo_children():
            widget.destroy()

        # Main container
        self.main_container = ctk.CTkFrame(self.root, fg_color=COLORS["bg_dark"])
        self.main_container.pack(fill="both", expand=True)

        # === SIDEBAR ===
        self.sidebar = ctk.CTkFrame(
            self.main_container,
            width=SIDEBAR_WIDTH,
            fg_color=COLORS["sidebar_bg"],
            corner_radius=0,
            border_width=1,
            border_color=COLORS["border"]
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Sidebar header
        sidebar_header = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        sidebar_header.pack(fill="x", padx=16, pady=(20, 24))

        # Logo
        logo_frame = ctk.CTkFrame(
            sidebar_header, width=40, height=40,
            corner_radius=10,
            fg_color=COLORS["primary"]
        )
        logo_frame.pack(side="left")
        logo_frame.pack_propagate(False)

        ctk.CTkLabel(
            logo_frame, text="💰",
            font=("Segoe UI Emoji", 18),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")

        # App title
        title_frame = ctk.CTkFrame(sidebar_header, fg_color="transparent")
        title_frame.pack(side="left", padx=(12, 0))

        ctk.CTkLabel(
            title_frame, text="Daily Cash",
            font=("Inter", 14, "bold"),
            text_color=COLORS["text_primary"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame, text="Report System",
            font=("Inter", 10),
            text_color=COLORS["text_muted"]
        ).pack(anchor="w")

        # Separator
        sep = ctk.CTkFrame(self.sidebar, height=1, fg_color=COLORS["border"])
        sep.pack(fill="x", padx=16, pady=(0, 16))

        # Navigation section label
        ctk.CTkLabel(
            self.sidebar, text="  NAVIGATION",
            font=("Inter", 9, "bold"),
            text_color=COLORS["text_muted"],
            anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 8))

        # Navigation buttons
        nav_items = [
            ("dashboard", "Dashboard", "🏠"),
            ("daily_entry", "Daily Entry", "📝"),
            ("persons", "Manage Persons", "👥"),
            ("reports", "Reports", "📊"),
            ("settings", "Settings", "⚙️"),
        ]

        for key, label, icon in nav_items:
            btn = SidebarButton(
                self.sidebar, text=label, icon=icon,
                is_active=(key == "dashboard"),
                command=lambda k=key: self._navigate(k)
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.sidebar_buttons[key] = btn

        # Spacer
        spacer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        # User info at bottom
        user_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color=COLORS["bg_medium"],
            corner_radius=8
        )
        user_frame.pack(fill="x", padx=12, pady=(0, 12))

        user_inner = ctk.CTkFrame(user_frame, fg_color="transparent")
        user_inner.pack(fill="x", padx=12, pady=10)

        # User avatar
        avatar = ctk.CTkFrame(
            user_inner, width=32, height=32,
            corner_radius=16,
            fg_color=COLORS["primary"]
        )
        avatar.pack(side="left")
        avatar.pack_propagate(False)

        username = self.current_user.get("Username", "Admin") if self.current_user else "Admin"
        ctk.CTkLabel(
            avatar, text=username[0].upper(),
            font=("Inter", 14, "bold"),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")

        user_info = ctk.CTkFrame(user_inner, fg_color="transparent")
        user_info.pack(side="left", padx=(8, 0), fill="x", expand=True)

        ctk.CTkLabel(
            user_info, text=username.title(),
            font=("Inter", 11, "bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            user_info, text="Administrator",
            font=("Inter", 9),
            text_color=COLORS["text_muted"],
            anchor="w"
        ).pack(fill="x")

        # Logout button
        logout_btn = ctk.CTkButton(
            self.sidebar, text="  🚪  Logout",
            fg_color="transparent",
            hover_color=COLORS["danger"],
            text_color=COLORS["text_muted"],
            font=("Inter", 12),
            anchor="w",
            height=36,
            corner_radius=8,
            command=self._logout
        )
        logout_btn.pack(fill="x", padx=12, pady=(0, 16))

        # === CONTENT AREA ===
        self.content_area = ctk.CTkFrame(
            self.main_container,
            fg_color=COLORS["bg_dark"],
            corner_radius=0
        )
        self.content_area.pack(side="left", fill="both", expand=True, padx=0, pady=0)

        # Content inner with padding
        self.content_inner = ctk.CTkFrame(self.content_area, fg_color="transparent")
        self.content_inner.pack(fill="both", expand=True, padx=24, pady=20)

        # Navigate to dashboard
        self._navigate("dashboard")

    def _navigate(self, screen_key):
        """Navigate to a screen."""
        # Update sidebar buttons
        for key, btn in self.sidebar_buttons.items():
            btn.set_active(key == screen_key)

        # Clear current content
        for widget in self.content_inner.winfo_children():
            widget.destroy()

        # Create and show the requested screen
        if screen_key == "dashboard":
            screen = DashboardScreen(self.content_inner, app_ref=self)
        elif screen_key == "daily_entry":
            screen = DailyEntryScreen(self.content_inner, app_ref=self)
        elif screen_key == "persons":
            screen = PersonsScreen(self.content_inner, app_ref=self)
        elif screen_key == "reports":
            screen = ReportsScreen(self.content_inner, app_ref=self)
        elif screen_key == "settings":
            screen = SettingsScreen(
                self.content_inner,
                current_user=self.current_user,
                app_ref=self
            )
        else:
            return

        screen.pack(fill="both", expand=True)
        self.current_screen = screen
        self.screens[screen_key] = screen

    def refresh_dashboard(self):
        """Refresh dashboard if it's the current screen."""
        if isinstance(self.current_screen, DashboardScreen):
            self.current_screen.refresh_data()

    def _logout(self):
        """Logout and return to login screen."""
        from ui_components import ConfirmDialog
        dialog = ConfirmDialog(
            self.root,
            title="Logout",
            message="Are you sure you want to logout?",
            confirm_text="Logout",
            cancel_text="Cancel"
        )
        if dialog.result:
            self.current_user = None
            self.screens = {}
            self._show_login()

    def run(self):
        """Run the application."""
        self.root.mainloop()


def main():
    """Application entry point."""
    app = DailyCashReportApp()
    app.run()


if __name__ == "__main__":
    main()
