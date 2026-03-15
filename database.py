"""
Database Module - SQLite Database Operations
Daily Cash Report System
"""

import sqlite3
import hashlib
import os
import shutil
from datetime import datetime, timedelta
from config import DB_PATH, BACKUP_DIR, DEFAULT_ADMIN_USER, DEFAULT_ADMIN_PASS, DATETIME_FORMAT


def get_connection():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password):
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def initialize_database():
    """Create tables and insert default admin user if not exists."""
    conn = get_connection()
    cursor = conn.cursor()

    # Create Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Users (
            UserID INTEGER PRIMARY KEY AUTOINCREMENT,
            Username TEXT UNIQUE NOT NULL,
            Password TEXT NOT NULL,
            Role TEXT DEFAULT 'admin',
            CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create Persons table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Persons (
            PersonID INTEGER PRIMARY KEY AUTOINCREMENT,
            PersonName TEXT UNIQUE NOT NULL,
            IsActive INTEGER DEFAULT 1,
            CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create DailyReports table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS DailyReports (
            ReportID INTEGER PRIMARY KEY AUTOINCREMENT,
            Date TEXT NOT NULL,
            PersonID INTEGER NOT NULL,
            OpeningBalance REAL DEFAULT 0,
            Den500 INTEGER DEFAULT 0,
            Den200 INTEGER DEFAULT 0,
            Den100 INTEGER DEFAULT 0,
            Den50 INTEGER DEFAULT 0,
            Den20 INTEGER DEFAULT 0,
            Den10 INTEGER DEFAULT 0,
            Coin10 INTEGER DEFAULT 0,
            Coin5 INTEGER DEFAULT 0,
            Coin2 INTEGER DEFAULT 0,
            Coin1 INTEGER DEFAULT 0,
            TotalCash REAL DEFAULT 0,
            GPay REAL DEFAULT 0,
            TotalCollection REAL DEFAULT 0,
            Expenses REAL DEFAULT 0,
            ClosingBalance REAL DEFAULT 0,
            Status TEXT DEFAULT 'saved',
            CreatedDateTime DATETIME DEFAULT CURRENT_TIMESTAMP,
            UpdatedDateTime DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (PersonID) REFERENCES Persons(PersonID),
            UNIQUE(Date, PersonID)
        )
    """)

    # Insert default admin if not exists
    cursor.execute("SELECT COUNT(*) FROM Users WHERE Username = ?", (DEFAULT_ADMIN_USER,))
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO Users (Username, Password, Role) VALUES (?, ?, ?)",
            (DEFAULT_ADMIN_USER, hash_password(DEFAULT_ADMIN_PASS), "admin")
        )

    conn.commit()
    conn.close()


# ===================== USER OPERATIONS =====================

def authenticate_user(username, password):
    """Authenticate user credentials."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM Users WHERE Username = ? AND Password = ?",
        (username, hash_password(password))
    )
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None


def change_password(username, old_password, new_password):
    """Change user password."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Verify old password
    cursor.execute(
        "SELECT * FROM Users WHERE Username = ? AND Password = ?",
        (username, hash_password(old_password))
    )
    if not cursor.fetchone():
        conn.close()
        return False, "Current password is incorrect."

    cursor.execute(
        "UPDATE Users SET Password = ? WHERE Username = ?",
        (hash_password(new_password), username)
    )
    conn.commit()
    conn.close()
    return True, "Password changed successfully."


# ===================== PERSON OPERATIONS =====================

def get_all_persons(active_only=True):
    """Get all persons."""
    conn = get_connection()
    cursor = conn.cursor()
    if active_only:
        cursor.execute("SELECT * FROM Persons WHERE IsActive = 1 ORDER BY PersonName")
    else:
        cursor.execute("SELECT * FROM Persons ORDER BY PersonName")
    persons = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return persons


def add_person(name):
    """Add a new person."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO Persons (PersonName) VALUES (?)", (name.strip(),))
        conn.commit()
        conn.close()
        return True, "Person added successfully."
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Person with this name already exists."


def update_person(person_id, name):
    """Update person name."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE Persons SET PersonName = ? WHERE PersonID = ?",
            (name.strip(), person_id)
        )
        conn.commit()
        conn.close()
        return True, "Person updated successfully."
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Person with this name already exists."


def delete_person(person_id):
    """Soft delete a person (set inactive)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE Persons SET IsActive = 0 WHERE PersonID = ?",
        (person_id,)
    )
    conn.commit()
    conn.close()
    return True, "Person deleted successfully."


def hard_delete_person(person_id):
    """Hard delete a person (only if no reports exist)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM DailyReports WHERE PersonID = ?",
        (person_id,)
    )
    count = cursor.fetchone()[0]
    if count > 0:
        conn.close()
        return False, "Cannot delete. This person has existing reports. Use deactivate instead."
    
    cursor.execute("DELETE FROM Persons WHERE PersonID = ?", (person_id,))
    conn.commit()
    conn.close()
    return True, "Person permanently deleted."


# ===================== DAILY REPORT OPERATIONS =====================

def get_opening_balance(person_id, date_str):
    """Get the closing balance of the previous day for a person."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ClosingBalance FROM DailyReports 
        WHERE PersonID = ? AND Date < ? 
        ORDER BY Date DESC LIMIT 1
    """, (person_id, date_str))
    row = cursor.fetchone()
    conn.close()
    return row["ClosingBalance"] if row else 0.0


def save_daily_report(data):
    """Save or update a daily report."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Check for existing report
        cursor.execute(
            "SELECT ReportID FROM DailyReports WHERE Date = ? AND PersonID = ?",
            (data["date"], data["person_id"])
        )
        existing = cursor.fetchone()

        if existing:
            # Update existing report
            cursor.execute("""
                UPDATE DailyReports SET
                    OpeningBalance = ?, Den500 = ?, Den200 = ?, Den100 = ?,
                    Den50 = ?, Den20 = ?, Den10 = ?, Coin10 = ?, Coin5 = ?,
                    Coin2 = ?, Coin1 = ?, TotalCash = ?, GPay = ?,
                    TotalCollection = ?, Expenses = ?, ClosingBalance = ?,
                    Status = ?, UpdatedDateTime = ?
                WHERE ReportID = ?
            """, (
                data["opening_balance"], data["den_500"], data["den_200"],
                data["den_100"], data["den_50"], data["den_20"], data["den_10"],
                data["coin_10"], data["coin_5"], data["coin_2"], data["coin_1"],
                data["total_cash"], data["gpay"], data["total_collection"],
                data["expenses"], data["closing_balance"], data["status"],
                datetime.now().strftime(DATETIME_FORMAT),
                existing["ReportID"]
            ))
            report_id = existing["ReportID"]
            msg = "Report updated successfully."
        else:
            # Insert new report
            cursor.execute("""
                INSERT INTO DailyReports (
                    Date, PersonID, OpeningBalance, Den500, Den200, Den100,
                    Den50, Den20, Den10, Coin10, Coin5, Coin2, Coin1,
                    TotalCash, GPay, TotalCollection, Expenses, ClosingBalance,
                    Status, CreatedDateTime, UpdatedDateTime
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data["date"], data["person_id"], data["opening_balance"],
                data["den_500"], data["den_200"], data["den_100"],
                data["den_50"], data["den_20"], data["den_10"],
                data["coin_10"], data["coin_5"], data["coin_2"], data["coin_1"],
                data["total_cash"], data["gpay"], data["total_collection"],
                data["expenses"], data["closing_balance"], data["status"],
                datetime.now().strftime(DATETIME_FORMAT),
                datetime.now().strftime(DATETIME_FORMAT)
            ))
            report_id = cursor.lastrowid
            msg = "Report saved successfully."

        conn.commit()
        conn.close()
        return True, msg, report_id

    except sqlite3.IntegrityError as e:
        conn.close()
        return False, f"Error: {str(e)}", None


def get_daily_report(date_str, person_id):
    """Get a specific daily report."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT dr.*, p.PersonName 
        FROM DailyReports dr
        JOIN Persons p ON dr.PersonID = p.PersonID
        WHERE dr.Date = ? AND dr.PersonID = ?
    """, (date_str, person_id))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_reports_by_date_range(start_date, end_date, person_id=None):
    """Get reports filtered by date range and optionally by person."""
    conn = get_connection()
    cursor = conn.cursor()

    if person_id:
        cursor.execute("""
            SELECT dr.*, p.PersonName 
            FROM DailyReports dr
            JOIN Persons p ON dr.PersonID = p.PersonID
            WHERE dr.Date >= ? AND dr.Date <= ? AND dr.PersonID = ?
            ORDER BY dr.Date DESC, p.PersonName
        """, (start_date, end_date, person_id))
    else:
        cursor.execute("""
            SELECT dr.*, p.PersonName 
            FROM DailyReports dr
            JOIN Persons p ON dr.PersonID = p.PersonID
            WHERE dr.Date >= ? AND dr.Date <= ?
            ORDER BY dr.Date DESC, p.PersonName
        """, (start_date, end_date))

    reports = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return reports


def get_monthly_summary(year, month, person_id=None):
    """Get monthly summary."""
    start_date = f"{year}-{month:02d}-01"
    if month == 12:
        end_date = f"{year + 1}-01-01"
    else:
        end_date = f"{year}-{month + 1:02d}-01"

    conn = get_connection()
    cursor = conn.cursor()

    if person_id:
        cursor.execute("""
            SELECT 
                p.PersonName,
                COUNT(*) as TotalDays,
                SUM(dr.TotalCash) as TotalCash,
                SUM(dr.GPay) as TotalGPay,
                SUM(dr.TotalCollection) as TotalCollection,
                SUM(dr.Expenses) as TotalExpenses,
                MIN(dr.OpeningBalance) as FirstOpening,
                MAX(dr.ClosingBalance) as LastClosing
            FROM DailyReports dr
            JOIN Persons p ON dr.PersonID = p.PersonID
            WHERE dr.Date >= ? AND dr.Date < ? AND dr.PersonID = ?
            GROUP BY dr.PersonID
            ORDER BY p.PersonName
        """, (start_date, end_date, person_id))
    else:
        cursor.execute("""
            SELECT 
                p.PersonName,
                COUNT(*) as TotalDays,
                SUM(dr.TotalCash) as TotalCash,
                SUM(dr.GPay) as TotalGPay,
                SUM(dr.TotalCollection) as TotalCollection,
                SUM(dr.Expenses) as TotalExpenses,
                MIN(dr.OpeningBalance) as FirstOpening,
                MAX(dr.ClosingBalance) as LastClosing
            FROM DailyReports dr
            JOIN Persons p ON dr.PersonID = p.PersonID
            WHERE dr.Date >= ? AND dr.Date < ?
            GROUP BY dr.PersonID
            ORDER BY p.PersonName
        """, (start_date, end_date))

    summary = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return summary


def get_grand_totals(start_date, end_date, person_id=None):
    """Get grand totals for a date range."""
    conn = get_connection()
    cursor = conn.cursor()

    if person_id:
        cursor.execute("""
            SELECT 
                COUNT(*) as TotalEntries,
                COALESCE(SUM(TotalCash), 0) as GrandTotalCash,
                COALESCE(SUM(GPay), 0) as GrandTotalGPay,
                COALESCE(SUM(TotalCollection), 0) as GrandTotalCollection,
                COALESCE(SUM(Expenses), 0) as GrandTotalExpenses
            FROM DailyReports
            WHERE Date >= ? AND Date <= ? AND PersonID = ?
        """, (start_date, end_date, person_id))
    else:
        cursor.execute("""
            SELECT 
                COUNT(*) as TotalEntries,
                COALESCE(SUM(TotalCash), 0) as GrandTotalCash,
                COALESCE(SUM(GPay), 0) as GrandTotalGPay,
                COALESCE(SUM(TotalCollection), 0) as GrandTotalCollection,
                COALESCE(SUM(Expenses), 0) as GrandTotalExpenses
            FROM DailyReports
            WHERE Date >= ? AND Date <= ?
        """, (start_date, end_date))

    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def delete_daily_report(report_id):
    """Delete a daily report."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM DailyReports WHERE ReportID = ?", (report_id,))
    conn.commit()
    conn.close()
    return True, "Report deleted successfully."


def get_dashboard_stats():
    """Get statistics for the dashboard."""
    conn = get_connection()
    cursor = conn.cursor()

    today = datetime.now().strftime("%Y-%m-%d")
    first_of_month = datetime.now().strftime("%Y-%m-01")

    stats = {}

    # Total persons
    cursor.execute("SELECT COUNT(*) FROM Persons WHERE IsActive = 1")
    stats["total_persons"] = cursor.fetchone()[0]

    # Today's entries
    cursor.execute("SELECT COUNT(*) FROM DailyReports WHERE Date = ?", (today,))
    stats["today_entries"] = cursor.fetchone()[0]

    # Today's total collection
    cursor.execute(
        "SELECT COALESCE(SUM(TotalCollection), 0) FROM DailyReports WHERE Date = ?",
        (today,)
    )
    stats["today_collection"] = cursor.fetchone()[0]

    # Monthly total collection
    cursor.execute(
        "SELECT COALESCE(SUM(TotalCollection), 0) FROM DailyReports WHERE Date >= ?",
        (first_of_month,)
    )
    stats["monthly_collection"] = cursor.fetchone()[0]

    # Monthly total expenses
    cursor.execute(
        "SELECT COALESCE(SUM(Expenses), 0) FROM DailyReports WHERE Date >= ?",
        (first_of_month,)
    )
    stats["monthly_expenses"] = cursor.fetchone()[0]

    # Total reports
    cursor.execute("SELECT COUNT(*) FROM DailyReports")
    stats["total_reports"] = cursor.fetchone()[0]

    # Recent reports (last 5)
    cursor.execute("""
        SELECT dr.*, p.PersonName 
        FROM DailyReports dr
        JOIN Persons p ON dr.PersonID = p.PersonID
        ORDER BY dr.Date DESC, dr.CreatedDateTime DESC
        LIMIT 10
    """)
    stats["recent_reports"] = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return stats


def get_daily_cash_flow(date_str):
    """Get the Daily Cash Flow Report for a specific date."""
    conn = get_connection()
    cursor = conn.cursor()

    # Get aggregated sums
    cursor.execute("""
        SELECT 
            COALESCE(SUM(OpeningBalance), 0) as OpeningBalance,
            COALESCE(SUM(TotalCollection), 0) as TotalIncome,
            COALESCE(SUM(Expenses), 0) as TotalExpense,
            COALESCE(SUM(ClosingBalance), 0) as ClosingBalance
        FROM DailyReports
        WHERE Date = ?
    """, (date_str,))
    summary = dict(cursor.fetchone())

    # Get transactions list
    cursor.execute("""
        SELECT dr.*, p.PersonName 
        FROM DailyReports dr
        JOIN Persons p ON dr.PersonID = p.PersonID
        WHERE dr.Date = ?
        ORDER BY p.PersonName
    """, (date_str,))
    summary["transactions"] = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return summary


# ===================== BACKUP OPERATIONS =====================

def backup_database():
    """Create a backup of the database."""
    if not os.path.exists(DB_PATH):
        return False, "Database file not found."

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"daily_cash_report_backup_{timestamp}.db"
    backup_path = os.path.join(BACKUP_DIR, backup_filename)

    try:
        shutil.copy2(DB_PATH, backup_path)
        return True, f"Backup created: {backup_filename}"
    except Exception as e:
        return False, f"Backup failed: {str(e)}"


def restore_database(backup_path):
    """Restore database from a backup file."""
    if not os.path.exists(backup_path):
        return False, "Backup file not found."

    try:
        shutil.copy2(backup_path, DB_PATH)
        return True, "Database restored successfully. Please restart the application."
    except Exception as e:
        return False, f"Restore failed: {str(e)}"


def get_backup_list():
    """List all available backups."""
    if not os.path.exists(BACKUP_DIR):
        return []

    backups = []
    for f in sorted(os.listdir(BACKUP_DIR), reverse=True):
        if f.endswith(".db"):
            path = os.path.join(BACKUP_DIR, f)
            size = os.path.getsize(path) / 1024  # KB
            modified = datetime.fromtimestamp(os.path.getmtime(path))
            backups.append({
                "filename": f,
                "path": path,
                "size_kb": round(size, 2),
                "date": modified.strftime(DATETIME_FORMAT)
            })
    return backups


def insert_sample_data():
    """Insert sample data for demo purposes."""
    conn = get_connection()
    cursor = conn.cursor()

    # Check if sample data already exists
    cursor.execute("SELECT COUNT(*) FROM Persons")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return False, "Data already exists. Sample data not inserted."

    # Insert sample persons
    persons = ["Rajesh Kumar", "Priya Sharma", "Amit Patel", "Sunita Devi", "Vikram Singh"]
    for name in persons:
        cursor.execute("INSERT INTO Persons (PersonName) VALUES (?)", (name,))

    # Insert sample daily reports
    base_date = datetime.now() - timedelta(days=7)
    for day_offset in range(7):
        report_date = (base_date + timedelta(days=day_offset)).strftime("%Y-%m-%d")
        for person_id in range(1, 4):  # First 3 persons
            import random
            den_500 = random.randint(0, 10)
            den_200 = random.randint(0, 15)
            den_100 = random.randint(0, 20)
            den_50 = random.randint(0, 10)
            den_20 = random.randint(0, 15)
            den_10 = random.randint(0, 20)
            coin_10 = random.randint(0, 10)
            coin_5 = random.randint(0, 15)
            coin_2 = random.randint(0, 20)
            coin_1 = random.randint(0, 25)

            total_cash = (500 * den_500 + 200 * den_200 + 100 * den_100 +
                          50 * den_50 + 20 * den_20 + 10 * den_10 +
                          10 * coin_10 + 5 * coin_5 + 2 * coin_2 + 1 * coin_1)

            gpay = random.randint(100, 5000)
            total_collection = total_cash + gpay
            expenses = random.randint(50, 500)

            # Get opening balance
            cursor.execute("""
                SELECT ClosingBalance FROM DailyReports 
                WHERE PersonID = ? AND Date < ? 
                ORDER BY Date DESC LIMIT 1
            """, (person_id, report_date))
            row = cursor.fetchone()
            opening = row[0] if row else random.randint(1000, 10000)

            closing = opening + total_collection - expenses

            cursor.execute("""
                INSERT OR IGNORE INTO DailyReports (
                    Date, PersonID, OpeningBalance, Den500, Den200, Den100,
                    Den50, Den20, Den10, Coin10, Coin5, Coin2, Coin1,
                    TotalCash, GPay, TotalCollection, Expenses, ClosingBalance, Status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                report_date, person_id, opening, den_500, den_200, den_100,
                den_50, den_20, den_10, coin_10, coin_5, coin_2, coin_1,
                total_cash, gpay, total_collection, expenses, closing, "submitted"
            ))

    conn.commit()
    conn.close()
    return True, "Sample data inserted successfully."
