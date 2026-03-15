"""
Application Configuration and Constants
Daily Cash Report System
"""

import os
import sys

# Application Info
APP_NAME = "Daily Cash Report"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Daily Cash Report System"
APP_DESCRIPTION = "Daily Cash Report Management System for Small Businesses in India"

# Paths
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, "data", "daily_cash_report.db")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
EXPORT_DIR = os.path.join(BASE_DIR, "exports")
ICON_DIR = os.path.join(BASE_DIR, "assets", "icons")

# Ensure directories exist
for d in [os.path.dirname(DB_PATH), BACKUP_DIR, EXPORT_DIR, ICON_DIR]:
    os.makedirs(d, exist_ok=True)

# UI Colors - Modern Dark Theme
COLORS = {
    "primary": "#6366F1",        # Indigo
    "primary_hover": "#818CF8",  # Lighter indigo
    "primary_dark": "#4F46E5",   # Darker indigo
    "secondary": "#10B981",      # Emerald green
    "secondary_hover": "#34D399",
    "accent": "#F59E0B",         # Amber
    "danger": "#EF4444",         # Red
    "danger_hover": "#F87171",
    "warning": "#F59E0B",        # Amber
    "success": "#10B981",        # Green
    "bg_dark": "#0F172A",        # Slate 900
    "bg_medium": "#1E293B",      # Slate 800
    "bg_light": "#334155",       # Slate 700
    "bg_card": "#1E293B",        # Card background
    "sidebar_bg": "#0F172A",     # Sidebar background
    "sidebar_hover": "#1E293B",  # Sidebar hover
    "text_primary": "#F8FAFC",   # White text
    "text_secondary": "#94A3B8", # Gray text
    "text_muted": "#64748B",     # Muted text
    "border": "#334155",         # Border color
    "input_bg": "#0F172A",       # Input background
    "table_header": "#1E293B",   # Table header
    "table_row_alt": "#162032",  # Alternate row
    "table_selected": "#312E81", # Selected row
    "shadow": "#000000",
}

# Currency
CURRENCY_SYMBOL = "₹"

# Denominations
DENOMINATIONS = [
    {"label": "₹500 Notes", "value": 500, "type": "note", "key": "den_500"},
    {"label": "₹200 Notes", "value": 200, "type": "note", "key": "den_200"},
    {"label": "₹100 Notes", "value": 100, "type": "note", "key": "den_100"},
    {"label": "₹50 Notes",  "value": 50,  "type": "note", "key": "den_50"},
    {"label": "₹20 Notes",  "value": 20,  "type": "note", "key": "den_20"},
    {"label": "₹10 Notes",  "value": 10,  "type": "note", "key": "den_10"},
    {"label": "₹10 Coins",  "value": 10,  "type": "coin", "key": "coin_10"},
    {"label": "₹5 Coins",   "value": 5,   "type": "coin", "key": "coin_5"},
    {"label": "₹2 Coins",   "value": 2,   "type": "coin", "key": "coin_2"},
    {"label": "₹1 Coins",   "value": 1,   "type": "coin", "key": "coin_1"},
]

# Window Settings
WINDOW_MIN_WIDTH = 1280
WINDOW_MIN_HEIGHT = 720
SIDEBAR_WIDTH = 250

# Default admin credentials
DEFAULT_ADMIN_USER = "admin"
DEFAULT_ADMIN_PASS = "admin123"

# Date format
DATE_FORMAT = "%Y-%m-%d"
DATE_DISPLAY_FORMAT = "%d-%m-%Y"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"

# Email Configuration
EMAIL_CONFIG = {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "trackgologistix@gmail.com",        # Recommend storing in .env for production
    "sender_password": "anjw xzeu imkb vtwd",        # Recommend storing in .env for production
    "recipient_email": "nagarajunitydev@gmail.com" # Target address
}
