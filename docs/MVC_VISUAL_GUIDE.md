# LibTracker MVC Architecture - Visual Guide

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        LibTracker Application                    │
│                            (main.py)                             │
└─────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
        ┌────────────────────────────────────────────┐
        │              Application Layer              │
        │                                            │
        │  ┌──────────────────────────────────────┐ │
        │  │         Views (UI Layer)              │ │
        │  │  - LoginPage                          │ │
        │  │  - AdminWindow                        │ │
        │  │  - DashboardPage                      │ │
        │  │  - BookManagementPage                 │ │
        │  │  - MemberManagementPage               │ │
        │  └──────────────────────────────────────┘ │
        │                  │                         │
        │                  ▼                         │
        │  ┌──────────────────────────────────────┐ │
        │  │     Controllers (Logic Layer)         │ │
        │  │  - AuthController                     │ │
        │  │  - BookController                     │ │
        │  │  - MemberController                   │ │
        │  │  - ReportController                   │ │
        │  │  - UserController                     │ │
        │  └──────────────────────────────────────┘ │
        │                  │                         │
        │                  ▼                         │
        │  ┌──────────────────────────────────────┐ │
        │  │       Models (Data Layer)             │ │
        │  │  - DatabaseAuth                       │ │
        │  │  - BooksDatabase                      │ │
        │  │  - MemberDatabase                     │ │
        │  │  - ReportsDatabase                    │ │
        │  │  - UserDatabase                       │ │
        │  └──────────────────────────────────────┘ │
        └────────────────────────────────────────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │   MySQL Database       │
                    │   (libtracker)         │
                    │                        │
                    │  Tables:               │
                    │  - users               │
                    │  - books               │
                    │  - members             │
                    │  - borrowings          │
                    └────────────────────────┘
```

## Data Flow Diagram

### Example: User Login Flow

```
    User
     │
     │ 1. Enter credentials
     ▼
┌─────────────────┐
│  LoginPage      │  View Layer
│  (login_view)   │
└─────────────────┘
     │
     │ 2. Call controller
     ▼
┌─────────────────┐
│ AuthController  │  Controller Layer
│                 │  - Validates input
└─────────────────┘  - Handles logic
     │
     │ 3. Authenticate
     ▼
┌─────────────────┐
│ DatabaseAuth    │  Model Layer
│ (auth_model)    │  - Queries database
└─────────────────┘  - Returns user data
     │
     │ 4. Query
     ▼
┌─────────────────┐
│ MySQL Database  │  Data Storage
│ users table     │
└─────────────────┘
     │
     │ 5. User data
     ▼
┌─────────────────┐
│ AuthController  │  Controller Layer
│                 │  - Processes result
└─────────────────┘
     │
     │ 6. Success/Failure
     ▼
┌─────────────────┐
│  LoginPage      │  View Layer
│                 │  - Shows result
└─────────────────┘  - Opens main window
     │
     │ 7. Display
     ▼
    User
```

### Example: Book Search Flow

```
    User
     │
     │ 1. Enter search query
     ▼
┌─────────────────────┐
│ BookManagementPage  │  View Layer
│ (book_mgmt_view)    │
└─────────────────────┘
     │
     │ 2. Call search
     ▼
┌─────────────────────┐
│  BookController     │  Controller Layer
│                     │  - Validates query
└─────────────────────┘  - Sanitizes input
     │
     │ 3. Search books
     ▼
┌─────────────────────┐
│  BooksDatabase      │  Model Layer
│  (book_model)       │  - Builds SQL query
└─────────────────────┘  - Executes search
     │
     │ 4. SQL Query
     ▼
┌─────────────────────┐
│  MySQL Database     │  Data Storage
│  books table        │
└─────────────────────┘
     │
     │ 5. Results
     ▼
┌─────────────────────┐
│  BookController     │  Controller Layer
│                     │  - Formats results
└─────────────────────┘
     │
     │ 6. Formatted data
     ▼
┌─────────────────────┐
│ BookManagementPage  │  View Layer
│                     │  - Displays results
└─────────────────────┘  - Populates table
     │
     │ 7. Display
     ▼
    User
```

## Layer Responsibilities

```
┌─────────────────────────────────────────────────────────────┐
│                      VIEW LAYER                              │
│  Responsibilities:                                           │
│  ✓ Display UI elements                                       │
│  ✓ Capture user input                                        │
│  ✓ Respond to user events                                    │
│  ✓ Show results to user                                      │
│                                                              │
│  Does NOT:                                                    │
│  ✗ Contain business logic                                    │
│  ✗ Access database directly                                  │
│  ✗ Process or validate data                                  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   CONTROLLER LAYER                           │
│  Responsibilities:                                           │
│  ✓ Validate user input                                       │
│  ✓ Implement business logic                                  │
│  ✓ Coordinate between views and models                       │
│  ✓ Handle errors gracefully                                  │
│  ✓ Format data for views                                     │
│                                                              │
│  Does NOT:                                                    │
│  ✗ Directly manipulate UI                                    │
│  ✗ Write SQL queries                                         │
│  ✗ Connect to database                                       │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     MODEL LAYER                              │
│  Responsibilities:                                           │
│  ✓ Database connections                                      │
│  ✓ CRUD operations                                           │
│  ✓ Data validation                                           │
│  ✓ Business rules for data                                   │
│  ✓ Return raw data                                           │
│                                                              │
│  Does NOT:                                                    │
│  ✗ Know about UI                                             │
│  ✗ Format data for display                                   │
│  ✗ Handle user interactions                                  │
└─────────────────────────────────────────────────────────────┘
```

## File Organization

```
LibTrackerProject/
│
├── models/                  ← Data Layer
│   ├── __init__.py
│   ├── base_model.py        ← Base class for all models
│   ├── auth_model.py        ← Authentication
│   ├── book_model.py        ← Book operations
│   ├── member_model.py      ← Member operations
│   ├── report_model.py      ← Reports & statistics
│   └── user_model.py        ← User management
│
├── views/                   ← UI Layer
│   ├── __init__.py
│   ├── login_view.py        ← Login screen
│   ├── admin_view.py        ← Admin window
│   ├── user_view.py         ← User window
│   ├── dashboard_view.py    ← Main dashboard
│   ├── book_management_view.py
│   ├── member_management_view.py
│   ├── reports_view.py
│   └── user_management_view.py
│
├── controllers/             ← Logic Layer
│   ├── __init__.py
│   ├── base_controller.py   ← Base class for controllers
│   ├── auth_controller.py
│   ├── book_controller.py
│   ├── member_controller.py
│   ├── report_controller.py
│   ├── user_controller.py
│   └── dashboard_controller.py
│
├── config/                  ← Configuration
│   ├── __init__.py
│   ├── settings.py          ← App settings
│   └── database.py          ← DB connection
│
└── main.py                  ← Entry point
```

## Component Interaction Map

```
                    ┌──────────────────────┐
                    │      main.py         │
                    │   (Entry Point)      │
                    └──────────────────────┘
                              │
                              ▼
                    ┌──────────────────────┐
                    │    LoginPage         │
                    │   (views.login)      │
                    └──────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                ▼                           ▼
      ┌──────────────────┐      ┌──────────────────┐
      │  AdminWindow     │      │  StaffWindow     │
      │  (views.admin)   │      │  (staffpage)     │
      └──────────────────┘      └──────────────────┘
                │                           │
    ┌───────────┼───────────┐              │
    ▼           ▼           ▼              ▼
┌─────────┐ ┌──────┐ ┌─────────┐ ┌──────────────┐
│Dashboard│ │Books │ │Members  │ │Reports       │
│         │ │Mgmt  │ │Mgmt     │ │              │
└─────────┘ └──────┘ └─────────┘ └──────────────┘
    │           │          │            │
    └───────────┴──────────┴────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │     Controllers       │
        │  - Auth               │
        │  - Book               │
        │  - Member             │
        │  - Report             │
        └───────────────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │       Models          │
        │  - DatabaseAuth       │
        │  - BooksDatabase      │
        │  - MemberDatabase     │
        │  - ReportsDatabase    │
        └───────────────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │   MySQL Database      │
        │   (libtracker)        │
        └───────────────────────┘
```

## Communication Pattern

### Traditional (Direct Model Access) - ❌ Avoid

```
View ──────────► Model ──────────► Database
         Direct Access
```

### MVC Pattern (Through Controller) - ✅ Use This

```
View ──────► Controller ──────► Model ──────► Database
         Validates         Queries
                  │
                  └──────► Business Logic
```

## Benefits Visualization

### Before MVC (Tangled Dependencies)

```
        LoginPage ──────────┐
             │              │
             ▼              ▼
        Database      AdminWindow
             │              │
             │              ▼
             └────────► MemberPage
                            │
                            ▼
                        Database
```
*Everything talks to everything - Hard to maintain!*

### After MVC (Clean Separation)

```
     Views          Controllers        Models
       │                  │               │
   LoginPage ──────► AuthController ──► DatabaseAuth
       │                  │               │
   AdminWindow ─────┐     │               │
       │            └──► BookController ──► BooksDatabase
   DashboardPage ─────► MemberController ─► MemberDatabase
```
*Clear boundaries - Easy to maintain!*

## Summary

The MVC architecture provides:

1. **Clear Structure** 📁
   - Each file has a specific purpose
   - Easy to locate functionality

2. **Maintainability** 🔧
   - Changes are isolated
   - Bugs are easier to find

3. **Scalability** 📈
   - Easy to add features
   - Components are reusable

4. **Testability** ✅
   - Each layer tests independently
   - Mock data is straightforward

5. **Collaboration** 👥
   - Multiple developers can work simultaneously
   - Clear boundaries prevent conflicts

---

For more details, see:
- [MVC_ARCHITECTURE.md](MVC_ARCHITECTURE.md) - Complete guide
- [MVC_QUICK_REFERENCE.md](MVC_QUICK_REFERENCE.md) - Quick reference
- [MVC_REFACTORING_SUMMARY.md](../MVC_REFACTORING_SUMMARY.md) - Summary
