"""
LibTracker - Modern Login Page
Clean, simple login interface with real database authentication
"""

import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFrame, QGraphicsDropShadowEffect,
    QMessageBox, QComboBox
)
from PyQt6.QtCore import Qt, QTimer, QPoint, QPropertyAnimation
from PyQt6.QtGui import QFont, QColor

from config.ui_theme import (
    APP_FONT_FAMILY, PRIMARY, PRIMARY_HOVER, PRIMARY_PRESSED,
    SECONDARY, BACKGROUND, SURFACE, BORDER, TEXT, TEXT_MUTED,
    DANGER, DANGER_HOVER, SUCCESS, SUCCESS_HOVER,
)

# Import database authentication
try:
    from controllers.auth_controller import AuthController
    DATABASE_AVAILABLE = True
except ImportError:
    DATABASE_AVAILABLE = False
    authenticate_user = None
    print("Warning: Database authentication not available")

# Import MVC admin and staff views
try:
    from views.admin_view import AdminWindow
except ImportError as e:
    AdminWindow = None
    print(f"Warning: AdminWindow not available - {e}")

try:
    from views.staff_view import StaffWindow
except ImportError as e:
    StaffWindow = None
    print(f"Warning: StaffWindow not available - {e}")


class LoginPage(QWidget):
    """Modern, clean login page with real authentication"""
    
    def __init__(self):
        super().__init__()
        self.auth_controller = AuthController() if DATABASE_AVAILABLE else None
        self.init_ui()

    def init_ui(self):
        # Window configuration
        self.setWindowTitle("LibTracker - Login")
        self.setFixedSize(500, 700) 
        
        # Set main background color
        self.setStyleSheet(f"QWidget {{ background-color: {BACKGROUND}; }}") 

        # --- Main Layout: Centered QVBoxLayout ---
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.setContentsMargins(50, 50, 50, 50)

        # Login card
        self.card = QFrame()
        self.card.setFixedWidth(400)
        self.card.setStyleSheet(f"""
            QFrame {{
                background-color: {SURFACE};
                border: 1px solid {BORDER};
                border-radius: 12px;
            }}
        """)
        
        # Shadow effect - softer and more subtle
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setColor(QColor(0, 0, 0, 50))
        shadow.setOffset(0, 8)
        self.card.setGraphicsEffect(shadow)

        # --- Card Content Layout ---
        card_layout = QVBoxLayout()
        card_layout.setSpacing(15)
        card_layout.setContentsMargins(40, 40, 40, 40)

        # 1. Logo/Title (Green text)
        self.logo_label = QLabel("LibTracker")
        self.logo_label.setFont(QFont(APP_FONT_FAMILY, 32, QFont.Weight.Bold))
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.logo_label.setStyleSheet(f"color: {SECONDARY}; border: none; margin-bottom: 5px;")
        
        # 2. Subtitle
        subtitle = QLabel("Enter your login credentials")
        subtitle.setFont(QFont(APP_FONT_FAMILY, 11))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet(f"color: {TEXT_MUTED}; border: none; margin-bottom: 20px;")

        # Form fields container
        form_layout = QVBoxLayout()
        form_layout.setSpacing(10)
        form_layout.setContentsMargins(0, 15, 0, 0)

        # Clean input styling - improved
        clean_input_style = f"""
            QLineEdit, QComboBox {{
                padding: 10px;
                border: 1px solid {BORDER};
                border-radius: 8px;
                background-color: {SURFACE};
                font-size: 13px;
                font-family: "{APP_FONT_FAMILY}";
                color: {TEXT};
            }}
            QLineEdit:focus, QComboBox:focus {{
                border: 1px solid {PRIMARY};
                outline: none;
            }}
            QComboBox::drop-down {{
                border: none;
                width: 0px;
            }}
            QComboBox::down-arrow {{
                image: none;
                width: 0px;
                height: 0px;
            }}
            QComboBox QAbstractItemView {{
                border: 1px solid {BORDER};
                background-color: {SURFACE};
                selection-background-color: {PRIMARY};
                selection-color: white;
                outline: none;
            }}
        """
        
        # Username field
        username_label = QLabel("Username:")
        username_label.setStyleSheet(f"font-weight: 600; color: {TEXT}; border: none; font-family: '{APP_FONT_FAMILY}';")
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter your Username")
        self.email_input.setStyleSheet(clean_input_style)

        # Password field
        password_label = QLabel("Password:")
        password_label.setStyleSheet(f"font-weight: 600; color: {TEXT}; border: none; font-family: '{APP_FONT_FAMILY}';")
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet(clean_input_style)

        # Role selection combo box
        role_label = QLabel("Login As:")
        role_label.setStyleSheet(f"font-weight: 600; color: {TEXT}; border: none; font-family: '{APP_FONT_FAMILY}';")
        
        self.role_box = QComboBox()
        self.role_box.addItems(["Staff", "Administrator"])
        self.role_box.setStyleSheet(clean_input_style)

        form_layout.addWidget(username_label)
        form_layout.addWidget(self.email_input)
        form_layout.addWidget(password_label)
        form_layout.addWidget(self.password_input)
        form_layout.addWidget(role_label)
        form_layout.addWidget(self.role_box)

        # 3. Submit button
        self.login_button = QPushButton("Submit")
        self.login_button.setFixedHeight(50)
        self.login_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_button.setFont(QFont(APP_FONT_FAMILY, 13, QFont.Weight.Bold))
        self.login_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {PRIMARY};
                color: white;
                border: none;
                border-radius: 8px;
                margin-top: 15px;
            }}
            QPushButton:hover {{
                background-color: {PRIMARY_HOVER};
            }}
            QPushButton:pressed {{
                background-color: {PRIMARY_PRESSED};
            }}
            QPushButton:disabled {{
                background-color: #CBD5E1;
                color: #94A3B8;
            }}
        """)
        self.login_button.clicked.connect(self.login_clicked)
        
        # Connect Enter key
        self.email_input.returnPressed.connect(self.login_clicked)
        self.password_input.returnPressed.connect(self.login_clicked)

        # 4. Footer link
        footer_label = QLabel("Contact your administrator for access.")
        footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer_label.setStyleSheet(f"margin-top: 10px; font-size: 11px; color: {TEXT_MUTED}; border: none;")
        
        # Assembly card content layout
        card_layout.addWidget(self.logo_label)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(10)
        card_layout.addLayout(form_layout)
        card_layout.addSpacing(10)
        card_layout.addWidget(self.login_button)
        card_layout.addSpacing(10)
        card_layout.addWidget(footer_label)
        
        self.card.setLayout(card_layout)
        main_layout.addWidget(self.card)
        
        self.setLayout(main_layout)

    def login_clicked(self):
        """Handle login button click with real authentication"""
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()
        selected_role = self.role_box.currentText()
        
        if not email or not password:
            self.show_error_message("Please enter both username/email and password")
            self.shake_card()
            return

        original_text = self.login_button.text()
        self.login_button.setText("Authenticating...")
        self.login_button.setEnabled(False)

        # --- Real Database Authentication ---
        if DATABASE_AVAILABLE and self.auth_controller:
            try:
                # Convert selected role to database format
                # "Administrator" -> "admin", "Staff" -> "staff"
                role_for_db = 'admin' if selected_role == 'Administrator' else 'staff'
                
                # Try authentication with real database (including role validation)
                user = self.auth_controller.login(email, password, role_for_db)
                
                if user:
                    self.show_success_message(f"Welcome {user.get('name', 'User')}!")
                    self.current_user = user
                    
                    # Route to appropriate window based on role
                    if user.get('role') == 'admin':
                        QTimer.singleShot(500, self.open_admin_window)
                    else:
                        QTimer.singleShot(500, self.open_staff_window)
                else:
                    # Authentication failed
                    self.login_button.setText(original_text)
                    self.login_button.setEnabled(True)
                    self.show_error_message("Invalid credentials. Please try again.")
                    self.shake_card()
                    self.password_input.clear()
                    self.password_input.setFocus()
                    
            except Exception as e:
                print(f"Authentication error: {e}")
                self.login_button.setText(original_text)
                self.login_button.setEnabled(True)
                
                # Provide specific error messages
                error_msg = str(e)
                if "Can't connect" in error_msg or "2003" in error_msg:
                    self.show_error_message("Cannot connect to database.\nPlease ensure MySQL is running.")
                elif "Access denied" in error_msg or "1045" in error_msg:
                    self.show_error_message("Database access denied.\nCheck MySQL credentials in config/settings.py")
                elif "Unknown database" in error_msg or "1049" in error_msg:
                    self.show_error_message("Database 'libtracker' not found.\nPlease create the database first.")
                elif "timed out" in error_msg.lower():
                    self.show_error_message("Connection timeout.\nMySQL server not responding.")
                else:
                    self.show_error_message("Authentication error. Please try again.")
                self.shake_card()
        else:
            # Database module not available
            self.login_button.setText(original_text)
            self.login_button.setEnabled(True)
            self.show_error_message("Database authentication module not available.\nPlease check system configuration.")
            self.shake_card()

    def mock_authenticate(self, email, password, selected_role):
        """Mock authentication for testing when database is not available"""
        mock_credentials = {
            ("admin@library.com", "admin123", "Administrator"): {"role": "admin", "name": "System Administrator"},
            ("admin", "admin123", "Administrator"): {"role": "admin", "name": "Admin User"},
            ("staff@library.com", "staff123", "Staff"): {"role": "staff", "name": "Library Staff"},
            ("staff", "staff123", "Staff"): {"role": "staff", "name": "Staff User"},
        }
        return mock_credentials.get((email, password, selected_role))
            
    def shake_card(self):
        """Animate card shake on error"""
        orig = self.card.pos()
        self.shake_anim = QPropertyAnimation(self.card, b"pos")
        self.shake_anim.setDuration(400)
        self.shake_anim.setStartValue(orig)
        self.shake_anim.setKeyValueAt(0.2, QPoint(orig.x() - 10, orig.y()))
        self.shake_anim.setKeyValueAt(0.5, QPoint(orig.x() + 10, orig.y()))
        self.shake_anim.setKeyValueAt(0.8, QPoint(orig.x() - 10, orig.y()))
        self.shake_anim.setEndValue(orig)
        self.shake_anim.start()

    def open_admin_window(self):
        """Open the admin window"""
        if AdminWindow is None:
            self.show_error_message("Admin window not available")
            self.login_button.setEnabled(True)
            return
            
        try:
            self.admin_page = AdminWindow(user_data=getattr(self, 'current_user', None))
            self.admin_page.show()
            self.close()
        except Exception as e:
            print(f"Error opening admin window: {e}")
            self.show_error_message("Error opening admin window")
            self.login_button.setEnabled(True)
    
    def open_staff_window(self):
        """Open the staff window"""
        if StaffWindow is None:
            self.show_error_message("Staff window not available")
            self.login_button.setEnabled(True)
            return
            
        try:
            self.staff_page = StaffWindow(user_data=getattr(self, 'current_user', None))
            self.staff_page.show()
            self.close()
        except Exception as e:
            print(f"Error opening staff window: {e}")
            self.show_error_message("Error opening staff window")
            self.login_button.setEnabled(True)

    def show_error_message(self, message):
        """Show error message with custom dialog"""
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Login Error")
        dialog.setModal(True)
        dialog.setFixedSize(400, 180)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Message label
        message_label = QLabel(message)
        message_label.setWordWrap(True)
        message_label.setStyleSheet(f"""
            color: {DANGER};
            font-size: 14px;
            font-weight: 500;
            font-family: "{APP_FONT_FAMILY}";
        """)
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(message_label)
        
        layout.addStretch()
        
        # OK button
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        ok_btn = QPushButton("OK")
        ok_btn.setFixedSize(100, 40)
        ok_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {DANGER};
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: 600;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: {DANGER_HOVER};
            }}
        """)
        ok_btn.clicked.connect(dialog.accept)
        
        button_layout.addWidget(ok_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        dialog.exec()

    def show_success_message(self, message):
        """Show success message with custom dialog"""
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Success")
        dialog.setModal(True)
        dialog.setFixedSize(400, 180)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Message label
        message_label = QLabel(message)
        message_label.setWordWrap(True)
        message_label.setStyleSheet(f"""
            color: {TEXT};
            font-size: 14px;
            font-weight: 500;
            font-family: "{APP_FONT_FAMILY}";
        """)
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(message_label)
        
        layout.addStretch()
        
        # OK button
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        ok_btn = QPushButton("OK")
        ok_btn.setFixedSize(100, 40)
        ok_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {SUCCESS};
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: 600;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: {SUCCESS_HOVER};
            }}
        """)
        ok_btn.clicked.connect(dialog.accept)
        
        button_layout.addWidget(ok_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        dialog.exec()


# For standalone testing
if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setApplicationName("LibTracker - Login")
    app.setStyle('Fusion')
    window = LoginPage()
    window.show()
    sys.exit(app.exec())
