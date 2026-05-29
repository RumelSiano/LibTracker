# LibTracker - Library Management System

LibTracker is a comprehensive library management system built with Python, PyQt6, and MySQL. It provides a modern interface for managing books, members, and library operations.

## System Requirements

- Python 3.8 or higher
- PyQt6 6.4.0 or higher
- MySQL/MariaDB (XAMPP recommended)
- mysql-connector-python
- Windows, macOS, or Linux with a graphical environment

## Setup Instructions

### 1. Install Required Dependencies

```bash
pip install PyQt6 mysql-connector-python
```

### 2. Database Setup

#### Using XAMPP (Recommended)

1. Install and start XAMPP
2. Start the MySQL/MariaDB service
3. The application will automatically create the database and tables when first run
4. For advanced setup, run: `python setup_database.py`

### 3. Running the Application

#### Option 1: Using the Enhanced Launcher (Recommended)

- Open Command Prompt or PowerShell (not in VS Code)
- Navigate to the project directory
- Run: `python run_libtracker.py`
- This script will check your environment, test database connectivity, and launch the application

#### Option 2: Staff Page Direct Launch

- Open Command Prompt or PowerShell (not in VS Code)
- Navigate to the project directory
- Run: `python show_staffpage_gui.py`
- This script specifically focuses on launching the staff page GUI correctly

#### Option 3: Normal Application Launch

- Open Command Prompt or PowerShell (not in VS Code)
- Navigate to the project directory
- Run: `python main.py`
- This will start the application from the login screen

### 4. Diagnostics and Troubleshooting

If you encounter issues, you can run these diagnostic scripts:

```bash
# Test PyQt6 window display
python test_pyqt.py

# Test database connectivity
python test_database.py
```

## Troubleshooting

### Window Does Not Appear

1. **Enhanced Launchers**: Use one of the enhanced launcher scripts:
   - `python run_libtracker.py`
   - `python show_staffpage_gui.py`

2. **VS Code Terminal**: The application window may not appear when launched from VS Code terminal. Try running from a standard Command Prompt or PowerShell window.

3. **Environment Variables**: The enhanced launchers automatically set this, but you can manually try:
   - Windows: `set QT_QPA_PLATFORM=windows` (CMD) or `$env:QT_QPA_PLATFORM="windows"` (PowerShell)
   - Linux: `export QT_QPA_PLATFORM=xcb`

4. **PyQt6 Installation**: Try reinstalling PyQt6:
   ```
   pip uninstall PyQt6 PyQt6-Qt6 PyQt6-sip
   pip install PyQt6
   ```

### Database Issues

1. **XAMPP**: Make sure XAMPP is installed and MySQL/MariaDB service is running.

2. **Database Connection**: Run database diagnostics:
   ```
   python test_database.py
   ```

3. **Database Required**: The application requires a MySQL database connection to function.

### Other Issues

- Check that all icon files are present in the `icon` directory
- Verify that all required Python files are in the project directory
- Check for any error messages in the console output
- Use the diagnostic scripts to isolate problems

## Features

- **Dashboard**: Overview of library status and recent activities
- **Manage Books**: View, search, filter, and manage the book inventory
- **Add Books**: Add new books to the library with detailed information
- **Reports**: Generate and view various library reports
- **Members**: Manage library member information

## Key Files

### Application Core
- `main.py` - Main entry point for the application
- `login_Page.py` - Login screen implementation
- `staffpage.py` - Staff interface implementation
- `user_window.py` - User interface implementation
- `admin_window.py` - Admin interface implementation

### Feature Modules
- `book_management_page.py` - Book management functionality
- `add_books_page.py` - Adding new books functionality
- `reports_page.py` - Library reports functionality
- `dashboard_page.py` - Dashboard implementation

### Database Integration
- `mysql_integration.py` - Database connectivity
- `reports_database.py` - Reports-specific database functions
- `setup_database.py` - Database schema creation and initialization

### Utilities and Launchers
- `run_libtracker.py` - Enhanced launcher with diagnostics
- `show_staffpage_gui.py` - Specialized staff page launcher
- `test_pyqt.py` - PyQt6 installation test
- `test_database.py` - Database connectivity test
- `style.qss` - Application styling

### Resources
- `icon/` - Directory containing application icons and images