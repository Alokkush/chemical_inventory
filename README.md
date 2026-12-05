# Chemical Inventory Management System

Desktop Chemical Inventory Management System built with Python, CustomTkinter, and SQLite for tracking chemical storage, stock check-ins, suppliers, production lines, and usage.

## Features

- **Dashboard & Current Inventory:** Real-time stock overview (`opening_stock + inward - issue`) and search.
- **Chemical & Supplier Management:** Add, edit, and manage chemicals and supplier records.
- **Check-in & Issue Sheets:** Track inward chemical check-ins, check-in history, and issue sheets by production line.
- **Reports & Analytics:** Date-wise, line-wise, monthly, and supplier pivot reports.
- **Financial Year Reset:** Reset and carry forward stock for a new financial year.
- **Security & Backups:** PIN/authentication support, activity logs, and database backup utilities.

## Project Structure

- `app.py` — Application entry point
- `modules/` — Core managers (`db_manager.py`, `auth.py`, `pin_manager.py`, `config.py`, `logger.py`, `ui_components.py`)
- `pages/` — UI pages (dashboard, inventory, check-ins, issue sheets, suppliers, line management, reports, settings, backup, financial year reset)
- `chemical_inventory.spec` — PyInstaller build specification

## Running Locally

1. **Install dependencies:**
   ```powershell
   pip install customtkinter pandas
   ```
2. **Run the application:**
   ```powershell
   python app.py
   ```

## Building the Executable

To package the Windows executable with PyInstaller:

```powershell
pyinstaller --clean chemical_inventory.spec
```
