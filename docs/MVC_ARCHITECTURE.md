# LibTracker MVC Architecture

## Overview

The LibTracker project has been refactored to follow the Model-View-Controller (MVC) architectural pattern. This document explains the new structure and how to work with it.

## Directory Structure

```
LibTrackerProject/
├── models/              # Data layer (Database operations)
│   ├── __init__.py
│   ├── base_model.py    # Base class for all models
│   ├── auth_model.py    # Authentication operations
│   ├── book_model.py    # Book management operations
│   ├── member_model.py  # Member management operations
│   ├── report_model.py  # Reports and statistics
│   └── user_model.py    # System user management
│
├── views/               # Presentation layer (UI components)
│   ├── __init__.py
│   ├── login_view.py           # Login page
│   ├── admin_view.py           # Admin window
│   ├── user_view.py            # User window
│   ├── dashboard_view.py       # Dashboard display
│   ├── book_management_view.py # Book management UI
│   ├── member_management_view.py # Member management UI
│   ├── reports_view.py         # Reports UI
│   └── user_management_view.py # User management UI
│
├── controllers/         # Business logic layer (Coordination)
│   ├── __init__.py
│   ├── base_controller.py      # Base class for all controllers
│   ├── auth_controller.py      # Authentication logic
│   ├── book_controller.py      # Book management logic
│   ├── member_controller.py    # Member management logic
│   ├── report_controller.py    # Report generation logic
│   ├── user_controller.py      # User management logic
│   └── dashboard_controller.py # Dashboard coordination
│
├── config/              # Configuration files
│   ├── __init__.py
│   ├── settings.py      # Application settings
│   └── database.py      # Database connection
│
├── main.py             # Application entry point
└── ...other files...
```

## Architecture Components

### Models (Data Layer)

**Location:** `models/`

Models handle all database operations and data management. They are responsible for:
- Database connections
- CRUD operations (Create, Read, Update, Delete)
- Data validation
- Business rules related to data

**Base Model:** All models inherit from `BaseModel` which provides common database operations:
- `connect()` / `disconnect()` - Database connection management
- `execute_query()` - Execute SQL queries
- `insert()` / `update()` / `delete()` - Standard CRUD operations

**Example Usage:**
```python
from models.book_model import BooksDatabase

book_model = BooksDatabase()
books = book_model.get_all_books()
```

### Views (Presentation Layer)

**Location:** `views/`

Views handle all UI components and user interactions. They are responsible for:
- Displaying data to users
- Capturing user input
- Rendering UI components
- Responding to user events

Views should NOT contain business logic. They delegate to controllers.

**Example Usage:**
```python
from views.login_view import LoginPage

login_page = LoginPage()
login_page.show()
```

### Controllers (Business Logic Layer)

**Location:** `controllers/`

Controllers coordinate between models and views. They are responsible for:
- Processing user input from views
- Calling appropriate model methods
- Formatting data for views
- Handling business logic
- Error handling and validation

**Base Controller:** All controllers inherit from `BaseController` which provides:
- `handle_error()` - Consistent error handling
- `validate_input()` - Input validation
- Model and view management

**Example Usage:**
```python
from controllers.auth_controller import AuthController

auth_controller = AuthController()
user_data = auth_controller.login(username, password, role='admin')
if user_data:
    print(f"Welcome, {user_data['name']}")
```

### Configuration

**Location:** `config/`

Configuration files centralize all application settings:
- `settings.py` - Database config, app settings, constants
- `database.py` - Database connection function

**Example Usage:**
```python
from config.settings import DATABASE_CONFIG
from config.database import get_mysql_connection

connection = get_mysql_connection()
```

## Migration from Old Structure

### File Mapping

| Old File | New Location | New Name |
|----------|--------------|----------|
| `auth_database.py` | `models/` | `auth_model.py` |
| `member_database.py` | `models/` | `member_model.py` |
| `add_books_db.py` | `models/` | `book_model.py` |
| `reports_database.py` | `models/` | `report_model.py` |
| `user_management_db.py` | `models/` | `user_model.py` |
| `login_Page.py` | `views/` | `login_view.py` |
| `admin_window.py` | `views/` | `admin_view.py` |
| `user_window.py` | `views/` | `user_view.py` |
| `dashboard_page.py` | `views/` | `dashboard_view.py` |
| `book_management_page.py` | `views/` | `book_management_view.py` |
| `member_management_page.py` | `views/` | `member_management_view.py` |
| `reports_page.py` | `views/` | `reports_view.py` |
| `user_management_page.py` | `views/` | `user_management_view.py` |
| `mysql_integration.py` | `config/` | `database.py` |

### Import Changes

**Old:**
```python
from auth_database import DatabaseAuth
from member_database import MemberDatabase
from add_books_db import BooksDatabase
from login_Page import LoginPage
from mysql_integration import get_mysql_connection
```

**New:**
```python
from models.auth_model import DatabaseAuth
from models.member_model import MemberDatabase
from models.book_model import BooksDatabase
from views.login_view import LoginPage
from config.database import get_mysql_connection
```

## How to Work with MVC

### Adding a New Feature

1. **Model (Data)** - Create or update model methods for data operations
2. **Controller (Logic)** - Create controller methods to handle business logic
3. **View (UI)** - Update view to call controller methods and display results

### Example: Adding a Book Search Feature

**1. Model (`models/book_model.py`):**
```python
def search_books(self, query, search_type='title'):
    # Database query to search books
    return results
```

**2. Controller (`controllers/book_controller.py`):**
```python
def search_books(self, query, search_type='all'):
    try:
        # Validate query
        if not query:
            return []
        
        # Call model
        results = self.model.search_books(query, search_type)
        return results
    except Exception as e:
        self.handle_error(e, "Search failed")
        return []
```

**3. View (`views/book_management_view.py`):**
```python
def on_search_clicked(self):
    query = self.search_input.text()
    
    # Call controller
    controller = BookController()
    results = controller.search_books(query)
    
    # Display results
    self.display_search_results(results)
```

## Benefits of MVC Architecture

1. **Separation of Concerns** - Each layer has a specific responsibility
2. **Maintainability** - Easy to locate and fix bugs
3. **Testability** - Each component can be tested independently
4. **Reusability** - Controllers and models can be reused across views
5. **Scalability** - Easy to add new features without affecting existing code
6. **Team Collaboration** - Multiple developers can work on different layers

## Best Practices

### Models
- Keep database logic in models only
- Use BaseModel for common operations
- Handle database errors gracefully
- Return consistent data structures

### Views
- Focus on UI/UX only
- Delegate business logic to controllers
- Keep views independent of data structure
- Use signals/slots for event handling

### Controllers
- Coordinate between models and views
- Implement business logic and validation
- Handle errors consistently
- Keep methods focused and single-purpose

### Configuration
- Store all settings in `config/settings.py`
- Never hardcode database credentials in code
- Use environment variables for sensitive data (future enhancement)

## Testing

With MVC architecture, testing becomes easier:

```python
# Test Model
def test_get_all_books():
    model = BooksDatabase()
    books = model.get_all_books()
    assert isinstance(books, list)

# Test Controller
def test_book_search():
    controller = BookController()
    results = controller.search_books("Python")
    assert len(results) > 0

# Test View (UI testing with Qt Test framework)
def test_login_form():
    view = LoginPage()
    assert view.username_input is not None
```

## Troubleshooting

### Import Errors

If you get import errors, ensure you're using the new module paths:
- `models.*` for database operations
- `views.*` for UI components
- `controllers.*` for business logic
- `config.*` for settings

### Database Connection Issues

All database connections now go through `config.database.get_mysql_connection()`. Ensure your database credentials in `config/settings.py` are correct.

## Future Enhancements

1. **Dependency Injection** - Pass controllers to views via constructor
2. **Service Layer** - Add service layer between controllers and models
3. **Repository Pattern** - Implement repository pattern for data access
4. **Unit Tests** - Add comprehensive unit tests for each layer
5. **API Layer** - Add REST API for external access
6. **Environment Config** - Use .env files for environment-specific settings

## Summary

The MVC refactoring makes LibTracker more:
- **Organized** - Clear structure and file locations
- **Maintainable** - Easy to update and fix
- **Scalable** - Simple to add new features
- **Professional** - Industry-standard architecture
- **Collaborative** - Better for team development

For questions or issues, refer to this document or check the inline code documentation.
