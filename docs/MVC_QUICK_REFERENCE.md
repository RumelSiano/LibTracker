# MVC Quick Reference Guide

## Quick Import Reference

### Models (Database Operations)

```python
# Authentication
from models.auth_model import DatabaseAuth
auth = DatabaseAuth()
user = auth.authenticate_user(username, password)

# Books
from models.book_model import BooksDatabase
books = BooksDatabase()
all_books = books.get_all_books()

# Members
from models.member_model import MemberDatabase
members = MemberDatabase()
all_members = members.get_all_members()

# Reports
from models.report_model import ReportsDatabase
reports = ReportsDatabase()
stats = reports.get_dashboard_statistics()

# Users
from models.user_model import UserDatabase
users = UserDatabase()
all_users = users.get_all_users()
```

### Controllers (Business Logic)

```python
# Authentication
from controllers.auth_controller import AuthController
auth_ctrl = AuthController()
user_data = auth_ctrl.login(username, password, role='admin')

# Books
from controllers.book_controller import BookController
book_ctrl = BookController()
books = book_ctrl.search_books("Python", "title")

# Members
from controllers.member_controller import MemberController
member_ctrl = MemberController()
member = member_ctrl.get_member_by_id("LIB001")

# Reports
from controllers.report_controller import ReportController
report_ctrl = ReportController()
dashboard = report_ctrl.get_dashboard_stats()

# Users
from controllers.user_controller import UserController
user_ctrl = UserController()
success = user_ctrl.add_user(user_data)

# Dashboard
from controllers.dashboard_controller import DashboardController
dash_ctrl = DashboardController()
data = dash_ctrl.get_dashboard_data()
```

### Views (UI Components)

```python
# Login
from views.login_view import LoginPage
login = LoginPage()
login.show()

# Admin Window
from views.admin_view import AdminWindow
admin = AdminWindow(user_data)
admin.show()

# Dashboard
from views.dashboard_view import DashboardPage
dashboard = DashboardPage()

# Book Management
from views.book_management_view import BookManagementPage
book_mgmt = BookManagementPage()

# Member Management
from views.member_management_view import MemberManagementPage
member_mgmt = MemberManagementPage()

# Reports
from views.reports_view import ReportsPage
reports = ReportsPage()

# User Management
from views.user_management_view import UserManagementPage
user_mgmt = UserManagementPage()
```

### Configuration

```python
# Database Connection
from config.database import get_mysql_connection
conn = get_mysql_connection()

# Settings
from config.settings import DATABASE_CONFIG, APP_NAME
from config import DEFAULT_BORROW_DAYS
```

## Common Patterns

### Creating a New Feature (Book Search Example)

#### 1. Model Method
```python
# In models/book_model.py
def search_books(self, query, search_type='all'):
    """Search books by various criteria"""
    if not self.connect():
        return []
    
    cursor = self.connection.cursor()
    
    if search_type == 'title':
        sql = "SELECT * FROM books WHERE title LIKE %s"
    elif search_type == 'author':
        sql = "SELECT * FROM books WHERE author LIKE %s"
    else:
        sql = "SELECT * FROM books WHERE title LIKE %s OR author LIKE %s"
    
    cursor.execute(sql, (f'%{query}%',) * sql.count('%s'))
    results = cursor.fetchall()
    cursor.close()
    self.close()
    
    return results
```

#### 2. Controller Method
```python
# In controllers/book_controller.py
def search_books(self, query, search_type='all'):
    """Search books with validation"""
    try:
        # Validate
        if not query or len(query) < 2:
            return []
        
        # Call model
        results = self.model.search_books(query, search_type)
        return results
        
    except Exception as e:
        self.handle_error(e, "Search failed")
        return []
```

#### 3. View Method
```python
# In views/book_management_view.py
def on_search_button_clicked(self):
    """Handle search button click"""
    query = self.search_input.text()
    search_type = self.search_type_combo.currentText()
    
    # Use controller
    from controllers.book_controller import BookController
    controller = BookController()
    results = controller.search_books(query, search_type)
    
    # Display
    self.populate_table(results)
```

## Directory Structure

```
project/
├── models/              # Data Layer
│   ├── auth_model.py
│   ├── book_model.py
│   ├── member_model.py
│   ├── report_model.py
│   └── user_model.py
│
├── views/               # UI Layer
│   ├── login_view.py
│   ├── admin_view.py
│   ├── dashboard_view.py
│   ├── book_management_view.py
│   ├── member_management_view.py
│   ├── reports_view.py
│   └── user_management_view.py
│
├── controllers/         # Logic Layer
│   ├── auth_controller.py
│   ├── book_controller.py
│   ├── member_controller.py
│   ├── report_controller.py
│   ├── user_controller.py
│   └── dashboard_controller.py
│
└── config/             # Configuration
    ├── settings.py
    └── database.py
```

## Migration Checklist

When updating old code:

- [ ] Change `from mysql_integration import` to `from config.database import`
- [ ] Change `from auth_database import` to `from models.auth_model import`
- [ ] Change `from member_database import` to `from models.member_model import`
- [ ] Change `from add_books_db import` to `from models.book_model import`
- [ ] Change `from login_Page import` to `from views.login_view import`
- [ ] Change `from admin_window import` to `from views.admin_view import`
- [ ] Change `from dashboard_page import` to `from views.dashboard_view import`
- [ ] Update any hardcoded database settings to use `config.settings`
- [ ] Consider using controllers instead of direct model access
- [ ] Test thoroughly after migration

## Naming Conventions

- **Models**: `*_model.py` (e.g., `book_model.py`)
- **Views**: `*_view.py` (e.g., `login_view.py`)
- **Controllers**: `*_controller.py` (e.g., `book_controller.py`)
- **Classes**: Keep original names (e.g., `BooksDatabase`, `LoginPage`)

## Best Practices

1. **Always use controllers in views** - Don't access models directly from views
2. **Keep business logic in controllers** - Views should only handle UI
3. **Keep data logic in models** - Controllers shouldn't write SQL
4. **Use BaseModel methods** - Leverage inheritance for common operations
5. **Handle errors in controllers** - Use `handle_error()` method
6. **Validate in controllers** - Use `validate_input()` method
7. **Configure centrally** - All settings in `config/settings.py`

## Troubleshooting

### Import Errors
```python
# If you get: ImportError: No module named 'mysql_integration'
# Solution: Update to:
from config.database import get_mysql_connection

# If you get: ImportError: No module named 'auth_database'
# Solution: Update to:
from models.auth_model import DatabaseAuth
```

### Database Connection Errors
```python
# Check config/settings.py has correct credentials
DATABASE_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'libtracker',
    'charset': 'utf8mb4'
}
```

### Compatibility Issues
```python
# For old code that hasn't been migrated, use:
from mvc_compatibility import *
# This provides backward compatibility
```

## Examples

### Example 1: User Login
```python
from controllers.auth_controller import AuthController

def handle_login(username, password):
    auth = AuthController()
    user_data = auth.login(username, password, role_required='admin')
    
    if user_data:
        print(f"Welcome {user_data['name']}")
        return True
    else:
        print("Login failed")
        return False
```

### Example 2: Add Book
```python
from controllers.book_controller import BookController

def add_new_book(title, author, isbn, category):
    book_ctrl = BookController()
    
    book_data = {
        'title': title,
        'author': author,
        'isbn': isbn,
        'category': category,
        'copies': 1,
        'available_copies': 1
    }
    
    success = book_ctrl.add_book(book_data)
    return success
```

### Example 3: Get Dashboard Data
```python
from controllers.dashboard_controller import DashboardController

def load_dashboard():
    dash = DashboardController()
    data = dash.get_dashboard_data()
    
    print(f"Total Books: {data['statistics']['total_books']}")
    print(f"Total Members: {data['statistics']['total_members']}")
    print(f"Active Borrowings: {data['statistics']['active_borrowings']}")
```

---

For detailed information, see [MVC_ARCHITECTURE.md](MVC_ARCHITECTURE.md)
