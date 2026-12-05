# Chemical Inventory Management System

A desktop application built with **Python**, **CustomTkinter**, and **SQLite** for managing chemical storage, stock check-ins, issue sheets, suppliers, production lines, and inventory reporting.

---

## Key Features

- **Dashboard & Current Inventory**
  - Real-time stock overview calculated as `opening_stock + inward - issue`.
  - Search and filter current chemical inventory levels.
- **Chemical Management**
  - Add, edit, and view chemical master records.
- **Supplier Management**
  - Maintain supplier directory (`Add`, `Edit`, `View`) and supplier-wise pivot reports.
- **Production Line Management**
  - Add, edit, and manage production lines for tracking chemical usage.
- **Stock Check-in & Issue Sheets**
  - Record inward chemical check-ins and browse check-in history.
  - Create, edit, and manage chemical issue sheets per production line.
- **Reports & Analytics**
  - Date-wise report
  - Line-wise report
  - Monthly report
  - Supplier pivot report
- **Financial Year Reset**
  - Carry forward or reset chemical stock values cleanly at the start of a new financial year.
- **Security, Settings & Backups**
  - Authentication and PIN protection (`AuthManager`, `PINManager`).
  - Configurable appearance (System/Light/Dark mode, theme, font sizes), behavior, backup, notification, and security settings via `app_settings.json`.
  - Activity logs and database backup utilities.

---

## Project Structure

```text
chemical_inventory/
├── app.py                      # Application entry point & navigation shell
├── app_settings.json           # Default application & UI configuration
├── chemical_inventory.spec     # PyInstaller build specification
├── logo.ico                    # Application window/executable icon
├── logo.png                    # Application logo asset
├── modules/                    # Core backend & UI utilities
│   ├── auth.py                 # User authentication manager
│   ├── config.py               # Settings loader/saver (app_settings.json)
│   ├── db_manager.py           # SQLite database connection & queries
│   ├── logger.py               # Application logging setup
│   ├── pin_manager.py          # PIN verification & management
│   └── ui_components.py        # Reusable CustomTkinter widgets (DataTable, DatePicker, dialogs, etc.)
└── pages/                      # Application screens
    ├── dashboard.py
    ├── current_inventory.py
    ├── inventory.py
    ├── add_chemical.py / edit_chemical.py
    ├── suppliers.py / add_supplier.py / edit_supplier.py
    ├── line_management.py / add_line.py / edit_line.py
    ├── checkin.py / checkin_history.py
    ├── issue_sheet.py / add_issue.py / edit_issue.py
    ├── reports.py / date_wise_report.py / line_wise_report.py / monthly_report.py / supplier_pivot.py
    ├── financial_year_reset.py
    ├── activity_logs.py
    ├── backup.py
    ├── settings.py
    ├── help.py
    └── about.py
```

---

## Tech Stack

- **Language:** Python 3
- **GUI Framework:** `customtkinter`, `tkinter`
- **Data Processing:** `pandas`
- **Database:** SQLite (`sqlite3`)
- **Packaging:** PyInstaller (`chemical_inventory.spec`)

---

## Getting Started

### Prerequisites

- Python 3.10 or higher recommended
- `pip` package manager

### Installation & Running Locally

1. **Clone the repository:**
   ```powershell
   git clone https://github.com/Alokkush/chemical_inventory.git
   cd chemical_inventory
   ```

2. **Install required packages:**
   ```powershell
   pip install customtkinter pandas
   ```

3. **Run the application:**
   ```powershell
   python app.py
   ```

> **Note:** Local runtime files such as `chemical_inventory.db`, `backups/`, and `logs/` are excluded from Git via `.gitignore` and are created/used locally.

---

## Building the Windows Executable

To bundle the application into a standalone Windows `.exe` using PyInstaller:

```powershell
pip install pyinstaller
pyinstaller --clean chemical_inventory.spec
```

The compiled executable will be generated inside the `dist/` directory (`dist/Chemical_Inventory.exe`).
