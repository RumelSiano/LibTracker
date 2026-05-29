# -*- coding: utf-8 -*-
"""
User Management Page for LibTracker

This module provides a comprehensive user management interface with elegant UI
for adding, editing, deleting, and viewing users in the system.
"""

from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame, 
    QPushButton, QTableWidget, QTableWidgetItem, QLineEdit,
    QComboBox, QMessageBox, QDialog, QFormLayout, QDialogButtonBox,
    QHeaderView, QAbstractItemView, QApplication, QTabWidget
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor
from datetime import datetime, timedelta

# Import the database classes
from controllers.user_controller import UserController
from controllers.member_controller import MemberController


class UserFormDialog(QDialog):
    """Dialog for adding/editing users"""
    
    def __init__(self, parent=None, user_data=None):
        super().__init__(parent)
        self.user_data = user_data
        self.init_ui()
        if user_data:
            self.populate_form()
    
    def init_ui(self):
        self.setWindowTitle("Add User" if not self.user_data else "Edit User")
        self.setModal(True)
        self.setFixedSize(450, 350)
        
        layout = QVBoxLayout()
        
        # Form
        form_layout = QFormLayout()
        
        # Username field
        self.username_edit = QLineEdit()
        self.username_edit.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
        """)
        
        # Name field
        self.name_edit = QLineEdit()
        self.name_edit.setStyleSheet(self.username_edit.styleSheet())
        
        # Email field
        self.email_edit = QLineEdit()
        self.email_edit.setStyleSheet(self.username_edit.styleSheet())
        
        # Password field (only for new users)
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setStyleSheet(self.username_edit.styleSheet())
        if self.user_data:
            self.password_edit.setPlaceholderText("Leave blank to keep current password")
        else:
            self.password_edit.setPlaceholderText("Default: password123")
        
        # Role combo
        self.role_combo = QComboBox()
        self.role_combo.addItems(["staff", "librarian", "admin"])
        self.role_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                font-size: 13px;
                background-color: white;
            }
            QComboBox:hover {
                border-color: #a0aec0;
                background-color: #f7fafc;
            }
            QComboBox:focus {
                border-color: #3498db;
            }
        """)
        
        # Active checkbox
        from PyQt6.QtWidgets import QCheckBox
        self.active_checkbox = QCheckBox("Active User")
        self.active_checkbox.setChecked(True)
        self.active_checkbox.setStyleSheet("""
            QCheckBox {
                font-size: 13px;
                padding: 4px;
            }
        """)
        
        form_layout.addRow("Username:", self.username_edit)
        form_layout.addRow("Full Name:", self.name_edit)
        form_layout.addRow("Email:", self.email_edit)
        form_layout.addRow("Password:", self.password_edit)
        form_layout.addRow("Role:", self.role_combo)
        form_layout.addRow("", self.active_checkbox)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        
        layout.addLayout(form_layout)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    def populate_form(self):
        """Populate form with existing user data"""
        if self.user_data:
            self.username_edit.setText(self.user_data.get('username', ''))
            self.name_edit.setText(self.user_data.get('name', ''))
            self.email_edit.setText(self.user_data.get('email', ''))
            role = self.user_data.get('role', 'staff')
            index = self.role_combo.findText(role)
            if index >= 0:
                self.role_combo.setCurrentIndex(index)
            self.active_checkbox.setChecked(bool(self.user_data.get('active', True)))
    
    def get_form_data(self):
        """Get form data as dictionary"""
        return {
            'username': self.username_edit.text().strip(),
            'name': self.name_edit.text().strip(),
            'email': self.email_edit.text().strip(),
            'role': self.role_combo.currentText(),
            'password': self.password_edit.text().strip(),
            'active': self.active_checkbox.isChecked()
        }
    
    def validate_form(self):
        """Validate form data"""
        data = self.get_form_data()
        if not data['username']:
            QMessageBox.warning(self, "Validation Error", "Username is required.")
            return False
        if not data['name']:
            QMessageBox.warning(self, "Validation Error", "Full name is required.")
            return False
        if not data['email']:
            QMessageBox.warning(self, "Validation Error", "Email is required.")
            return False
        if '@' not in data['email']:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid email address.")
            return False
        return True
    
    def accept(self):
        if self.validate_form():
            super().accept()


class MemberFormDialog(QDialog):
    """Dialog for adding/editing members"""
    
    def __init__(self, parent=None, member_data=None):
        super().__init__(parent)
        self.member_data = member_data
        self.init_ui()
        if member_data:
            self.populate_form()
    
    def init_ui(self):
        self.setWindowTitle("Add Member" if not self.member_data else "Edit Member")
        self.setModal(True)
        self.setFixedSize(450, 400)
        
        layout = QVBoxLayout()
        
        # Form
        form_layout = QFormLayout()
        
        # Name field
        self.name_edit = QLineEdit()
        self.name_edit.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
        """)
        
        # Email field
        self.email_edit = QLineEdit()
        self.email_edit.setStyleSheet(self.name_edit.styleSheet())
        
        # Phone field
        self.phone_edit = QLineEdit()
        self.phone_edit.setStyleSheet(self.name_edit.styleSheet())
        
        # Address field
        self.address_edit = QLineEdit()
        self.address_edit.setStyleSheet(self.name_edit.styleSheet())
        
        # Membership Type combo
        self.membership_combo = QComboBox()
        self.membership_combo.addItems(["Standard", "Premium", "Student", "Guest"])
        self.membership_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                font-size: 13px;
                background-color: white;
            }
            QComboBox:hover {
                border-color: #a0aec0;
                background-color: #f7fafc;
            }
            QComboBox:focus {
                border-color: #3498db;
            }
        """)
        
        # Status combo
        self.status_combo = QComboBox()
        self.status_combo.addItems(["Active", "Inactive", "Suspended"])
        self.status_combo.setStyleSheet(self.membership_combo.styleSheet())
        
        # Add fields to form
        form_layout.addRow("Name:", self.name_edit)
        form_layout.addRow("Email:", self.email_edit)
        form_layout.addRow("Phone:", self.phone_edit)
        form_layout.addRow("Address:", self.address_edit)
        form_layout.addRow("Membership Type:", self.membership_combo)
        form_layout.addRow("Status:", self.status_combo)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.setStyleSheet("""
            QPushButton {
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
                min-width: 80px;
            }
            QPushButton[text="OK"] {
                background-color: #27ae60;
                color: white;
                border: none;
            }
            QPushButton[text="OK"]:hover {
                background-color: #229954;
            }
            QPushButton[text="Cancel"] {
                background-color: #e0e0e0;
                color: #333;
                border: none;
            }
            QPushButton[text="Cancel"]:hover {
                background-color: #bdc3c7;
            }
        """)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        
        layout.addWidget(button_box)
        self.setLayout(layout)
    
    def populate_form(self):
        """Populate form with existing member data"""
        if self.member_data:
            self.name_edit.setText(str(self.member_data.get('name', '')))
            self.email_edit.setText(str(self.member_data.get('email', '')))
            self.phone_edit.setText(str(self.member_data.get('phone', '')))
            self.address_edit.setText(str(self.member_data.get('address', '')))
            
            membership_type = self.member_data.get('membership_type', 'Standard')
            index = self.membership_combo.findText(str(membership_type))
            if index >= 0:
                self.membership_combo.setCurrentIndex(index)
            
            status = self.member_data.get('status', 'Active')
            status_index = self.status_combo.findText(str(status))
            if status_index >= 0:
                self.status_combo.setCurrentIndex(status_index)
    
    def get_form_data(self):
        """Get form data as dictionary"""
        return {
            'name': self.name_edit.text().strip(),
            'email': self.email_edit.text().strip(),
            'phone': self.phone_edit.text().strip(),
            'address': self.address_edit.text().strip(),
            'membership_type': self.membership_combo.currentText(),
            'status': self.status_combo.currentText()
        }
    
    def validate_form(self):
        """Validate form data"""
        data = self.get_form_data()
        if not data['name']:
            QMessageBox.warning(self, "Validation Error", "Name is required.")
            return False
        if not data['email']:
            QMessageBox.warning(self, "Validation Error", "Email is required.")
            return False
        if '@' not in data['email']:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid email address.")
            return False
        return True
    
    def accept(self):
        """Accept dialog if form is valid"""
        if self.validate_form():
            super().accept()


class UserManagementPage(QWidget):
    """Main user management page widget - For system users (Staff/Admin) only"""
    
    def __init__(self):
        super().__init__()
        self.users_data = []
        self.init_database()
        self.init_ui()
        self.load_users()
    
    def init_database(self):
        """Initialize database connection"""
        try:
            self.controller = UserController()
        except Exception as e:
            print(f"Failed to initialize user database: {e}")
            self.controller = None
    
    def init_ui(self):
        """Initialize the user interface"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("User Management")
        title.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: #2c3e50;")
        subtitle = QLabel("Manage system users (Staff & Admin)")
        subtitle.setStyleSheet("color: #7f8c8d; font-size: 14px; margin-left: 10px;")
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        header_layout.addStretch()
        
        main_layout.addLayout(header_layout)
        
        # Action Buttons for Users
        action_layout = QHBoxLayout()
        action_layout.setSpacing(10)
        
        # CRUD Buttons
        self.add_user_btn = QPushButton("+ Add New User")
        self.add_user_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
                min-width: 130px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        self.add_user_btn.clicked.connect(self.add_user)
        
        self.view_user_btn = QPushButton("View Details")
        self.view_user_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
                min-width: 130px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.view_user_btn.clicked.connect(self.view_selected_user)
        self.view_user_btn.setEnabled(False)
        
        self.edit_user_btn = QPushButton("Edit User")
        self.edit_user_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
                min-width: 130px;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.edit_user_btn.clicked.connect(self.edit_selected_user)
        self.edit_user_btn.setEnabled(False)
        
        self.delete_user_btn = QPushButton("Delete User")
        self.delete_user_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
                min-width: 130px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.delete_user_btn.clicked.connect(self.delete_selected_user)
        self.delete_user_btn.setEnabled(False)
        
        self.reset_password_btn = QPushButton("Reset Password")
        self.reset_password_btn.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
                min-width: 140px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.reset_password_btn.clicked.connect(self.reset_user_password)
        self.reset_password_btn.setEnabled(False)
        
        self.export_btn = QPushButton("Export")
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        self.export_btn.clicked.connect(self.export_users)
        
        action_layout.addWidget(self.add_user_btn)
        action_layout.addWidget(self.view_user_btn)
        action_layout.addWidget(self.edit_user_btn)
        action_layout.addWidget(self.reset_password_btn)
        action_layout.addWidget(self.delete_user_btn)
        action_layout.addStretch()
        action_layout.addWidget(self.export_btn)
        
        # Search and Filter
        search_layout = QHBoxLayout()
        
        search_label = QLabel("Search:")
        search_label.setStyleSheet("font-weight: bold; color: #2c3e50;")
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Search by name or email...")
        self.search_edit.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                font-size: 13px;
                background-color: white;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
        """)
        self.search_edit.textChanged.connect(self.filter_users)
        
        filter_label = QLabel("Filter by Role:")
        filter_label.setStyleSheet("font-weight: bold; color: #2c3e50; margin-left: 20px;")
        
        self.role_filter = QComboBox()
        self.role_filter.addItems(["All Roles", "admin", "librarian", "staff"])
        self.role_filter.setStyleSheet("""
            QComboBox {
                padding: 10px;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                font-size: 13px;
                background-color: white;
                min-width: 120px;
            }
            QComboBox:hover {
                border-color: #a0aec0;
                background-color: #f7fafc;
            }
            QComboBox:focus {
                border-color: #3498db;
            }
        """)
        self.role_filter.currentTextChanged.connect(self.filter_users)
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_edit, 1)
        search_layout.addWidget(filter_label)
        search_layout.addWidget(self.role_filter)
        
        # Users Table
        self.create_users_table()
        
        # Add all layouts to main layout
        main_layout.addLayout(action_layout)
        main_layout.addLayout(search_layout)
        main_layout.addWidget(self.users_table)
        
        self.setLayout(main_layout)
        
        # Set background color
        self.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
        """)
        
        # Setup auto-refresh timer (refresh every 5 seconds)
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.auto_refresh)
        self.refresh_timer.start(5000)  # 5000 milliseconds = 5 seconds
    
    def create_users_table(self):
        """Create and configure the users table"""
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(7)
        self.users_table.setHorizontalHeaderLabels(["ID", "Username", "Name", "Email", "Role", "Password", "Status"])
        
        # Table styling
        self.users_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                gridline-color: #f0f0f0;
                font-size: 13px;
            }
            QTableWidget::item {
                padding: 12px;
                border-bottom: 1px solid #f0f0f0;
            }
            QTableWidget::item:selected {
                background-color: #e3f2fd;
                color: #1976d2;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #e0e0e0;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        
        # Configure table properties
        self.users_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.users_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.users_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.users_table.setAlternatingRowColors(True)
        self.users_table.horizontalHeader().setStretchLastSection(True)
        self.users_table.verticalHeader().setVisible(False)
        
        # Connect selection changed signal
        self.users_table.itemSelectionChanged.connect(self.on_selection_changed)
        
        # Set column widths
        header = self.users_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Username
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Name
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)  # Email
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)   # Role
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)   # Status
        
        self.users_table.setColumnWidth(0, 70)   # ID
    
    def load_users(self):
        """Load users from database and populate table"""
        if self.controller:
            try:
                users = self.controller.get_all_users()
                self.users_data = users
                self.populate_users_table(users)
            except Exception as e:
                QMessageBox.critical(self, "Database Error", f"Failed to load users: {str(e)}")
        else:
            # No database connection - show empty table
            self.users_data = []
            self.populate_users_table([])
    
    def auto_refresh(self):
        """Automatically refresh the users table without showing messages"""
        if self.controller:
            try:
                users = self.controller.get_all_users()
                self.users_data = users
                self.populate_users_table(users)
            except Exception as e:
                # Silently log the error without showing message box during auto-refresh
                print(f"Auto-refresh error: {str(e)}")
    
    def populate_users_table(self, users):
        """Populate the users table with data"""
        self.users_table.setRowCount(len(users))
        
        for row, user in enumerate(users):
            # ID
            id_item = QTableWidgetItem(str(user.get('id', '')))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.users_table.setItem(row, 0, id_item)
            
            # Username
            username_item = QTableWidgetItem(user.get('username', ''))
            self.users_table.setItem(row, 1, username_item)
            
            # Name
            name_item = QTableWidgetItem(user.get('name', ''))
            self.users_table.setItem(row, 2, name_item)
            
            # Email
            email_item = QTableWidgetItem(user.get('email', ''))
            self.users_table.setItem(row, 3, email_item)
            
            # Role
            role_item = QTableWidgetItem(user.get('role', ''))
            role_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Style role based on type
            if user.get('role') == 'admin':
                role_item.setBackground(QColor("#ffebee"))
                role_item.setForeground(QColor("#c62828"))
            elif user.get('role') in ['staff', 'librarian']:
                role_item.setBackground(QColor("#fff3e0"))
                role_item.setForeground(QColor("#ef6c00"))
            else:
                role_item.setBackground(QColor("#e8f5e8"))
                role_item.setForeground(QColor("#2e7d32"))
            
            self.users_table.setItem(row, 4, role_item)
            
            # Password
            password_item = QTableWidgetItem(user.get('password', '••••••••'))
            password_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            password_item.setBackground(QColor("#f0f0f0"))
            password_item.setForeground(QColor("#666666"))
            password_item.setFont(QFont("Courier New", 10))
            self.users_table.setItem(row, 5, password_item)
            
            # Status - based on last login activity
            last_login = user.get('last_login')
            
            # Determine if user is active based on last login
            is_active = False
            if last_login:
                # Check if last login was within the last 30 days
                if isinstance(last_login, str):
                    try:
                        last_login_date = datetime.strptime(last_login, '%Y-%m-%d %H:%M:%S')
                    except:
                        last_login_date = None
                else:
                    last_login_date = last_login
                
                if last_login_date:
                    days_since_login = (datetime.now() - last_login_date).days
                    is_active = days_since_login <= 30
            
            # Display status based on activity
            status_text = "Active" if is_active else "Inactive"
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Add tooltip showing last login date
            if last_login:
                if isinstance(last_login, str):
                    status_item.setToolTip(f"Last login: {last_login}")
                else:
                    status_item.setToolTip(f"Last login: {last_login.strftime('%Y-%m-%d %H:%M:%S')}")
            else:
                status_item.setToolTip("Never logged in")
            
            if is_active:
                status_item.setBackground(QColor("#e8f5e8"))
                status_item.setForeground(QColor("#2e7d32"))
            else:
                status_item.setBackground(QColor("#ffebee"))
                status_item.setForeground(QColor("#c62828"))
            
            self.users_table.setItem(row, 6, status_item)
    
    def create_actions_widget(self, user):
        """Create actions widget for each table row"""
        widget = QWidget()
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(3)
        
        # Edit button
        edit_btn = QPushButton("Edit")
        edit_btn.setToolTip("Edit User")
        edit_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 4px;
                border-radius: 4px;
                font-size: 10px;
                min-width: 35px;
                max-width: 35px;
                min-height: 22px;
                max-height: 22px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        edit_btn.clicked.connect(lambda: self.edit_user(user))
        
        # Deactivate/Activate button
        if user.get('active', True):
            toggle_btn = QPushButton("Deact")
            toggle_btn.setToolTip("Deactivate User")
            toggle_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f39c12;
                    color: white;
                    border: none;
                    padding: 4px;
                    border-radius: 4px;
                    font-size: 10px;
                    min-width: 35px;
                    max-width: 35px;
                    min-height: 22px;
                    max-height: 22px;
                }
                QPushButton:hover {
                    background-color: #d68910;
                }
            """)
            toggle_btn.clicked.connect(lambda: self.deactivate_user(user))
        else:
            toggle_btn = QPushButton("Act")
            toggle_btn.setToolTip("Activate User")
            toggle_btn.setStyleSheet("""
                QPushButton {
                    background-color: #27ae60;
                    color: white;
                    border: none;
                    padding: 4px;
                    border-radius: 4px;
                    font-size: 10px;
                    min-width: 35px;
                    max-width: 35px;
                    min-height: 22px;
                    max-height: 22px;
                }
                QPushButton:hover {
                    background-color: #229954;
                }
            """)
            toggle_btn.clicked.connect(lambda: self.activate_user(user))
        
        # Delete button
        delete_btn = QPushButton("Del")
        delete_btn.setToolTip("Delete User")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 4px;
                border-radius: 4px;
                font-size: 10px;
                min-width: 30px;
                max-width: 30px;
                min-height: 22px;
                max-height: 22px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        delete_btn.clicked.connect(lambda: self.delete_user(user))
        
        layout.addWidget(edit_btn)
        layout.addWidget(toggle_btn)
        layout.addWidget(delete_btn)
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
    
    def filter_users(self):
        """Filter users based on search and role filter"""
        search_text = self.search_edit.text().lower()
        role_filter = self.role_filter.currentText()
        
        for row in range(self.users_table.rowCount()):
            show_row = True
            
            # Check search text (search in username, name, and email)
            if search_text:
                username = self.users_table.item(row, 1).text().lower()
                name = self.users_table.item(row, 2).text().lower()
                email = self.users_table.item(row, 3).text().lower()
                if search_text not in username and search_text not in name and search_text not in email:
                    show_row = False
            
            # Check role filter
            if role_filter != "All Roles":
                role = self.users_table.item(row, 4).text()
                if role != role_filter:
                    show_row = False
            
            self.users_table.setRowHidden(row, not show_row)
    
    def on_selection_changed(self):
        """Handle table selection changes"""
        selected_items = self.users_table.selectedItems()
        has_selection = len(selected_items) > 0
        
        # Enable/disable action buttons based on selection
        self.view_user_btn.setEnabled(has_selection)
        self.edit_user_btn.setEnabled(has_selection)
        self.reset_password_btn.setEnabled(has_selection)
        self.delete_user_btn.setEnabled(has_selection)
    
    def get_selected_user(self):
        """Get the currently selected user data"""
        selected_row = self.users_table.currentRow()
        if selected_row >= 0:
            user_id = self.users_table.item(selected_row, 0).text()
            # Find the user in users_data
            for user in self.users_data:
                if str(user.get('id')) == user_id:
                    return user
        return None
    
    def view_selected_user(self):
        """View details of the selected user"""
        user = self.get_selected_user()
        if not user:
            QMessageBox.warning(self, "No Selection", "Please select a user to view.")
            return
        
        # Create a detail view dialog
        dialog = QDialog(self)
        dialog.setWindowTitle(f"User Details - {user.get('username', '')}")
        dialog.setFixedSize(500, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # Title
        title = QLabel(f"User Information")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # User details
        details_text = f"""
        <div style='font-size: 14px; line-height: 1.8;'>
            <p><b>ID:</b> {user.get('id', 'N/A')}</p>
            <p><b>Username:</b> {user.get('username', 'N/A')}</p>
            <p><b>Full Name:</b> {user.get('name', 'N/A')}</p>
            <p><b>Email:</b> {user.get('email', 'N/A')}</p>
            <p><b>Role:</b> <span style='color: #e67e22; font-weight: bold;'>{user.get('role', 'N/A').upper()}</span></p>
            <p><b>Status:</b> <span style='color: {"#27ae60" if user.get("active", True) else "#e74c3c"}; font-weight: bold;'>{"Active" if user.get("active", True) else "Inactive"}</span></p>
            <p><b>Created:</b> {user.get('created_at', 'N/A')}</p>
            <p><b>Last Login:</b> {user.get('last_login', 'Never')}</p>
        </div>
        """
        
        details_label = QLabel(details_text)
        details_label.setWordWrap(True)
        details_label.setStyleSheet("""
            QLabel {
                background-color: #f8f9fa;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        layout.addWidget(details_label)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.setLayout(layout)
        dialog.exec()
    
    def edit_selected_user(self):
        """Edit the selected user"""
        user = self.get_selected_user()
        if not user:
            QMessageBox.warning(self, "No Selection", "Please select a user to edit.")
            return
        
        self.edit_user(user)
    
    def delete_selected_user(self):
        """Delete the selected user"""
        user = self.get_selected_user()
        if not user:
            QMessageBox.warning(self, "No Selection", "Please select a user to delete.")
            return
        
        # Confirmation dialog
        reply = QMessageBox.question(
            self, 
            "Confirm Deletion", 
            f"Are you sure you want to delete user '{user.get('username', '')}'?\n\nThis action cannot be undone!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.controller:
                try:
                    success = self.controller.delete_user(user['id'])
                    if success:
                        QMessageBox.information(self, "Success", "User deleted successfully!")
                        self.load_users()
                    else:
                        QMessageBox.warning(self, "Error", "Failed to delete user.")
                except Exception as e:
                    QMessageBox.critical(self, "Database Error", f"Failed to delete user: {str(e)}")
            else:
                QMessageBox.information(self, "No Database", "Database connection not available.")

    def reset_user_password(self):
        """Reset password for the selected user"""
        user = self.get_selected_user()
        if not user:
            QMessageBox.warning(self, "No Selection", "Please select a user to reset password.")
            return
        
        # Create password reset dialog
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Reset Password - {user.get('username', '')}")
        dialog.setFixedSize(450, 250)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # Title
        title = QLabel(f"Reset Password for: {user.get('username', '')}")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # Info label
        info_label = QLabel("Enter a new password for this user:")
        info_label.setStyleSheet("color: #7f8c8d; font-size: 13px;")
        layout.addWidget(info_label)
        
        # Password input
        password_edit = QLineEdit()
        password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        password_edit.setPlaceholderText("Enter new password")
        password_edit.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #9b59b6;
            }
        """)
        layout.addWidget(password_edit)
        
        # Confirm password input
        confirm_password_edit = QLineEdit()
        confirm_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        confirm_password_edit.setPlaceholderText("Confirm new password")
        confirm_password_edit.setStyleSheet(password_edit.styleSheet())
        layout.addWidget(confirm_password_edit)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        reset_btn = QPushButton("Reset Password")
        reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(reset_btn)
        layout.addLayout(button_layout)
        
        dialog.setLayout(layout)
        
        # Button connections
        cancel_btn.clicked.connect(dialog.reject)
        
        def perform_reset():
            new_password = password_edit.text()
            confirm_password = confirm_password_edit.text()
            
            # Validation
            if not new_password or not confirm_password:
                QMessageBox.warning(dialog, "Validation Error", "Both password fields are required!")
                return
            
            if new_password != confirm_password:
                QMessageBox.warning(dialog, "Validation Error", "Passwords do not match!")
                return
            
            if len(new_password) < 6:
                QMessageBox.warning(dialog, "Validation Error", "Password must be at least 6 characters long!")
                return
            
            # Reset password in database
            if self.controller:
                try:
                    success = self.controller.reset_user_password(user['id'], new_password)
                    if success:
                        QMessageBox.information(
                            dialog, 
                            "Success", 
                            f"Password reset successfully for user '{user.get('username', '')}'!\n\nNew password: {new_password}"
                        )
                        dialog.accept()
                    else:
                        QMessageBox.warning(dialog, "Error", "Failed to reset password.")
                except Exception as e:
                    QMessageBox.critical(dialog, "Database Error", f"Failed to reset password: {str(e)}")
            else:
                QMessageBox.information(dialog, "No Database", "Database connection not available.")
        
        reset_btn.clicked.connect(perform_reset)
        
        dialog.exec()
    
    def add_user(self):
        """Add a new user"""
        dialog = UserFormDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_form_data()
            
            if self.controller:
                try:
                    password = data['password'] if data['password'] else None
                    user_id = self.controller.add_user(
                        data['username'], 
                        data['name'], 
                        data['email'], 
                        data['role'], 
                        password
                    )
                    if user_id:
                        QMessageBox.information(self, "Success", f"User added successfully with ID: {user_id}")
                        self.load_users()
                    else:
                        QMessageBox.warning(self, "Error", "Failed to add user. Username or email might already exist.")
                except Exception as e:
                    QMessageBox.critical(self, "Database Error", f"Failed to add user: {str(e)}")
            else:
                QMessageBox.information(self, "No Database", "Database connection not available. Please check your MySQL connection.")
    
    def edit_user(self, user):
        """Edit an existing user"""
        dialog = UserFormDialog(self, user)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_form_data()
            
            if self.controller:
                try:
                    success = self.controller.update_user(
                        user['id'], 
                        data['username'], 
                        data['name'], 
                        data['email'], 
                        data['role'], 
                        data['active']
                    )
                    if success:
                        QMessageBox.information(self, "Success", "User updated successfully!")
                        self.load_users()
                    else:
                        QMessageBox.warning(self, "Error", "Failed to update user.")
                except Exception as e:
                    QMessageBox.critical(self, "Database Error", f"Failed to update user: {str(e)}")
            else:
                QMessageBox.information(self, "No Database", "Database connection not available.")
    
    def delete_user(self, user):
        """Delete a user"""
        reply = QMessageBox.question(
            self, 
            "Confirm Deletion", 
            f"Are you sure you want to delete user '{user.get('name', user.get('username', 'Unknown'))}'?\n\nThis action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.controller:
                try:
                    success = self.controller.delete_user(user['id'])
                    if success:
                        QMessageBox.information(self, "Success", "User deleted successfully!")
                        self.load_users()
                    else:
                        QMessageBox.warning(self, "Error", "Failed to delete user.")
                except Exception as e:
                    QMessageBox.critical(self, "Database Error", f"Failed to delete user: {str(e)}")
            else:
                QMessageBox.information(self, "No Database", "Database connection not available.")
    
    def deactivate_user(self, user):
        """Deactivate a user"""
        reply = QMessageBox.question(
            self, 
            "Confirm Deactivation", 
            f"Are you sure you want to deactivate user '{user.get('name', user.get('username', 'Unknown'))}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.controller:
                try:
                    success = self.controller.deactivate_user(user['id'])
                    if success:
                        QMessageBox.information(self, "Success", "User deactivated successfully!")
                        self.load_users()
                    else:
                        QMessageBox.warning(self, "Error", "Failed to deactivate user.")
                except Exception as e:
                    QMessageBox.critical(self, "Database Error", f"Failed to deactivate user: {str(e)}")
            else:
                QMessageBox.information(self, "No Database", "Database connection not available.")
    
    def activate_user(self, user):
        """Activate a user"""
        if self.controller:
            try:
                success = self.controller.update_user(
                    user['id'], 
                    user['username'], 
                    user['name'], 
                    user['email'], 
                    user['role'], 
                    True  # active = True
                )
                if success:
                    QMessageBox.information(self, "Success", "User activated successfully!")
                    self.load_users()
                else:
                    QMessageBox.warning(self, "Error", "Failed to activate user.")
            except Exception as e:
                QMessageBox.critical(self, "Database Error", f"Failed to activate user: {str(e)}")
        else:
            QMessageBox.information(self, "No Database", "Database connection not available.")
    
    def export_users(self):
        """Export users to CSV"""
        if self.controller:
            try:
                from PyQt6.QtWidgets import QFileDialog
                import csv
                
                filename, _ = QFileDialog.getSaveFileName(
                    self, 
                    "Export Users", 
                    "users_export.csv", 
                    "CSV Files (*.csv)"
                )
                
                if filename:
                    users = self.controller.get_all_users()
                    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                        fieldnames = ['ID', 'Username', 'Name', 'Email', 'Role', 'Active', 'Created At']
                        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                        
                        writer.writeheader()
                        for user in users:
                            writer.writerow({
                                'ID': user.get('id', ''),
                                'Username': user.get('username', ''),
                                'Name': user.get('name', ''),
                                'Email': user.get('email', ''),
                                'Role': user.get('role', ''),
                                'Active': 'Yes' if user.get('active', True) else 'No',
                                'Created At': user.get('created_at', '')
                            })
                    
                    QMessageBox.information(self, "Export Complete", f"Users exported successfully to {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to export users: {str(e)}")
        else:
            QMessageBox.information(self, "No Database", "Database connection not available.")


if __name__ == '__main__':
    import sys
    
    app = QApplication(sys.argv)
    
    # Apply some basic styling
    app.setStyleSheet("""
        QWidget {
            font-family: 'Segoe UI', Arial, sans-serif;
        }
    """)
    
    window = UserManagementPage()
    window.showMaximized()
    
    sys.exit(app.exec())
