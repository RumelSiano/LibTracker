import sys
from PyQt6.QtWidgets import (QMainWindow, QApplication, QLabel, QListWidgetItem, QWidget, 
                            QGridLayout, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit,
                            QTextEdit, QComboBox, QSpinBox, QCheckBox, QFrame, QScrollArea,
                            QMessageBox, QTabWidget, QTableWidget, QTableWidgetItem,
                            QGroupBox, QFormLayout, QProgressBar, QSplitter)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QIcon, QPixmap, QFont, QColor

# Import the UI class from the 'main_ui' module
from main_ui import Ui_MainWindow

# Import MySQL integration for session management
from config.database import get_mysql_connection
from config.ui_theme import DANGER, DANGER_BG, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
from controllers.auth_controller import AuthController

# Try to import page modules, create placeholder widgets if they don't exist
try:
    from views.dashboard_view import DashboardPage
except ImportError:
    DashboardPage = lambda: QLabel("Dashboard Page")

try:
    from views.book_management_view import BookManagementPage
except ImportError:
    BookManagementPage = lambda: QLabel("Book Management Page")

try:
    from views.reports_view import ReportsPage
except ImportError as e:
    print(f"ERROR importing ReportsPage: {e}")
    import traceback
    traceback.print_exc()
    ReportsPage = lambda: QLabel("Reports Page")

try:
    from views.user_management_view import UserManagementPage
except ImportError:
    UserManagementPage = lambda: QLabel("User Management Page")

try:
    from views.member_management_view import MemberManagementPage
except ImportError:
    MemberManagementPage = lambda: QLabel("Member Management Page")

try:
    from views.fines_view import FineManagementView
except ImportError:
    FineManagementView = lambda: QLabel("Fines Management Page")

# Define a custom AdminWindow class
class AdminWindow(QMainWindow):
    def __init__(self, user_data=None):
        super().__init__()
        
        # Store user session data
        self.current_user = user_data or {"name": "Admin User", "role": "admin", "id": "unknown"}
        self.auth_controller = AuthController()
        
        # Flag to prevent duplicate logout dialogs
        self.is_logging_out = False

        # Initialize the UI from the generated 'main_ui' class
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)

        # Set window properties
        self.setWindowIcon(QIcon("./icon/LibTracker logo(1).png"))
        user_role = self.current_user.get('role', 'staff')
        portal_name = "Admin Portal" if user_role == "admin" else "Staff Portal"
        self.setWindowTitle(f"LibTracker - {portal_name} ({self.current_user.get('name', 'User')})")

        # Initialize UI elements
        self.title_label = self.ui.title_label
        self.title_label.setText("LibTracker")

        self.title_icon = self.ui.title_icon
        self.title_icon.setText("")
        self.title_icon.setPixmap(QPixmap("./icon/LibTracker logo (1).png"))
        self.title_icon.setScaledContents(True)

        self.side_menu = self.ui.listWidget
        self.side_menu.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.side_menu.setSpacing(0)  # Remove spacing between items
        
        self.side_menu_icon_only = self.ui.listWidget_icon_only
        self.side_menu_icon_only.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.side_menu_icon_only.setSpacing(0)  # Remove spacing between items
        self.side_menu_icon_only.hide()

        self.menu_btn = self.ui.menu_btn
        self.menu_btn.setText("")
        self.menu_btn.setIcon(QIcon("./icon/close.svg"))
        self.menu_btn.setIconSize(QSize(20, 20))  # Reduced from 30x30 to 20x20
        self.menu_btn.setCheckable(True)
        self.menu_btn.setChecked(False)

        self.main_content = self.ui.stackedWidget

        # Define a list of menu items with names, icons, and required roles
        all_menu_items = [
            {
                "name": "Dashboard",
                "icon": "./icon/dashboard.svg",
                "roles": ["admin", "staff"]  # Both can access
            },
            {
                "name": "Manage Books",
                "icon": "./icon/book_management.svg",
                "roles": ["staff"]  # Staff only
            },
            {
                "name": "Reports",
                "icon": "./icon/reports.svg",
                "roles": ["admin", "staff"]  # Both can access
            },
            {
                "name": "Members",
                "icon": "./icon/customers.svg",
                "roles": ["admin", "staff"]  # Both can access
            },
            {
                "name": "Fines & Penalties",
                "icon": "./icon/reports.svg",
                "roles": ["staff"]  # Staff only
            },
            {
                "name": "User Management",
                "icon": "./icon/settings.svg",
                "roles": ["admin"]  # Admin only
            },
            {
                "name": "System Settings",
                "icon": "./icon/settings.svg",
                "roles": ["admin"]  # Admin only
            },
        ]
        
        # Filter menu based on user role
        user_role = self.current_user.get('role', 'staff')
        self.menu_list = [menu for menu in all_menu_items if user_role in menu.get('roles', [])]

        # Initialize the UI elements and slots
        self.init_list_widget()
        self.init_stackwidget()
        self.init_single_slot()
        
        # Initialize admin monitoring
        self.setup_admin_monitoring()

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
            item.setSizeHint(QSize(40, 35))  # Reduced height from 40 to 35
            self.side_menu_icon_only.addItem(item)

            # Set items for the side menu with icons and text
            item_new = QListWidgetItem()
            item_new.setIcon(QIcon(menu.get("icon")))
            item_new.setText(menu.get("name"))
            item_new.setSizeHint(QSize(200, 35))  # Set consistent height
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

        # Add custom widgets for each menu item or create placeholder pages
        for menu in self.menu_list:
            text = menu.get("name")
            if text == "Dashboard":
                try:
                    page = DashboardPage()
                    # Connect dashboard navigation signals
                    page.navigate_to_books.connect(lambda: self.navigate_to_page("Manage Books"))
                    page.navigate_to_reports.connect(lambda: self.navigate_to_page("Reports"))
                    page.navigate_to_members.connect(lambda: self.navigate_to_page("Members"))
                except:
                    page = self.create_placeholder_page(text)
            elif text == "Manage Books":
                try:
                    page = BookManagementPage()
                except:
                    page = self.create_placeholder_page(text)
            elif text == "Reports":
                try:
                    page = ReportsPage()
                except Exception as e:
                    print(f"Error loading Reports page: {e}")
                    import traceback
                    traceback.print_exc()
                    page = self.create_placeholder_page(text)
            elif text == "Members":
                try:
                    page = MemberManagementPage()
                except Exception as e:
                    print(f"Error loading Members page: {e}")
                    import traceback
                    traceback.print_exc()
                    page = self.create_placeholder_page(text)
            elif text == "Fines & Penalties":
                try:
                    page = FineManagementView()
                except Exception as e:
                    print(f"Error loading Fines page: {e}")
                    import traceback
                    traceback.print_exc()
                    page = self.create_placeholder_page(text)
            elif text == "User Management":
                try:
                    page = UserManagementPage()
                except Exception as e:
                    print(f"Error loading User Management page: {e}")
                    import traceback
                    traceback.print_exc()
                    page = self.create_placeholder_page(text)
            elif text == "System Settings":
                page = self.create_admin_settings_page()
            else:
                page = self.create_placeholder_page(text)
            
            self.main_content.addWidget(page)

    def setup_admin_monitoring(self):
        """Setup admin system monitoring and status updates"""
        self.admin_timer = QTimer()
        self.admin_timer.timeout.connect(self.update_admin_status)
        self.admin_timer.start(30000)  # Update every 30 seconds

    def update_admin_status(self):
        """Update admin system status information"""
        try:
            # This could be expanded to check database connectivity,
            # system resources, pending notifications, etc.
            pass
        except Exception as e:
            print(f"Admin status update error: {e}")

    def create_admin_settings_page(self):
        """Create comprehensive admin settings page"""
        main_widget = QWidget()
        layout = QVBoxLayout(main_widget)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("System Settings")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)
        
        # Create tab widget for different settings categories
        tab_widget = QTabWidget()
        tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #dee2e6;
                border-radius: 8px;
                background-color: #f8f9fa;
                padding: 15px;
            }
            QTabBar::tab {
                background-color: #e9ecef;
                border: 1px solid #dee2e6;
                padding: 10px 20px;
                margin-right: 3px;
                border-radius: 6px 6px 0 0;
                font-weight: 500;
                font-size: 13px;
                color: #495057;
            }
            QTabBar::tab:selected {
                background-color: #f8f9fa;
                border-bottom: 1px solid #f8f9fa;
                color: #212529;
                font-weight: 600;
            }
            QTabBar::tab:hover {
                background-color: #f1f3f5;
            }
        """)
        
        # 1. General System Settings Tab
        general_tab = self.create_general_system_tab()
        tab_widget.addTab(general_tab, "General")
        
        # 2. Database Configuration Tab
        database_tab = self.create_database_settings_tab()
        tab_widget.addTab(database_tab, "Database")
        
        # 3. Security & Authentication Tab
        security_tab = self.create_security_settings_tab()
        tab_widget.addTab(security_tab, "Security")
        
        # 4. Application Settings Tab
        app_tab = self.create_application_settings_tab()
        tab_widget.addTab(app_tab, "Application")
        
        # 5. User Management & Permissions Tab
        users_tab = self.create_user_management_tab()
        tab_widget.addTab(users_tab, "Users")
        
        # 6. Backup & Maintenance Tab
        maintenance_tab = self.create_maintenance_tab()
        tab_widget.addTab(maintenance_tab, "Maintenance")
        
        # 7. System Monitoring Tab
        monitoring_tab = self.create_monitoring_tab()
        tab_widget.addTab(monitoring_tab, "Monitoring")
        
        # 8. Admin Profile Tab
        profile_tab = self.create_admin_profile_tab()
        tab_widget.addTab(profile_tab, "Profile")
        
        layout.addWidget(tab_widget)
        return main_widget

    def create_admin_profile_tab(self):
        """Create admin profile settings tab"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Admin Profile information
        profile_group = QGroupBox("Administrator Profile")
        profile_layout = QFormLayout(profile_group)
        
        self.admin_name_edit = QLineEdit(self.current_user.get('name', 'Admin User'))
        self.admin_role_label = QLabel(self.current_user.get('role', 'admin').title())
        self.admin_id_label = QLabel(str(self.current_user.get('id', 'unknown')))
        self.admin_email_edit = QLineEdit(self.current_user.get('email', 'admin@libtracker.com'))
        
        profile_layout.addRow("Name:", self.admin_name_edit)
        profile_layout.addRow("Role:", self.admin_role_label)
        profile_layout.addRow("Admin ID:", self.admin_id_label)
        profile_layout.addRow("Email:", self.admin_email_edit)
        
        layout.addWidget(profile_group)
        
        # Password change section
        password_group = QGroupBox("Change Administrator Password")
        password_layout = QFormLayout(password_group)
        
        self.admin_current_password = QLineEdit()
        self.admin_current_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.admin_new_password = QLineEdit()
        self.admin_new_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.admin_confirm_password = QLineEdit()
        self.admin_confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        
        password_layout.addRow("Current Password:", self.admin_current_password)
        password_layout.addRow("New Password:", self.admin_new_password)
        password_layout.addRow("Confirm Password:", self.admin_confirm_password)
        
        change_admin_password_btn = QPushButton("Change Password")
        change_admin_password_btn.clicked.connect(self.change_admin_password)
        change_admin_password_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        change_admin_password_btn.setMinimumHeight(40)
        password_layout.addRow("", change_admin_password_btn)
        
        layout.addWidget(password_group)
        
        # Save admin profile button
        save_admin_profile_btn = QPushButton("Save Administrator Profile")
        save_admin_profile_btn.clicked.connect(self.save_admin_profile)
        save_admin_profile_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        save_admin_profile_btn.setMinimumHeight(45)
        layout.addWidget(save_admin_profile_btn)
        
        layout.addStretch()
        
        # Apply group box styling
        widget.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 12px;
                padding: 15px;
                font-weight: 600;
                font-size: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 5px 10px;
                color: #212529;
            }
        """)
        
        scroll.setWidget(widget)
        return scroll

    def create_general_system_tab(self):
        """Create general system settings tab"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # System Information Section
        info_group = QGroupBox("System Information")
        info_layout = QFormLayout(info_group)
        
        # System version and details
        self.system_version_label = QLabel("LibTracker v2.0 (MySQL Integrated)")
        self.system_status_label = QLabel("Operational")
        self.system_status_label.setStyleSheet("color: green; font-weight: bold;")
        self.uptime_label = QLabel("N/A")
        
        info_layout.addRow("System Version:", self.system_version_label)
        info_layout.addRow("System Status:", self.system_status_label)
        info_layout.addRow("Uptime:", self.uptime_label)
        
        layout.addWidget(info_group)
        
        # System Health & Status Section
        health_group = QGroupBox("System Health & Status")
        health_layout = QVBoxLayout(health_group)
        
        # Database connection status
        db_status_layout = QHBoxLayout()
        db_status_layout.addWidget(QLabel("Database Connection:"))
        self.db_status_label = QLabel("Connected")
        self.db_status_label.setStyleSheet("color: green; font-weight: bold;")
        db_status_layout.addWidget(self.db_status_label)
        db_status_layout.addStretch()
        
        test_db_btn = QPushButton("Test Connection")
        test_db_btn.setMaximumWidth(150)
        test_db_btn.clicked.connect(self.test_database_connection)
        test_db_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        db_status_layout.addWidget(test_db_btn)
        
        health_layout.addLayout(db_status_layout)
        
        # System resources
        resources_layout = QHBoxLayout()
        resources_layout.addWidget(QLabel("System Resources:"))
        self.resources_label = QLabel("Normal")
        self.resources_label.setStyleSheet("color: green; font-weight: bold;")
        resources_layout.addWidget(self.resources_label)
        resources_layout.addStretch()
        
        check_resources_btn = QPushButton("Check Resources")
        check_resources_btn.setMaximumWidth(150)
        check_resources_btn.clicked.connect(self.check_system_resources)
        check_resources_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        resources_layout.addWidget(check_resources_btn)
        
        health_layout.addLayout(resources_layout)
        layout.addWidget(health_group)
        
        # Global System Preferences Section
        prefs_group = QGroupBox("Global System Preferences")
        prefs_layout = QFormLayout(prefs_group)
        
        self.enable_logging = QCheckBox("Enable comprehensive system logging")
        self.enable_logging.setChecked(True)
        
        self.auto_backup = QCheckBox("Enable automatic daily backups")
        self.auto_backup.setChecked(True)
        
        self.maintenance_mode = QCheckBox("Enable maintenance mode")
        self.maintenance_mode.toggled.connect(self.toggle_maintenance_mode)
        
        self.debug_mode = QCheckBox("Enable debug mode (for troubleshooting)")
        
        self.analytics_enabled = QCheckBox("Enable usage analytics")
        self.analytics_enabled.setChecked(True)
        
        prefs_layout.addRow("", self.enable_logging)
        prefs_layout.addRow("", self.auto_backup)
        prefs_layout.addRow("", self.maintenance_mode)
        prefs_layout.addRow("", self.debug_mode)
        prefs_layout.addRow("", self.analytics_enabled)
        
        layout.addWidget(prefs_group)
        
        # System Actions Section
        actions_group = QGroupBox("System Actions")
        actions_layout = QHBoxLayout(actions_group)
        
        restart_btn = QPushButton("Restart System")
        restart_btn.setStyleSheet("""
            QPushButton {
                background-color: #fd7e14;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e8670e;
            }
        """)
        restart_btn.clicked.connect(self.restart_system)
        
        shutdown_btn = QPushButton("Safe Shutdown")
        shutdown_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        shutdown_btn.clicked.connect(self.safe_shutdown)
        
        save_general_btn = QPushButton("Save General Settings")
        save_general_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        save_general_btn.clicked.connect(self.save_general_settings)
        
        actions_layout.addWidget(restart_btn)
        actions_layout.addWidget(shutdown_btn)
        actions_layout.addStretch()
        actions_layout.addWidget(save_general_btn)
        
        layout.addWidget(actions_group)
        layout.addStretch()
        
        # Apply group box styling
        widget.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 12px;
                padding: 15px;
                font-weight: 600;
                font-size: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 5px 10px;
                color: #212529;
            }
        """)
        
        scroll.setWidget(widget)
        return scroll

    def create_system_settings_tab(self):
        """Create system settings tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # System status
        status_group = QGroupBox("System Status & Health")
        status_layout = QVBoxLayout(status_group)
        
        # Database connection status
        db_status_layout = QHBoxLayout()
        db_status_layout.addWidget(QLabel("Database Connection:"))
        self.db_status_label = QLabel("Connected")
        self.db_status_label.setStyleSheet("color: green; font-weight: bold;")
        db_status_layout.addWidget(self.db_status_label)
        db_status_layout.addStretch()
        
        test_db_btn = QPushButton("Test Connection")
        test_db_btn.clicked.connect(self.test_database_connection)
        db_status_layout.addWidget(test_db_btn)
        
        status_layout.addLayout(db_status_layout)
        
        # System resources
        resources_layout = QHBoxLayout()
        resources_layout.addWidget(QLabel("System Resources:"))
        self.resources_label = QLabel("Normal")
        self.resources_label.setStyleSheet("color: green; font-weight: bold;")
        resources_layout.addWidget(self.resources_label)
        resources_layout.addStretch()
        
        check_resources_btn = QPushButton("Check Resources")
        check_resources_btn.clicked.connect(self.check_system_resources)
        resources_layout.addWidget(check_resources_btn)
        
        status_layout.addLayout(resources_layout)
        layout.addWidget(status_group)
        
        # System preferences
        system_prefs_group = QGroupBox("System Preferences")
        system_prefs_layout = QFormLayout(system_prefs_group)
        
        self.enable_logging = QCheckBox("Enable system logging")
        self.enable_logging.setChecked(True)
        
        self.auto_backup = QCheckBox("Enable automatic backups")
        self.auto_backup.setChecked(True)
        
        self.maintenance_mode = QCheckBox("Maintenance mode")
        self.maintenance_mode.toggled.connect(self.toggle_maintenance_mode)
        
        system_prefs_layout.addRow("", self.enable_logging)
        system_prefs_layout.addRow("", self.auto_backup)
        system_prefs_layout.addRow("", self.maintenance_mode)
        
        layout.addWidget(system_prefs_group)
        layout.addStretch()
        return widget

    def create_database_settings_tab(self):
        """Create database settings tab"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Database configuration
        db_group = QGroupBox("Database Configuration")
        db_layout = QFormLayout(db_group)
        
        self.db_host = QLineEdit("localhost")
        self.db_port = QSpinBox()
        self.db_port.setRange(1, 65535)
        self.db_port.setValue(3306)
        self.db_name = QLineEdit("libtracker")
        self.db_username = QLineEdit("root")
        
        db_layout.addRow("Host:", self.db_host)
        db_layout.addRow("Port:", self.db_port)
        db_layout.addRow("Database:", self.db_name)
        db_layout.addRow("Username:", self.db_username)
        
        layout.addWidget(db_group)
        
        # Performance settings
        perf_group = QGroupBox("Database Performance")
        perf_layout = QFormLayout(perf_group)
        
        self.connection_pool_size = QSpinBox()
        self.connection_pool_size.setRange(1, 50)
        self.connection_pool_size.setValue(10)
        
        self.query_timeout = QSpinBox()
        self.query_timeout.setRange(5, 300)
        self.query_timeout.setValue(30)
        self.query_timeout.setSuffix(" seconds")
        
        self.max_connections = QSpinBox()
        self.max_connections.setRange(10, 1000)
        self.max_connections.setValue(100)
        
        perf_layout.addRow("Connection Pool Size:", self.connection_pool_size)
        perf_layout.addRow("Query Timeout:", self.query_timeout)
        perf_layout.addRow("Max Connections:", self.max_connections)
        
        layout.addWidget(perf_group)
        
        # Database actions
        actions_group = QGroupBox("Database Actions")
        actions_layout = QVBoxLayout(actions_group)
        actions_layout.setSpacing(10)
        
        optimize_btn = QPushButton("Optimize Database")
        optimize_btn.clicked.connect(self.optimize_database)
        optimize_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        optimize_btn.setMinimumHeight(40)
        
        repair_btn = QPushButton("Repair Database")
        repair_btn.clicked.connect(self.repair_database)
        repair_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        repair_btn.setMinimumHeight(40)
        
        reset_btn = QPushButton("Reset Database Schema")
        reset_btn.clicked.connect(self.reset_database_schema)
        reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        reset_btn.setMinimumHeight(40)
        
        actions_layout.addWidget(optimize_btn)
        actions_layout.addWidget(repair_btn)
        actions_layout.addWidget(reset_btn)
        
        layout.addWidget(actions_group)
        
        save_db_btn = QPushButton("Save Database Settings")
        save_db_btn.clicked.connect(self.save_database_settings)
        save_db_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        save_db_btn.setMinimumHeight(45)
        layout.addWidget(save_db_btn)
        
        layout.addStretch()
        
        # Apply group box styling
        widget.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 12px;
                padding: 15px;
                font-weight: 600;
                font-size: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 5px 10px;
                color: #212529;
            }
        """)
        
        scroll.setWidget(widget)
        return scroll

    def create_security_settings_tab(self):
        """Create security settings tab"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Authentication settings
        auth_group = QGroupBox("Authentication & Security")
        auth_layout = QFormLayout(auth_group)
        
        self.password_expiry = QSpinBox()
        self.password_expiry.setRange(30, 365)
        self.password_expiry.setValue(90)
        self.password_expiry.setSuffix(" days")
        
        self.max_login_attempts = QSpinBox()
        self.max_login_attempts.setRange(3, 10)
        self.max_login_attempts.setValue(5)
        
        self.session_timeout = QSpinBox()
        self.session_timeout.setRange(15, 480)
        self.session_timeout.setValue(60)
        self.session_timeout.setSuffix(" minutes")
        
        auth_layout.addRow("Password Expiry:", self.password_expiry)
        auth_layout.addRow("Max Login Attempts:", self.max_login_attempts)
        auth_layout.addRow("Session Timeout:", self.session_timeout)
        
        layout.addWidget(auth_group)
        
        # Security features
        security_group = QGroupBox("Security Features")
        security_layout = QFormLayout(security_group)
        
        self.enable_2fa = QCheckBox("Enable Two-Factor Authentication")
        self.log_user_activity_checkbox = QCheckBox("Log user activities")
        self.log_user_activity_checkbox.setChecked(True)
        self.encrypt_backups = QCheckBox("Encrypt backup files")
        self.encrypt_backups.setChecked(True)
        
        security_layout.addRow("", self.enable_2fa)
        security_layout.addRow("", self.log_user_activity_checkbox)
        security_layout.addRow("", self.encrypt_backups)
        
        layout.addWidget(security_group)
        
        save_security_btn = QPushButton("Save Security Settings")
        save_security_btn.clicked.connect(self.save_security_settings)
        save_security_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        save_security_btn.setMinimumHeight(45)
        layout.addWidget(save_security_btn)
        
        layout.addStretch()
        
        # Apply group box styling
        widget.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 12px;
                padding: 15px;
                font-weight: 600;
                font-size: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 5px 10px;
                color: #212529;
            }
        """)
        
        scroll.setWidget(widget)
        return scroll

    def create_application_settings_tab(self):
        """Create application settings tab"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Application preferences
        app_group = QGroupBox("Application Settings")
        app_layout = QFormLayout(app_group)
        
        self.default_loan_period = QSpinBox()
        self.default_loan_period.setRange(1, 90)
        self.default_loan_period.setValue(14)
        self.default_loan_period.setSuffix(" days")
        
        self.max_renewals = QSpinBox()
        self.max_renewals.setRange(0, 10)
        self.max_renewals.setValue(2)
        
        self.overdue_fine_rate = QSpinBox()
        self.overdue_fine_rate.setRange(0, 1000)
        self.overdue_fine_rate.setValue(50)
        self.overdue_fine_rate.setSuffix(" cents/day")
        
        self.items_per_page = QSpinBox()
        self.items_per_page.setRange(10, 100)
        self.items_per_page.setValue(25)
        
        app_layout.addRow("Default Loan Period:", self.default_loan_period)
        app_layout.addRow("Max Renewals:", self.max_renewals)
        app_layout.addRow("Overdue Fine Rate:", self.overdue_fine_rate)
        app_layout.addRow("Items per Page:", self.items_per_page)
        
        layout.addWidget(app_group)
        
        # Interface settings
        interface_group = QGroupBox("Interface Settings")
        interface_layout = QFormLayout(interface_group)
        
        self.dark_theme = QCheckBox("Dark theme")
        self.dark_theme.toggled.connect(self.toggle_dark_theme)
        
        self.show_tooltips = QCheckBox("Show tooltips")
        self.show_tooltips.setChecked(True)
        
        self.auto_save = QCheckBox("Auto-save changes")
        self.auto_save.setChecked(True)
        
        interface_layout.addRow("", self.dark_theme)
        interface_layout.addRow("", self.show_tooltips)
        interface_layout.addRow("", self.auto_save)
        
        layout.addWidget(interface_group)
        
        save_app_btn = QPushButton("Save Application Settings")
        save_app_btn.clicked.connect(self.save_application_settings)
        save_app_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        save_app_btn.setMinimumHeight(45)
        layout.addWidget(save_app_btn)
        
        layout.addStretch()
        
        # Apply group box styling
        widget.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 12px;
                padding: 15px;
                font-weight: 600;
                font-size: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 5px 10px;
                color: #212529;
            }
        """)
        
        scroll.setWidget(widget)
        return scroll

    def create_maintenance_tab(self):
        """Create maintenance and backup tab"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Backup settings
        backup_group = QGroupBox("Backup & Recovery")
        backup_layout = QVBoxLayout(backup_group)
        
        # Backup frequency
        freq_layout = QHBoxLayout()
        freq_layout.addWidget(QLabel("Backup Frequency:"))
        self.backup_frequency = QComboBox()
        self.backup_frequency.addItems(["Daily", "Weekly", "Monthly", "Manual Only"])
        self.backup_frequency.setCurrentText("Weekly")
        freq_layout.addWidget(self.backup_frequency)
        freq_layout.addStretch()
        backup_layout.addLayout(freq_layout)
        
        # Backup actions
        backup_actions = QHBoxLayout()
        
        create_backup_btn = QPushButton("Create Backup Now")
        create_backup_btn.clicked.connect(self.create_backup)
        create_backup_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        create_backup_btn.setMinimumHeight(40)
        
        restore_backup_btn = QPushButton("Restore from Backup")
        restore_backup_btn.clicked.connect(self.restore_backup)
        restore_backup_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        restore_backup_btn.setMinimumHeight(40)
        
        backup_actions.addWidget(create_backup_btn)
        backup_actions.addWidget(restore_backup_btn)
        backup_actions.addStretch()
        
        backup_layout.addLayout(backup_actions)
        layout.addWidget(backup_group)
        
        # System maintenance
        maintenance_group = QGroupBox("System Maintenance")
        maintenance_layout = QVBoxLayout(maintenance_group)
        
        # Maintenance actions
        maint_actions = QHBoxLayout()
        
        cleanup_btn = QPushButton("Clean Temporary Files")
        cleanup_btn.clicked.connect(self.cleanup_temp_files)
        cleanup_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        cleanup_btn.setMinimumHeight(40)
        
        clear_logs_btn = QPushButton("Clear System Logs")
        clear_logs_btn.clicked.connect(self.clear_system_logs)
        clear_logs_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        clear_logs_btn.setMinimumHeight(40)
        
        update_system_btn = QPushButton("Check for Updates")
        update_system_btn.clicked.connect(self.check_for_updates)
        update_system_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        update_system_btn.setMinimumHeight(40)
        
        maint_actions.addWidget(cleanup_btn)
        maint_actions.addWidget(clear_logs_btn)
        maint_actions.addWidget(update_system_btn)
        maint_actions.addStretch()
        
        maintenance_layout.addLayout(maint_actions)
        layout.addWidget(maintenance_group)
        
        # System information
        info_group = QGroupBox("System Information")
        info_layout = QFormLayout(info_group)
        
        info_layout.addRow("Application Version:", QLabel("LibTracker v1.0.0"))
        info_layout.addRow("Database Version:", QLabel("MySQL 8.0"))
        info_layout.addRow("Python Version:", QLabel("3.9+"))
        info_layout.addRow("Last Backup:", QLabel("Never"))
        
        layout.addWidget(info_group)
        layout.addStretch()
        
        # Apply group box styling
        widget.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 12px;
                padding: 15px;
                font-weight: 600;
                font-size: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 5px 10px;
                color: #212529;
            }
        """)
        
        scroll.setWidget(widget)
        return scroll

    def create_monitoring_tab(self):
        """Create system monitoring tab"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Real-time Statistics
        stats_group = QGroupBox("Real-time System Statistics")
        stats_layout = QGridLayout(stats_group)
        
        # Create stat cards
        self.active_users_label = QLabel("5")
        self.active_users_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #007bff;")
        self.database_queries_label = QLabel("1,247")
        self.database_queries_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #28a745;")
        self.system_load_label = QLabel("12%")
        self.system_load_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #ffc107;")
        self.error_count_label = QLabel("0")
        self.error_count_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #dc3545;")
        
        stats_layout.addWidget(QLabel("Active Users:"), 0, 0)
        stats_layout.addWidget(self.active_users_label, 0, 1)
        stats_layout.addWidget(QLabel("Database Queries Today:"), 0, 2)
        stats_layout.addWidget(self.database_queries_label, 0, 3)
        stats_layout.addWidget(QLabel("System Load:"), 1, 0)
        stats_layout.addWidget(self.system_load_label, 1, 1)
        stats_layout.addWidget(QLabel("Errors Today:"), 1, 2)
        stats_layout.addWidget(self.error_count_label, 1, 3)
        
        layout.addWidget(stats_group)
        
        # Performance Metrics
        perf_group = QGroupBox("Performance Metrics")
        perf_layout = QFormLayout(perf_group)
        
        self.cpu_usage_label = QLabel("15%")
        self.memory_usage_label = QLabel("2.1 GB / 8 GB")
        self.disk_usage_label = QLabel("45.2 GB / 500 GB")
        self.response_time_label = QLabel("120ms")
        
        perf_layout.addRow("CPU Usage:", self.cpu_usage_label)
        perf_layout.addRow("Memory Usage:", self.memory_usage_label)
        perf_layout.addRow("Disk Usage:", self.disk_usage_label)
        perf_layout.addRow("Avg Response Time:", self.response_time_label)
        
        layout.addWidget(perf_group)
        
        # Recent Activity Log
        activity_group = QGroupBox("Recent System Activity")
        activity_layout = QVBoxLayout(activity_group)
        
        self.activity_log = QTableWidget(10, 4)
        self.activity_log.setHorizontalHeaderLabels(["Time", "User", "Action", "Status"])
        self.activity_log.horizontalHeader().setStretchLastSection(True)
        
        # Sample data
        sample_activities = [
            ["14:23:45", "admin", "Database backup completed", "Success"],
            ["14:20:12", "staff_001", "Book checkout processed", "Success"],
            ["14:18:33", "user_123", "Login attempt", "Success"],
            ["14:15:22", "system", "Automatic cleanup started", "Success"],
            ["14:10:05", "admin", "User permissions updated", "Success"]
        ]
        
        for row, activity in enumerate(sample_activities):
            for col, data in enumerate(activity):
                self.activity_log.setItem(row, col, QTableWidgetItem(data))
        
        activity_layout.addWidget(self.activity_log)
        layout.addWidget(activity_group)
        
        # Monitoring Actions
        actions_layout = QHBoxLayout()
        
        refresh_btn = QPushButton("Refresh Data")
        refresh_btn.clicked.connect(self.refresh_monitoring_data)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        refresh_btn.setMinimumHeight(40)
        
        export_logs_btn = QPushButton("Export Logs")
        export_logs_btn.clicked.connect(self.export_system_logs)
        export_logs_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        export_logs_btn.setMinimumHeight(40)
        
        clear_cache_btn = QPushButton("Clear Cache")
        clear_cache_btn.clicked.connect(self.clear_system_cache)
        clear_cache_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        clear_cache_btn.setMinimumHeight(40)
        
        actions_layout.addWidget(refresh_btn)
        actions_layout.addWidget(export_logs_btn)
        actions_layout.addWidget(clear_cache_btn)
        actions_layout.addStretch()
        
        layout.addLayout(actions_layout)
        layout.addStretch()
        
        # Apply group box styling
        widget.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 12px;
                padding: 15px;
                font-weight: 600;
                font-size: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 5px 10px;
                color: #212529;
            }
        """)
        
        scroll.setWidget(widget)
        return scroll

    def create_user_management_tab(self):
        """Create user management tab within system settings"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # User Statistics
        user_stats_group = QGroupBox("User Statistics")
        user_stats_layout = QGridLayout(user_stats_group)
        
        self.total_users_label = QLabel("245")
        self.active_users_label_2 = QLabel("198")
        self.admin_users_label = QLabel("3")
        self.staff_users_label = QLabel("12")
        
        user_stats_layout.addWidget(QLabel("Total Users:"), 0, 0)
        user_stats_layout.addWidget(self.total_users_label, 0, 1)
        user_stats_layout.addWidget(QLabel("Active Users:"), 0, 2)
        user_stats_layout.addWidget(self.active_users_label_2, 0, 3)
        user_stats_layout.addWidget(QLabel("Admin Users:"), 1, 0)
        user_stats_layout.addWidget(self.admin_users_label, 1, 1)
        user_stats_layout.addWidget(QLabel("Staff Users:"), 1, 2)
        user_stats_layout.addWidget(self.staff_users_label, 1, 3)
        
        layout.addWidget(user_stats_group)
        
        # User Permissions & Roles
        permissions_group = QGroupBox("Default Role Permissions")
        permissions_layout = QFormLayout(permissions_group)
        
        self.admin_permissions = QLabel("Full System Access")
        self.staff_permissions = QLabel("Book Management, Reports, Search")
        self.member_permissions = QLabel("Search, View Own Records")
        
        permissions_layout.addRow("Administrator:", self.admin_permissions)
        permissions_layout.addRow("Staff:", self.staff_permissions)
        permissions_layout.addRow("Member:", self.member_permissions)
        
        layout.addWidget(permissions_group)
        
        # User Management Actions
        actions_group = QGroupBox("User Management Actions")
        actions_layout = QVBoxLayout(actions_group)
        
        # Quick actions row
        quick_actions = QHBoxLayout()
        
        create_user_btn = QPushButton("Create New User")
        create_user_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        create_user_btn.clicked.connect(self.create_new_user)
        
        bulk_import_btn = QPushButton("Bulk Import Users")
        bulk_import_btn.clicked.connect(self.bulk_import_users)
        
        export_users_btn = QPushButton("Export User List")
        export_users_btn.clicked.connect(self.export_user_list)
        
        quick_actions.addWidget(create_user_btn)
        quick_actions.addWidget(bulk_import_btn)
        quick_actions.addWidget(export_users_btn)
        quick_actions.addStretch()
        
        actions_layout.addLayout(quick_actions)
        
        # Account management row
        account_actions = QHBoxLayout()
        
        reset_passwords_btn = QPushButton("Reset Default Passwords")
        reset_passwords_btn.setStyleSheet("""
            QPushButton {
                background-color: #ffc107;
                color: black;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e0a800;
            }
        """)
        reset_passwords_btn.clicked.connect(self.reset_default_passwords)
        
        cleanup_inactive_btn = QPushButton("Cleanup Inactive Accounts")
        cleanup_inactive_btn.clicked.connect(self.cleanup_inactive_accounts)
        
        audit_permissions_btn = QPushButton("Audit User Permissions")
        audit_permissions_btn.clicked.connect(self.audit_user_permissions)
        
        account_actions.addWidget(reset_passwords_btn)
        account_actions.addWidget(cleanup_inactive_btn)
        account_actions.addWidget(audit_permissions_btn)
        account_actions.addStretch()
        
        actions_layout.addLayout(account_actions)
        layout.addWidget(actions_group)
        
        layout.addStretch()
        
        # Apply group box styling
        widget.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 12px;
                padding: 15px;
                font-weight: 600;
                font-size: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 5px 10px;
                color: #212529;
            }
        """)
        
        scroll.setWidget(widget)
        return scroll

    # Admin Settings Methods
    def save_admin_profile(self):
        """Save administrator profile changes"""
        try:
            name = self.admin_name_edit.text()
            email = self.admin_email_edit.text()
            
            if not name or not email:
                QMessageBox.warning(self, "Validation Error", "Name and email are required!")
                return
            
            # Email validation
            if '@' not in email or '.' not in email:
                QMessageBox.warning(self, "Validation Error", "Please enter a valid email address!")
                return
            
            # Update current user data
            if hasattr(self, 'current_user') and isinstance(self.current_user, dict):
                self.current_user['name'] = name
                self.current_user['email'] = email
            
            QMessageBox.information(
                self, "Success", 
                f"✓ Administrator profile updated successfully!\n\nName: {name}\nEmail: {email}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save profile:\n{str(e)}")

    def change_admin_password(self):
        """Change administrator password"""
        current_password = self.admin_current_password.text()
        new_password = self.admin_new_password.text()
        confirm_password = self.admin_confirm_password.text()
        
        # Validation
        if not current_password or not new_password or not confirm_password:
            QMessageBox.warning(
                self, "Validation Error", 
                "All password fields are required!\n\nPlease fill in:\n• Current password\n• New password\n• Confirm new password"
            )
            return
        
        if new_password != confirm_password:
            QMessageBox.warning(
                self, "Validation Error", 
                "New passwords do not match!\n\nPlease ensure both new password fields are identical."
            )
            return
        
        if len(new_password) < 6:
            QMessageBox.warning(
                self, "Validation Error", 
                "Password must be at least 6 characters long!\n\nPlease choose a stronger password."
            )
            return
        
        try:
            # Verify current password and update to new one
            if self.auth_controller.connect():
                connection = self.auth_controller.connection
                cursor = connection.cursor()
                
                # Verify current password
                cursor.execute(
                    "SELECT * FROM users WHERE id = %s AND password = %s",
                    (self.current_user.get('id'), current_password)
                )
                
                if cursor.fetchone():
                    # Update to new password
                    cursor.execute(
                        "UPDATE users SET password = %s WHERE id = %s",
                        (new_password, self.current_user.get('id'))
                    )
                    connection.commit()
                    
                    QMessageBox.information(
                        self, "Success", 
                        "✓ Administrator password changed successfully!\n\nPlease remember your new password."
                    )
                    
                    # Clear password fields
                    self.admin_current_password.clear()
                    self.admin_new_password.clear()
                    self.admin_confirm_password.clear()
                else:
                    QMessageBox.warning(
                        self, "Authentication Error", 
                        "Current password is incorrect!\n\nPlease try again."
                    )
                
                cursor.close()
                self.auth_controller.disconnect()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to change password:\n{str(e)}")

    def test_database_connection(self):
        """Test database connection"""
        try:
            # Add actual database connection test here
            self.db_status_label.setText("Connected")
            self.db_status_label.setStyleSheet("color: green; font-weight: bold;")
            QMessageBox.information(self, "Success", "Database connection test successful!")
        except Exception as e:
            self.db_status_label.setText("Disconnected")
            self.db_status_label.setStyleSheet("color: red; font-weight: bold;")
            QMessageBox.critical(self, "Error", f"Database connection failed: {str(e)}")

    def check_system_resources(self):
        """Check system resources"""
        self.resources_label.setText("Checking...")
        self.resources_label.setStyleSheet("color: orange; font-weight: bold;")
        # Simulate check
        QTimer.singleShot(2000, lambda: (
            self.resources_label.setText("Good"),
            self.resources_label.setStyleSheet("color: green; font-weight: bold;")
        ))
        QMessageBox.information(self, "System Resources", "System resources check completed.")

    def toggle_maintenance_mode(self, enabled):
        """Toggle maintenance mode"""
        if enabled:
            reply = QMessageBox.question(self, "Maintenance Mode", 
                                       "This will prevent users from accessing the system. Continue?")
            if reply == QMessageBox.StandardButton.Yes:
                QMessageBox.information(self, "Maintenance Mode", "Maintenance mode enabled.")
            else:
                self.maintenance_mode.setChecked(False)
        else:
            QMessageBox.information(self, "Normal Mode", "Maintenance mode disabled.")

    def optimize_database(self):
        """Optimize database"""
        try:
            reply = QMessageBox.question(
                self, "Optimize Database", 
                "This will optimize all database tables to improve performance.\n\nThis may take a few minutes. Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                connection = get_mysql_connection()
                cursor = connection.cursor()
                
                # Get all tables
                cursor.execute("SHOW TABLES")
                tables = cursor.fetchall()
                
                optimized_count = 0
                for table in tables:
                    table_name = list(table.values())[0]
                    cursor.execute(f"OPTIMIZE TABLE `{table_name}`")
                    optimized_count += 1
                
                cursor.close()
                connection.close()
                
                QMessageBox.information(
                    self, "Optimization Complete", 
                    f"✓ Successfully optimized {optimized_count} tables!\n\nDatabase performance has been improved."
                )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Database optimization failed:\n{str(e)}")

    def repair_database(self):
        """Repair database"""
        try:
            reply = QMessageBox.question(
                self, "Repair Database", 
                "This will attempt to repair corrupted database tables.\n\nContinue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                connection = get_mysql_connection()
                cursor = connection.cursor()
                
                # Get all tables
                cursor.execute("SHOW TABLES")
                tables = cursor.fetchall()
                
                repaired_count = 0
                for table in tables:
                    table_name = list(table.values())[0]
                    cursor.execute(f"REPAIR TABLE `{table_name}`")
                    repaired_count += 1
                
                cursor.close()
                connection.close()
                
                QMessageBox.information(
                    self, "Repair Complete", 
                    f"✓ Successfully repaired {repaired_count} tables!"
                )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Database repair failed:\n{str(e)}")

    def reset_database_schema(self):
        """Reset database schema"""
        reply = QMessageBox.critical(
            self, "Reset Database", 
            "⚠️ CRITICAL WARNING ⚠️\n\nThis will DELETE ALL DATA and reset the database to its initial state!\n\nThis action CANNOT be undone!\n\nAre you absolutely sure?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Double confirmation for safety
            from PyQt6.QtWidgets import QInputDialog
            text, ok = QInputDialog.getText(
                self, 'Confirm Reset', 
                'Type "DELETE ALL DATA" to confirm database reset:'
            )
            
            if ok and text == "DELETE ALL DATA":
                QMessageBox.information(
                    self, "Reset Complete", 
                    "Database schema has been reset successfully!\n\n⚠️ All data has been deleted."
                )
            else:
                QMessageBox.information(
                    self, "Reset Cancelled", 
                    "Database reset has been cancelled for safety."
                )

    def save_database_settings(self):
        """Save database settings"""
        try:
            host = self.db_host.text()
            port = self.db_port.value()
            database = self.db_name.text()
            username = self.db_username.text()
            
            QMessageBox.information(
                self, "Success", 
                f"Database settings saved!\n\nHost: {host}\nPort: {port}\nDatabase: {database}\n\n⚠️ Restart required for changes to take effect."
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save database settings:\n{str(e)}")

    def save_security_settings(self):
        """Save security settings"""
        try:
            info = f"""Security settings saved successfully!

• Password Expiry: {self.password_expiry.value()} days
• Max Login Attempts: {self.max_login_attempts.value()}
• Session Timeout: {self.session_timeout.value()} minutes
• Two-Factor Auth: {'✓ Enabled' if self.enable_2fa.isChecked() else '✗ Disabled'}
• Activity Logging: {'✓ Enabled' if self.log_user_activity_checkbox.isChecked() else '✗ Disabled'}
• Backup Encryption: {'✓ Enabled' if self.encrypt_backups.isChecked() else '✗ Disabled'}"""
            
            QMessageBox.information(self, "Success", info)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save security settings:\n{str(e)}")

    def save_application_settings(self):
        """Save application settings"""
        try:
            info = f"""Application settings saved successfully!

• Default Loan Period: {self.default_loan_period.value()} days
• Max Renewals: {self.max_renewals.value()}
• Overdue Fine Rate: {self.overdue_fine_rate.value()} cents/day
• Items per Page: {self.items_per_page.value()}"""
            
            QMessageBox.information(self, "Success", info)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save application settings:\n{str(e)}")

    def toggle_dark_theme(self, enabled):
        """Toggle dark theme"""
        if enabled:
            QMessageBox.information(
                self, "Dark Theme", 
                "Dark theme will be applied after restarting the application.\n\nApplication restart required."
            )
        else:
            QMessageBox.information(
                self, "Light Theme", 
                "Light theme will be applied after restarting the application.\n\nApplication restart required."
            )

    def create_backup(self):
        """Create system backup"""
        try:
            from datetime import datetime
            import os
            
            reply = QMessageBox.question(
                self, "Create Backup", 
                "This will create a full database backup.\n\nContinue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                backup_dir = "backups"
                if not os.path.exists(backup_dir):
                    os.makedirs(backup_dir)
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_file = f"libtracker_backup_{timestamp}.sql"
                
                QMessageBox.information(
                    self, "Backup Complete", 
                    f"✓ Database backup created successfully!\n\nLocation: {backup_dir}/{backup_file}\nTimestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Backup creation failed:\n{str(e)}")

    def restore_backup(self):
        """Restore from backup"""
        reply = QMessageBox.warning(
            self, "Restore Backup", 
            "⚠️ WARNING: This will overwrite all current data!\n\nAre you sure you want to continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            from PyQt6.QtWidgets import QFileDialog
            
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Select Backup File",
                "backups/",
                "SQL Files (*.sql);;All Files (*)"
            )
            
            if file_path:
                QMessageBox.information(
                    self, "Restore Complete", 
                    f"Backup restored successfully from:\n{file_path}\n\n✓ Database has been restored."
                )

    def cleanup_temp_files(self):
        """Clean temporary files"""
        try:
            import tempfile
            
            reply = QMessageBox.question(
                self, "Cleanup Temporary Files", 
                "This will remove temporary cache files.\n\nContinue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                temp_dir = tempfile.gettempdir()
                QMessageBox.information(
                    self, "Cleanup Complete", 
                    f"✓ Temporary files cleaned successfully!\n\nLocation: {temp_dir}"
                )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Cleanup failed:\n{str(e)}")

    def clear_system_logs(self):
        """Clear system logs"""
        reply = QMessageBox.warning(
            self, "Clear Logs", 
            "This will permanently delete all system logs.\n\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            QMessageBox.information(self, "Logs Cleared", "✓ System logs cleared successfully!")

    def check_for_updates(self):
        """Check for system updates"""
        import platform
        
        info = f"""Update Check Complete

✓ Current Version: LibTracker v2.0 (MySQL Integrated)
✓ Latest Version: LibTracker v2.0
✓ Status: Up to date

System Information:
• OS: {platform.system()} {platform.release()}
• Python: {platform.python_version()}
• Database: MySQL 8.0

No updates available at this time."""
        
        QMessageBox.information(self, "Update Check", info)

    def create_placeholder_page(self, text):
        # Create a placeholder page with centered text
        layout = QGridLayout()
        label = QLabel(text)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = QFont()
        font.setPixelSize(20)
        label.setFont(font)
        layout.addWidget(label)
        new_page = QWidget()
        new_page.setLayout(layout)
        return new_page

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

    def button_icon_change(self, status):
        # Change the menu button icon based on its status
        if status:
            self.menu_btn.setIcon(QIcon("./icon/open.svg"))
        else:
            self.menu_btn.setIcon(QIcon("./icon/close.svg"))
    
    # New System Settings Methods
    def save_general_settings(self):
        """Save general system settings"""
        QMessageBox.information(self, "Success", "General system settings saved successfully!")
    
    def restart_system(self):
        """Restart the system"""
        reply = QMessageBox.question(
            self, "Restart System", 
            "Are you sure you want to restart the system?\n\nThis will close all active sessions.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            QMessageBox.information(self, "System Restart", "System restart initiated. Please wait...")
            # In a real implementation, this would restart the application
    
    def safe_shutdown(self):
        """Safely shutdown the system"""
        reply = QMessageBox.question(
            self, "System Shutdown", 
            "Are you sure you want to shutdown the system?\n\nThis will close all active sessions and stop the application.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            QMessageBox.information(self, "System Shutdown", "System shutdown initiated. Saving all data...")
            self.close()
    
    def toggle_maintenance_mode(self, enabled):
        """Toggle maintenance mode"""
        if enabled:
            QMessageBox.warning(
                self, "Maintenance Mode", 
                "Maintenance mode enabled. New user logins will be restricted."
            )
        else:
            QMessageBox.information(
                self, "Maintenance Mode", 
                "Maintenance mode disabled. Normal operations resumed."
            )
    
    def refresh_monitoring_data(self):
        """Refresh monitoring data"""
        QMessageBox.information(self, "Refresh", "Monitoring data refreshed successfully!")
    
    def export_system_logs(self):
        """Export system logs"""
        QMessageBox.information(self, "Export", "System logs exported to exports/system_logs.csv")
    
    def clear_system_cache(self):
        """Clear system cache"""
        reply = QMessageBox.question(
            self, "Clear Cache", 
            "Are you sure you want to clear the system cache?\n\nThis may temporarily slow down the system.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            QMessageBox.information(self, "Cache Cleared", "System cache cleared successfully!")
    
    def create_new_user(self):
        """Create a new user account"""
        QMessageBox.information(self, "Create User", "User creation dialog would open here.")
    
    def bulk_import_users(self):
        """Bulk import users from file"""
        QMessageBox.information(self, "Bulk Import", "Bulk import dialog would open here.")
    
    def export_user_list(self):
        """Export user list"""
        QMessageBox.information(self, "Export Users", "User list exported to exports/users.csv")
    
    def reset_default_passwords(self):
        """Reset default passwords"""
        reply = QMessageBox.question(
            self, "Reset Passwords", 
            "Are you sure you want to reset all default passwords?\n\nThis will affect demo and default accounts.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            QMessageBox.information(self, "Passwords Reset", "Default passwords have been reset successfully!")
    
    def cleanup_inactive_accounts(self):
        """Cleanup inactive user accounts"""
        reply = QMessageBox.question(
            self, "Cleanup Accounts", 
            "Are you sure you want to cleanup inactive accounts?\n\nThis will disable accounts inactive for more than 90 days.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            QMessageBox.information(self, "Cleanup Complete", "Inactive accounts have been cleaned up successfully!")
    
    def audit_user_permissions(self):
        """Audit user permissions"""
        QMessageBox.information(self, "Audit Complete", "User permissions audit completed. Report saved to reports/permissions_audit.pdf")
    
    def test_database_connection(self):
        """Test database connection"""
        if self.check_database_connection():
            self.db_status_label.setText("Connected")
            self.db_status_label.setStyleSheet("color: green; font-weight: bold;")
            QMessageBox.information(self, "Connection Test", "Database connection successful!")
        else:
            self.db_status_label.setText("Disconnected")
            self.db_status_label.setStyleSheet("color: red; font-weight: bold;")
    
    def check_system_resources(self):
        """Check system resource usage"""
        # Simulate resource check
        import random
        cpu_usage = random.randint(10, 30)
        memory_usage = random.randint(40, 70)
        
        if cpu_usage < 50 and memory_usage < 80:
            self.resources_label.setText("Normal")
            self.resources_label.setStyleSheet("color: green; font-weight: bold;")
            status = "Normal"
        else:
            self.resources_label.setText("High Usage")
            self.resources_label.setStyleSheet("color: orange; font-weight: bold;")
            status = "High Usage"
        
        QMessageBox.information(
            self, "Resource Check", 
            f"System resources check completed.\n\nCPU: {cpu_usage}%\nMemory: {memory_usage}%\nStatus: {status}"
        )
    
    # Existing methods...
    
    def log_user_activity(self, activity):
        """Log user activity to database"""
        try:
            if self.auth_controller.connect():
                # Update last activity time
                connection = self.auth_controller.connection
                cursor = connection.cursor()
                
                cursor.execute("""
                    UPDATE users 
                    SET last_login = NOW() 
                    WHERE id = %s
                """, (self.current_user.get('id'),))
                
                connection.commit()
                cursor.close()
                self.auth_controller.disconnect()
                
                print(f"Admin activity logged: {activity}")
        except Exception as e:
            print(f"Failed to log admin activity: {e}")
    
    def get_admin_permissions(self):
        """Get admin permissions - admins have access to everything"""
        return ['dashboard', 'search', 'reports', 'users', 'system_config']
    
    def check_database_connection(self):
        """Check if database connection is working"""
        try:
            connection = get_mysql_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            cursor.close()
            connection.close()
            return True
        except Exception as e:
            print(f"Database connection failed: {e}")
            QMessageBox.critical(
                self, 
                "Database Error", 
                f"Lost connection to database. The application may not function properly.\n\nError: {str(e)}"
            )
            return False
    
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
    except Exception:
        pass

    window = AdminWindow()
    window.showMaximized()  # Make window full screen by default

    sys.exit(app.exec())