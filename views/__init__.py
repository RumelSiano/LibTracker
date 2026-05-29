"""
Views module for LibTracker
Exports all view classes for easy importing
"""

# Import view classes
try:
    from .login_view import LoginPage
except ImportError:
    LoginPage = None

try:
    from .admin_view import AdminWindow
except ImportError:
    AdminWindow = None

try:
    from .user_view import UserWindow
except ImportError:
    UserWindow = None

try:
    from .dashboard_view import DashboardPage
except ImportError:
    DashboardPage = None

try:
    from .book_management_view import BookManagementPage
except ImportError:
    BookManagementPage = None

try:
    from .member_management_view import MemberManagementPage
except ImportError:
    MemberManagementPage = None

try:
    from .reports_view import ReportsPage
except ImportError:
    ReportsPage = None

try:
    from .user_management_view import UserManagementPage
except ImportError:
    UserManagementPage = None

__all__ = [
    'LoginPage',
    'AdminWindow',
    'UserWindow',
    'DashboardPage',
    'BookManagementPage',
    'MemberManagementPage',
    'ReportsPage',
    'UserManagementPage'
]
