# LibTracker - Library Management System

A comprehensive library management system built with PyQt6 and MySQL following the **Model-View-Controller (MVC)** architectural pattern.

## 🎉 Recent Update: MVC Architecture

**LibTracker has been refactored to follow MVC architecture!** See [MVC_REFACTORING_SUMMARY.md](MVC_REFACTORING_SUMMARY.md) for details.

## Project Structure (MVC)

### 📁 models/ - Data Layer
Database operations and data management:
- `auth_model.py` - Authentication operations
- `book_model.py` - Book management (CRUD operations)
- `member_model.py` - Member management
- `report_model.py` - Reports and statistics
- `user_model.py` - System user management
- `base_model.py` - Base class for all models

### 📁 views/ - Presentation Layer
UI components and user interfaces:
- `login_view.py` - Login page interface
- `admin_view.py` - Administrator window
- `user_view.py` - User window
- `dashboard_view.py` - Main dashboard
- `book_management_view.py` - Book management UI
- `member_management_view.py` - Member management UI
- `reports_view.py` - Reports and analytics UI
- `user_management_view.py` - User management UI

### 📁 controllers/ - Business Logic Layer
Application logic and coordination:
- `auth_controller.py` - Authentication logic
- `book_controller.py` - Book management logic
- `member_controller.py` - Member management logic
- `report_controller.py` - Report generation logic
- `user_controller.py` - User management logic
- `dashboard_controller.py` - Dashboard coordination
- `base_controller.py` - Base class for all controllers

### 📁 config/ - Configuration
Application settings and configuration:
- `settings.py` - Application settings and constants
- `database.py` - Database connection management

### Core Application Files (Root Directory)

**Main Application:**
- `main.py` - Application entry point
- `main_ui.py` - Main window UI components
- `main.ui` - Qt Designer UI file
- `style.qss` - Application stylesheet

**Utilities:**
- `id_generator.py` - ID generation system
- `chart_widget.py` - Chart visualization widget
- `searchSys.py` - Search system functionality
- `mvc_compatibility.py` - Backward compatibility layer

### Supporting Directories

**📁 docs/** - Documentation files
- `MVC_ARCHITECTURE.md` - Complete MVC architecture guide
- `MVC_QUICK_REFERENCE.md` - Quick reference for MVC patterns
- `MVC_VISUAL_GUIDE.md` - Visual diagrams and explanations
- Project documentation, design documents, and summaries

**📁 dev_tools/** - Development tools and utilities
- `setup_scripts/` - Database initialization and setup scripts
- `tests/` - Test files and debugging utilities
- `backup_files/` - Backup copies of modified files
- `database_fixes/` - Database repair and migration scripts

**📁 admin/** - Admin-specific files and configurations

**📁 icon/** - Application icons and image assets

**📁 __pycache__/** - Python compiled bytecode (auto-generated)

**📁 .venv/** & **📁 .venv1/** - Virtual environments (not tracked in git)

## Quick Start

1. Install dependencies:
   ```bash
   pip install PyQt6 pymysql
   ```

2. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```

3. Set up the database (ensure MySQL is running and `libtracker` database exists; tables are auto-created on first use).

4. Run the application:
   ```bash
   python main.py
   ```

## Reports page

The **Reports** module includes four tabs:

- **Overview** — KPIs and charts (category, loan status, availability, 30-day trend)
- **Circulation & Loans** — overdue registry, return efficiency, borrowing activity, exports
- **Audit & Security** — staff activity, borrow/return audit, login/logout logs
- **Inventory & Integrity** — stock vs availability, Borrow vs Reference, backup table status

## System Requirements

- Python 3.8+
- PyQt6
- MySQL Server
- pymysql

## Key Features

- 📚 Book inventory management
- 👥 User and member management
- 📊 Reports and analytics
- 🔍 Advanced search functionality
- 📈 Dashboard with real-time statistics
- 🔐 Secure authentication system
- 📋 Borrowing and loan tracking

## Development

For development tools, tests, and database utilities, see the `dev_tools/` directory.
For detailed documentation about specific features, see the `docs/` directory.

## File Organization

- **Root**: Core system files only (application logic, pages, database modules)
- **docs/**: All documentation and markdown files
- **dev_tools/**: Development utilities, tests, and setup scripts
- **admin/**: Admin-specific configurations
- **icon/**: Image and icon assets

---

*Last updated: December 17, 2025*
