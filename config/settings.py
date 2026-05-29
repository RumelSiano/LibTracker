"""
Configuration settings for LibTracker application
Centralizes database and application settings
"""

# Database Configuration
DATABASE_CONFIG = {
    'host': '127.0.0.1',  # Use 127.0.0.1 instead of localhost to force IPv4
    'user': 'root',
    'password': '',
    'database': 'libtracker',
    'charset': 'utf8mb4'
}

# Application Settings
APP_NAME = "LibTracker"
APP_VERSION = "2.0.0"

# UI Settings
DEFAULT_STYLE = "Fusion"
WINDOW_MIN_WIDTH = 1024
WINDOW_MIN_HEIGHT = 768

# Session Settings
SESSION_TIMEOUT = 3600  # 1 hour in seconds

# Borrowing Settings
DEFAULT_BORROW_DAYS = 14
MAX_BOOKS_PER_MEMBER = 5

# Fine/Penalty Settings
FINE_ENABLED = True
FINE_PER_DAY = 0.50  # Fine amount per day overdue
FINE_GRACE_PERIOD = 1  # Days before fines start
MAX_FINE_PER_BOOK = 50.00  # Maximum fine per book
FINE_CURRENCY = "₱"  # Currency symbol
AUTO_SUSPEND_THRESHOLD = 100.00  # Auto-suspend borrowing if fines exceed this amount
SUSPENSION_DAYS_OVERDUE = 30  # Suspend if book is X days overdue

# Member Settings
MEMBER_ID_PREFIX = "LIB"
MEMBER_ID_LENGTH = 8
