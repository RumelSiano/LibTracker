"""
LibTracker - Staff Window
Separate interface for staff users with limited access
"""
import sys
from PyQt6.QtWidgets import (QMainWindow, QApplication, QLabel, QListWidgetItem, QWidget, 
                            QGridLayout, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit,
                            QTextEdit, QComboBox, QSpinBox, QCheckBox, QFrame, QScrollArea,
                            QMessageBox, QTabWidget, QTableWidget, QTableWidgetItem,
                            QGroupBox, QFormLayout, QProgressBar, QSplitter, QHeaderView)
from PyQt6.QtCore import Qt, QSize, QTimer, QThread, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap, QFont, QColor, QPalette

# Import the UI class from the 'main_ui' module
from main_ui import Ui_MainWindow

# Import MySQL integration for session management
from config.database import get_mysql_connection
from config.ui_theme import DANGER, DANGER_BG, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
from controllers.auth_controller import AuthController

# Import the proper book management modules
try:
    from views.dashboard_view import DashboardPage
except ImportError:
    DashboardPage = lambda: QLabel("Dashboard Page - Loading...")

try:
    from views.book_management_view import BookManagementPage
except ImportError:
    BookManagementPage = lambda: QLabel("Book Management Page - Loading...")

try:
    from views.member_management_view import MemberManagementPage
except ImportError:
    MemberManagementPage = lambda: QLabel("Member Management Page - Loading...")

try:
    from views.fines_view import FineManagementView
except ImportError:
    FineManagementView = lambda: QLabel("Fines Management Page - Loading...")

class StaffWindow(QMainWindow):
    def __init__(self, user_data=None):
        super().__init__()
        
        # Store user session data
        self.current_user = user_data or {"name": "Staff User", "role": "staff", "id": "unknown"}
        self.auth_controller = AuthController()
        
        # Flag to prevent duplicate logout dialogs
        self.is_logging_out = False

        # Initialize the UI from the generated 'main_ui' class
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)

        # Set window properties
        self.setWindowIcon(QIcon("./icon/LibTracker logo(1).png"))
        self.setWindowTitle(f"LibTracker - Staff Portal ({self.current_user.get('name', 'Staff User')})")

        # Initialize UI elements
        self.title_label = self.ui.title_label
        self.title_label.setText("LibTracker")

        self.title_icon = self.ui.title_icon
        self.title_icon.setText("")
        self.title_icon.setPixmap(QPixmap("./icon/LibTracker logo (1).png"))
        self.title_icon.setScaledContents(True)

        self.side_menu = self.ui.listWidget
        self.side_menu.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.side_menu.setSpacing(0)
        
        self.side_menu_icon_only = self.ui.listWidget_icon_only
        self.side_menu_icon_only.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.side_menu_icon_only.setSpacing(0)
        self.side_menu_icon_only.hide()

        self.menu_btn = self.ui.menu_btn
        self.menu_btn.setText("")
        self.menu_btn.setIcon(QIcon("./icon/close.svg"))
        self.menu_btn.setIconSize(QSize(20, 20))
        self.menu_btn.setCheckable(True)
        self.menu_btn.setChecked(False)

        self.main_content = self.ui.stackedWidget

        # Define menu items for staff (limited access)
        self.menu_list = [
            {
                "name": "Dashboard",
                "icon": "./icon/dashboard.svg"
            },
            {
                "name": "Manage Books",
                "icon": "./icon/book_management.svg"
            },
            {
                "name": "Members",
                "icon": "./icon/customers.svg"
            },
            {
                "name": "Fines & Penalties",
                "icon": "./icon/reports.svg"
            },
        ]

        # Initialize the UI elements and slots
        self.init_list_widget()
        self.init_stackwidget()
        self.init_single_slot()
        
        # Initialize system monitoring
        self.setup_system_monitoring()
        
        # Ensure the menu starts in expanded state
        self.side_menu.show()
        self.side_menu_icon_only.hide()
        self.menu_btn.setChecked(False)

    def init_single_slot(self):
        # Connect signals and slots for menu button and side menu
        self.menu_btn.toggled['bool'].connect(self.side_menu.setHidden)
        self.menu_btn.toggled['bool'].connect(self.title_label.setHidden)
        self.menu_btn.toggled['bool'].connect(self.side_menu_icon_only.setVisible)
        self.menu_btn.toggled['bool'].connect(self.title_icon.setHidden)

        # Connect signals and slots for switching between menu items
        self.side_menu.currentRowChanged['int'].connect(self.handle_menu_selection)
        self.side_menu_icon_only.currentRowChanged['int'].connect(self.handle_menu_selection)
        self.side_menu.currentRowChanged['int'].connect(self.side_menu_icon_only.setCurrentRow)
        self.side_menu_icon_only.currentRowChanged['int'].connect(self.side_menu.setCurrentRow)
        self.menu_btn.toggled.connect(self.button_icon_change)

    def handle_menu_selection(self, index):
        # Handle menu selection, check if logout was selected
        total_menu_items = len(self.menu_list)
        if index == total_menu_items:  # Logout item is at the end
            self.logout()
        else:
            # Normal menu item, switch to corresponding page
            self.main_content.setCurrentIndex(index)
    
    def navigate_to_page(self, page_name):
        """Navigate to a specific page by name (used by dashboard quick actions)"""
        for i, menu in enumerate(self.menu_list):
            if menu.get("name") == page_name:
                self.main_content.setCurrentIndex(i)
                # Also update the side menu selection
                self.side_menu.setCurrentRow(i)
                self.side_menu_icon_only.setCurrentRow(i)
                break

    def init_list_widget(self):
        # Initialize the side menu and side menu with icons only
        self.side_menu_icon_only.clear()
        self.side_menu.clear()

        for menu in self.menu_list:
            # Set items for the side menu with icons only
            item = QListWidgetItem()
            item.setIcon(QIcon(menu.get("icon")))
            item.setSizeHint(QSize(40, 35))
            self.side_menu_icon_only.addItem(item)

            # Set items for the side menu with icons and text
            item_new = QListWidgetItem()
            item_new.setIcon(QIcon(menu.get("icon")))
            item_new.setText(menu.get("name"))
            item_new.setSizeHint(QSize(200, 35))
            self.side_menu.addItem(item_new)

        # Add logout item at the bottom with special styling
        logout_item_icon = QListWidgetItem()
        logout_item_icon.setIcon(QIcon("./icon/close.svg"))
        logout_item_icon.setSizeHint(QSize(40, 35))
        self.side_menu_icon_only.addItem(logout_item_icon)

        logout_item = QListWidgetItem()
        logout_item.setIcon(QIcon("./icon/close.svg"))
        logout_item.setText("Logout")
        logout_item.setSizeHint(QSize(200, 35))
        logout_item.setBackground(QColor(DANGER_BG))
        logout_item.setForeground(QColor(DANGER))
        self.side_menu.addItem(logout_item)

        # Set current row after all items are added
        if self.side_menu.count() > 0:
            self.side_menu.setCurrentRow(0)
        if self.side_menu_icon_only.count() > 0:
            self.side_menu_icon_only.setCurrentRow(0)

    def init_stackwidget(self):
        # Initialize the stack widget with content pages
        widget_list = self.main_content.findChildren(QWidget)
        for widget in widget_list:
            self.main_content.removeWidget(widget)

        # Add custom widgets for each menu item
        for menu in self.menu_list:
            text = menu.get("name")
            if text == "Dashboard":
                try:
                    page = DashboardPage()
                    # Connect dashboard navigation signals
                    page.navigate_to_books.connect(lambda: self.navigate_to_page("Manage Books"))
                    page.navigate_to_members.connect(lambda: self.navigate_to_page("Members"))
                except Exception as e:
                    print(f"Error loading Dashboard page: {e}")
                    page = self.create_placeholder_page(text)
            elif text == "Manage Books":
                try:
                    page = BookManagementPage()
                except Exception as e:
                    print(f"Error loading Book Management page: {e}")
                    page = self.create_placeholder_page(text)
            elif text == "Members":
                try:
                    page = MemberManagementPage()
                except Exception as e:
                    print(f"Error loading Members page: {e}")
                    page = self.create_placeholder_page(text)
            elif text == "Fines & Penalties":
                try:
                    page = FineManagementView()
                except Exception as e:
                    print(f"Error loading Fines page: {e}")
                    page = self.create_placeholder_page(text)
            else:
                page = self.create_placeholder_page(text)
            
            self.main_content.addWidget(page)

    def create_placeholder_page(self, page_name):
        """Create a placeholder page"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        label = QLabel(f"{page_name}")
        label.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        
        info = QLabel("This page is currently being loaded...")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)
        
        return widget

    def setup_system_monitoring(self):
        """Setup system monitoring and status updates"""
        self.system_timer = QTimer()
        self.system_timer.timeout.connect(self.update_system_status)
        self.system_timer.start(30000)  # Update every 30 seconds

    def update_system_status(self):
        """Update system status information"""
        try:
            # This could be expanded to check database connectivity,
            # system resources, pending notifications, etc.
            pass
        except Exception as e:
            print(f"System status update error: {e}")

    def button_icon_change(self, status):
        # Change the menu button icon based on its status
        if status:
            self.menu_btn.setIcon(QIcon("./icon/open.svg"))
        else:
            self.menu_btn.setIcon(QIcon("./icon/close.svg"))

    def logout(self):
        """Logout and return to login page"""
        # Prevent duplicate logout dialogs
        if self.is_logging_out:
            return
        
        self.is_logging_out = True
        
        try:
            # Show confirmation dialog
            reply = QMessageBox.question(
                self,
                "Confirm Logout",
                "Are you sure you want to logout?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            # Only logout if user confirms
            if reply == QMessageBox.StandardButton.Yes:
                self.log_user_activity("Logged out")
                self.hide()
                # Return to login page
                from views.login_view import LoginPage
                self.login_page = LoginPage()
                self.login_page.show()
            else:
                # Reset flag if user cancels
                self.is_logging_out = False
        except Exception as e:
            print(f"Logout error: {e}")
            self.is_logging_out = False
    
    def log_user_activity(self, activity):
        """Log user activity to database"""
        try:
            connection = get_mysql_connection("libtracker")
            cursor = connection.cursor()
            
            cursor.execute("""
                INSERT INTO activity_log (user_id, action_type, details)
                VALUES (%s, 'Logout', %s)
            """, (self.current_user.get('id'), activity))
            
            connection.commit()
            cursor.close()
            connection.close()
            
            print(f"User activity logged: {activity}")
        except Exception as e:
            print(f"Failed to log user activity: {e}")
    
    def closeEvent(self, event):
        """Handle window close event"""
        self.log_user_activity("Logged out")
        super().closeEvent(event)


if __name__ == '__main__':
    app = QApplication(sys.argv)

    # Load style file
    try:
        with open("style.qss") as f:
            style_str = f.read()
        app.setStyleSheet(style_str)
    except Exception as e:
        print(f"Could not load style.qss: {e}")

    window = StaffWindow()
    window.showMaximized()

    sys.exit(app.exec())
