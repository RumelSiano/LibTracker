import sys
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt

class UserWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("User Management")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #2c3e50; margin: 20px;")
        layout.addWidget(title)
        
        # Content frame
        content_frame = QFrame()
        content_frame.setStyleSheet("""
            QFrame {
                background-color: #ecf0f1;
                border-radius: 10px;
                padding: 20px;
                margin: 10px;
            }
        """)
        
        content_layout = QVBoxLayout(content_frame)
        
        info_label = QLabel("User management features:\n\n View all users\n Add new users\n Edit user details\n Remove users\n Manage permissions")
        info_label.setStyleSheet("font-size: 16px; line-height: 1.6; color: #2c3e50;")
        content_layout.addWidget(info_label)
        
        layout.addWidget(content_frame)
        layout.addStretch()
        
        self.setLayout(layout)
