# Daily Cash Report System

## 📋 Overview

A comprehensive **Windows Desktop Application** for managing daily cash reports, designed for **small businesses in India**. Built with Python, CustomTkinter (modern UI), and SQLite database.

---

## ✨ Features

### 🔐 Login System
- Secure admin login with SHA-256 password hashing
- Change password functionality
- Default credentials: `admin` / `admin123`

### 🏠 Dashboard
- Real-time statistics (today's entries, collections, expenses)
- Monthly collection and expense tracking
- Recent activity feed with status badges

### 📝 Daily Cash Entry
- **Date picker** with today quick-fill
- **Person dropdown** with auto-refresh
- **Opening balance** auto-filled from previous day's closing
- **Cash denomination entry** with individual amount calculation:
  - ₹500, ₹200, ₹100, ₹50, ₹20, ₹10 notes
  - ₹10, ₹5, ₹2, ₹1 coins
- **Auto-calculated fields:**
  - Total Cash = Sum of all denominations
  - Total Collection = Total Cash + GPay
  - Closing Balance = Opening + Collection - Expenses
- **GPay/UPI amount** entry
- **Save Draft** / **Submit** / **Print** actions

### 👥 Person Management
- Add, edit, deactivate, and delete persons
- Data table with selection
- Active/inactive toggle filter

### 📊 Reports
- **Daily Reports** with date range and person filters
- **Monthly Summary** with person-wise breakdown
- **Grand totals** strip for quick overview
- **Export to PDF** with professional formatting
- **Delete** reports functionality

### ⚙️ Settings
- Change password
- **Database backup** and restore
- Backup history management
- Insert **sample data** for demo
- Application information

---

## 🛠️ Technology Stack

| Component     | Technology              |
|---------------|------------------------|
| Language      | Python 3.8+            |
| UI Framework  | CustomTkinter          |
| Database      | SQLite 3               |
| PDF Export    | ReportLab              |
| Build Tool    | PyInstaller            |
| Platform      | Windows Desktop        |

---

## 📦 Installation

### Prerequisites
- **Python 3.8+** installed ([Download](https://www.python.org/downloads/))
- **pip** package manager (comes with Python)

### Setup Steps

1. **Open a terminal/command prompt** in the project directory:
   ```
   cd DailyCashReport
   ```

2. **Create a virtual environment** (recommended):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```
   python main.py
   ```

---

## 🔑 Default Login

| Field    | Value      |
|----------|------------|
| Username | `admin`    |
| Password | `admin123` |

> ⚠️ **Important:** Change the default password after first login!

---

## 🏗️ Building Executable (.exe)

### Using the build script:
```
build.bat
```

### Or manually:
```
pip install pyinstaller
pyinstaller --noconfirm --onedir --windowed --name "DailyCashReport" --hidden-import customtkinter --hidden-import reportlab --hidden-import PIL --collect-all customtkinter main.py
```

The executable will be at: `dist/DailyCashReport/DailyCashReport.exe`

---

## 📁 Project Structure

```
DailyCashReport/
├── main.py              # Application entry point
├── config.py            # Configuration and constants
├── database.py          # SQLite database operations
├── utils.py             # Utility functions
├── pdf_export.py        # PDF generation module
├── ui_components.py     # Reusable UI widgets
├── login_screen.py      # Login screen
├── dashboard_screen.py  # Dashboard screen
├── entry_screen.py      # Daily cash entry form
├── persons_screen.py    # Person management
├── reports_screen.py    # Reports and summaries
├── settings_screen.py   # Settings and backup
├── requirements.txt     # Python dependencies
├── build.bat            # Build script
├── README.md            # This file
├── data/                # Database storage
│   └── daily_cash_report.db
├── backups/             # Database backups
├── exports/             # PDF exports
└── assets/              # Icons and images
    └── icons/
```

---

## 💾 Database Schema

### Users Table
| Column    | Type    | Description          |
|-----------|---------|----------------------|
| UserID    | INTEGER | Primary Key          |
| Username  | TEXT    | Unique username      |
| Password  | TEXT    | SHA-256 hashed       |
| Role      | TEXT    | User role            |
| CreatedAt | DATETIME| Account creation     |

### Persons Table
| Column     | Type    | Description          |
|------------|---------|----------------------|
| PersonID   | INTEGER | Primary Key          |
| PersonName | TEXT    | Unique person name   |
| IsActive   | INTEGER | Active status (0/1)  |
| CreatedAt  | DATETIME| Creation timestamp   |

### DailyReports Table
| Column          | Type    | Description               |
|-----------------|---------|---------------------------|
| ReportID        | INTEGER | Primary Key               |
| Date            | TEXT    | Report date (YYYY-MM-DD)  |
| PersonID        | INTEGER | Foreign key to Persons    |
| OpeningBalance  | REAL    | Opening cash balance      |
| Den500-Coin1    | INTEGER | Denomination counts       |
| TotalCash       | REAL    | Calculated total cash     |
| GPay            | REAL    | GPay/UPI amount           |
| TotalCollection | REAL    | Cash + GPay               |
| Expenses        | REAL    | Daily expenses            |
| ClosingBalance  | REAL    | Opening + Collection - Exp|
| Status          | TEXT    | saved / submitted         |
| CreatedDateTime | DATETIME| Record creation           |

---

## 🔄 Workflow

### Daily Operations:
1. **Login** with admin credentials
2. **Add Persons** if new staff/cashiers (first time only)
3. **Navigate to Daily Entry**
4. Select **date** and **person**
5. Enter **cash denomination counts** (notes & coins)
6. Enter **GPay/UPI amount** and **expenses**
7. Review **auto-calculated totals**
8. **Save** (draft) or **Submit** (final)
9. **Print** to generate PDF report

### Reporting:
1. Navigate to **Reports**
2. Set **date range** and optional **person filter**
3. Click **Search** to view results
4. Click **Export PDF** for printable reports
5. Switch to **Monthly Summary** for aggregate view

### Maintenance:
1. Navigate to **Settings**
2. **Change password** regularly
3. **Create backups** periodically
4. **Restore** from backups when needed

---

## 🔒 Validation Rules

- ✅ Duplicate entry prevention (same person + same date)
- ✅ Numeric-only validation for denomination fields
- ✅ Required field validation (date, person)
- ✅ Auto carry-forward of previous closing balance
- ✅ Error handling with user-friendly messages
- ✅ Date format validation (YYYY-MM-DD)

---

## 🚀 Future Scalability (Planned)

- [ ] Multi-user login with role-based access
- [ ] GST module integration
- [ ] UPI / Bank Transfer tracking
- [ ] Cloud backup support
- [ ] Multi-branch support
- [ ] Email report delivery

---

## 📞 Support

For issues or feature requests, please contact the system administrator.

---

**Made with ❤️ for Indian Small Businesses**
