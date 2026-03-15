"""
Utility Functions
Daily Cash Report System
"""

from config import CURRENCY_SYMBOL
from datetime import datetime


def format_currency(amount):
    """Format amount as Indian Rupee currency."""
    if amount is None:
        amount = 0
    try:
        amount = float(amount)
    except (ValueError, TypeError):
        amount = 0

    if amount < 0:
        return f"-{CURRENCY_SYMBOL}{abs(amount):,.2f}"
    return f"{CURRENCY_SYMBOL}{amount:,.2f}"


def format_indian_number(number):
    """Format number in Indian numbering system (lakhs, crores)."""
    if number is None:
        return "0"
    try:
        number = float(number)
    except (ValueError, TypeError):
        return "0"

    s = f"{number:,.2f}"
    return s


def validate_numeric(value):
    """Validate that a value is numeric."""
    if value == "" or value is None:
        return True, 0
    try:
        num = float(value)
        if num < 0:
            return False, 0
        return True, num
    except ValueError:
        return False, 0


def validate_integer(value):
    """Validate that a value is a non-negative integer."""
    if value == "" or value is None:
        return True, 0
    try:
        num = int(value)
        if num < 0:
            return False, 0
        return True, num
    except ValueError:
        return False, 0


def format_date_display(date_str):
    """Convert YYYY-MM-DD to DD-MM-YYYY for display."""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%d-%m-%Y")
    except (ValueError, TypeError):
        return date_str


def format_date_db(date_str):
    """Convert DD-MM-YYYY to YYYY-MM-DD for database."""
    try:
        dt = datetime.strptime(date_str, "%d-%m-%Y")
        return dt.strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return date_str


def calculate_total_cash(denominations):
    """Calculate total cash from denomination counts.
    
    Args:
        denominations: dict with keys like den_500, den_200, etc.
    
    Returns:
        float: Total cash amount
    """
    mapping = {
        "den_500": 500, "den_200": 200, "den_100": 100,
        "den_50": 50, "den_20": 20, "den_10": 10,
        "coin_10": 10, "coin_5": 5, "coin_2": 2, "coin_1": 1
    }

    total = 0
    for key, value in mapping.items():
        count = denominations.get(key, 0)
        try:
            count = int(count)
        except (ValueError, TypeError):
            count = 0
        total += value * count

    return float(total)


def get_month_year_options():
    """Get list of month-year options for dropdowns."""
    months = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ]
    current_year = datetime.now().year
    years = list(range(current_year - 5, current_year + 2))
    return months, years
