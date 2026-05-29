# -*- coding: utf-8 -*-
"""
Member Management Page for LibTracker
Adapted from staffpage.py to maintain consistent design
"""

from PyQt6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame, 
                            QPushButton, QTableWidget, QTableWidgetItem, QLineEdit,
                            QComboBox, QMessageBox, QDialog, QFormLayout,
                            QHeaderView, QApplication)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor, QIcon
from datetime import datetime
from controllers.member_controller import MemberController
from id_generator import generate_member_id


class MemberManagementPage(QWidget):
    """Member Management Page - For library patrons/borrowers only"""
    
    def __init__(self):
        super().__init__()
        self.member_controller = MemberController()
        self.init_ui()
        self.load_members_data()
        
        # Setup auto-refresh timer (refresh every 30 seconds)
        self.member_refresh_timer = QTimer()
        self.member_refresh_timer.timeout.connect(self.auto_refresh_members)
        self.member_refresh_timer.start(30000)  # 30 seconds
    
    def init_ui(self):
        """Initialize the user interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(15)
        
        # Header with balanced styling
        header = QHBoxLayout()
        header.setSpacing(0)
        
        title = QLabel("Member Management")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        title.setStyleSheet("color: #1a202c; padding: 8px 0;")
        header.addWidget(title)
        header.addStretch()
        
        layout.addLayout(header)
        
        # Search and filter section with balanced design
        search_container = QFrame()
        search_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                padding: 18px;
                border: 2px solid #e2e8f0;
            }
        """)
        search_layout = QHBoxLayout(search_container)
        search_layout.setSpacing(12)
        
        search_label = QLabel("Search:")
        search_label.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
        search_label.setStyleSheet("color: #2d3748; border: none; background: transparent;")
        search_layout.addWidget(search_label)
        
        self.member_search = QLineEdit()
        self.member_search.setPlaceholderText("Search members by name, ID, or email...")
        self.member_search.setFixedHeight(42)
        self.member_search.setFont(QFont("Segoe UI", 10))
        self.member_search.textChanged.connect(self.filter_members)
        self.member_search.setStyleSheet("""
            QLineEdit {
                padding: 10px 14px;
                border: 2px solid #cbd5e0;
                border-radius: 8px;
                background-color: #f7fafc;
                color: #2d3748;
            }
            QLineEdit:focus {
                border: 2px solid #4299e1;
                background-color: white;
                outline: none;
            }
            QLineEdit::placeholder {
                color: #a0aec0;
            }
        """)
        search_layout.addWidget(self.member_search, 1)
        
        status_filter = QComboBox()
        status_filter.addItems(["All Members", "Active", "Inactive", "Pending"])
        status_filter.setFixedHeight(42)
        status_filter.setFixedWidth(160)
        status_filter.setFont(QFont("Segoe UI", 10))
        status_filter.setStyleSheet("""
            QComboBox {
                padding: 10px 14px;
                border: 2px solid #cbd5e0;
                border-radius: 8px;
                background-color: white;
                color: #2d3748;
            }
            QComboBox:hover {
                border: 2px solid #a0aec0;
            }
            QComboBox:focus {
                border: 2px solid #4299e1;
                outline: none;
            }
            QComboBox::drop-down {
                border: none;
                width: 28px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 7px solid #4299e1;
                margin-right: 8px;
            }
            QComboBox QAbstractItemView {
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                background-color: white;
                selection-background-color: #4299e1;
                selection-color: white;
                padding: 5px;
            }
        """)
        search_layout.addWidget(status_filter)
        
        layout.addWidget(search_container)
        
        # CRUD Action buttons placed right under search bar
        crud_layout = QHBoxLayout()
        crud_layout.setSpacing(10)
        crud_layout.setContentsMargins(0, 8, 0, 0)
        
        add_member_btn = QPushButton("  Add Member")
        add_member_btn.setIcon(QIcon("./icon/add.svg"))
        add_member_btn.setFixedHeight(42)
        add_member_btn.setMinimumWidth(120)
        add_member_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_member_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.DemiBold))
        add_member_btn.clicked.connect(self.add_new_member)
        add_member_btn.setStyleSheet("""
            QPushButton {
                background-color: #48bb78;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #38a169;
            }
            QPushButton:pressed {
                background-color: #2f855a;
            }
        """)
        
        edit_btn = QPushButton("Edit Member")
        edit_btn.setFixedHeight(42)
        edit_btn.setMinimumWidth(120)
        edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.DemiBold))
        edit_btn.clicked.connect(self.edit_selected_member)
        edit_btn.setStyleSheet("""
            QPushButton {
                background-color: #ed8936;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #dd6b20;
            }
            QPushButton:pressed {
                background-color: #c05621;
            }
        """)
        
        deactivate_btn = QPushButton("Deactivate")
        deactivate_btn.setFixedHeight(42)
        deactivate_btn.setMinimumWidth(120)
        deactivate_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        deactivate_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.DemiBold))
        deactivate_btn.clicked.connect(self.deactivate_member)
        deactivate_btn.setStyleSheet("""
            QPushButton {
                background-color: #f56565;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e53e3e;
            }
            QPushButton:pressed {
                background-color: #c53030;
            }
        """)
        
        delete_btn = QPushButton("Delete")
        delete_btn.setFixedHeight(42)
        delete_btn.setMinimumWidth(120)
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.DemiBold))
        delete_btn.clicked.connect(self.delete_member)
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #c53030;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #9b2c2c;
            }
            QPushButton:pressed {
                background-color: #742a2a;
            }
        """)
        
        crud_layout.addWidget(add_member_btn)
        crud_layout.addWidget(edit_btn)
        crud_layout.addWidget(deactivate_btn)
        crud_layout.addWidget(delete_btn)
        crud_layout.addStretch()
        
        layout.addLayout(crud_layout)
        
        # Members table with balanced styling
        self.members_table = QTableWidget()
        self.members_table.setColumnCount(6)
        self.members_table.setHorizontalHeaderLabels([
            "Member ID", "Name", "Email", "Phone", "Join Date", "Status"
        ])
        
        # Configure table header
        header = self.members_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        
        self.members_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.members_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.members_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.members_table.setAlternatingRowColors(True)
        self.members_table.verticalHeader().setVisible(False)
        self.members_table.setMinimumHeight(350)
        self.members_table.setMaximumHeight(500)
        self.members_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 2px solid #e2e8f0;
                border-radius: 10px;
                gridline-color: #e2e8f0;
            }
            QTableWidget::item {
                padding: 12px;
                border-bottom: 1px solid #f7fafc;
            }
            QTableWidget::item:selected {
                background-color: #bee3f8;
                color: #2c5282;
            }
            QHeaderView::section {
                background-color: #edf2f7;
                color: #2d3748;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #cbd5e0;
                font-weight: bold;
                font-size: 11px;
            }
            QTableWidget::item:alternate {
                background-color: #f7fafc;
            }
        """)
        
        layout.addWidget(self.members_table)
    
    # Member management methods
    def add_new_member(self):
        """Add a new member with dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add New Member")
        dialog.setMinimumWidth(400)
        
        layout = QFormLayout(dialog)
        
        # Input fields
        name_input = QLineEdit()
        email_input = QLineEdit()
        phone_input = QLineEdit()
        status_combo = QComboBox()
        status_combo.addItems(["Active", "Inactive", "Pending"])
        
        layout.addRow("Name:", name_input)
        layout.addRow("Email:", email_input)
        layout.addRow("Phone:", phone_input)
        layout.addRow("Status:", status_combo)
        
        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        
        save_btn.clicked.connect(dialog.accept)
        cancel_btn.clicked.connect(dialog.reject)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow(button_layout)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name = name_input.text().strip()
            email = email_input.text().strip()
            phone = phone_input.text().strip()
            status = status_combo.currentText()
            
            if not name or not email:
                QMessageBox.warning(self, "Validation Error", "Name and email are required!")
                return
            
            # Generate member ID
            try:
                member_id = generate_member_id()
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to generate member ID: {e}")
                return
            
            # Add member to database with correct parameter order
            if self.member_controller.add_member(member_id, name, email, phone, "", "Standard", status):
                QMessageBox.information(self, "Success", f"Member added successfully!\nMember ID: {member_id}")
                self.load_members_data()
            else:
                QMessageBox.warning(self, "Error", "Failed to add member. Please try again.")

    def auto_refresh_members(self):
        """Auto-refresh members list silently"""
        try:
            self.load_members_data()
        except Exception as e:
            print(f"Auto-refresh error: {e}")

    def filter_members(self):
        """Filter members based on search text"""
        search_text = self.member_search.text().lower()
        for row in range(self.members_table.rowCount()):
            show_row = False
            for col in range(self.members_table.columnCount()):
                item = self.members_table.item(row, col)
                if item and search_text in item.text().lower():
                    show_row = True
                    break
            self.members_table.setRowHidden(row, not show_row)

    def load_members_data(self):
        """Load members data into the table from database"""
        try:
            # Get members from database
            members = self.member_controller.get_all_members()
            
            # If database is empty or error, use sample data
            if not members:
                members = [
                    {"member_id": "M001", "name": "John Doe", "email": "john@email.com", 
                     "phone": "123-456-7890", "join_date": "2024-01-15", "status": "Active"},
                    {"member_id": "M002", "name": "Jane Smith", "email": "jane@email.com", 
                     "phone": "098-765-4321", "join_date": "2024-02-20", "status": "Active"},
                    {"member_id": "M003", "name": "Bob Johnson", "email": "bob@email.com", 
                     "phone": "555-123-4567", "join_date": "2024-03-10", "status": "Inactive"}
                ]
            
            self.members_table.setRowCount(len(members))
            for row, member in enumerate(members):
                # Get member data
                member_id = str(member.get("member_id", member.get("id", "")))
                name = str(member.get("name", ""))
                email = str(member.get("email", ""))
                phone = str(member.get("phone", ""))
                join_date = member.get("join_date", member.get("joined_date", ""))
                if isinstance(join_date, datetime):
                    join_date = join_date.strftime('%Y-%m-%d')
                else:
                    join_date = str(join_date)
                status = str(member.get("status", "Active"))
                
                # Create table items
                id_item = QTableWidgetItem(member_id)
                name_item = QTableWidgetItem(name)
                email_item = QTableWidgetItem(email)
                phone_item = QTableWidgetItem(phone)
                date_item = QTableWidgetItem(join_date)
                status_item = QTableWidgetItem(status)
                
                # Center align certain columns
                id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                phone_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Highlight invalid member IDs in red
                if not member_id.startswith('M') or not member_id[1:].isdigit():
                    id_item.setForeground(QColor("#e53e3e"))
                    id_item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                    name_item.setForeground(QColor("#e53e3e"))
                
                # Add status styling
                if status == "Active":
                    status_item.setForeground(QColor("#38a169"))
                    status_item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                elif status == "Inactive":
                    status_item.setForeground(QColor("#e53e3e"))
                    status_item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                
                # Add items to table
                self.members_table.setItem(row, 0, id_item)
                self.members_table.setItem(row, 1, name_item)
                self.members_table.setItem(row, 2, email_item)
                self.members_table.setItem(row, 3, phone_item)
                self.members_table.setItem(row, 4, date_item)
                self.members_table.setItem(row, 5, status_item)
            
            # Set row height for better spacing
            for row in range(self.members_table.rowCount()):
                self.members_table.setRowHeight(row, 55)
                
        except Exception as e:
            print(f"Error loading members: {e}")
            QMessageBox.warning(self, "Error", f"Failed to load members: {str(e)}")

    def edit_selected_member(self):
        """Edit the selected member"""
        current_row = self.members_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "No Selection", "Please select a member to edit.")
            return
        
        # Get current member data
        member_id = self.members_table.item(current_row, 0).text()
        current_name = self.members_table.item(current_row, 1).text()
        current_email = self.members_table.item(current_row, 2).text()
        current_phone = self.members_table.item(current_row, 3).text()
        current_status = self.members_table.item(current_row, 5).text()
        
        # Create edit dialog
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Edit Member: {member_id}")
        dialog.setMinimumWidth(400)
        
        layout = QFormLayout(dialog)
        
        # Input fields pre-filled with current data
        name_input = QLineEdit(current_name)
        email_input = QLineEdit(current_email)
        phone_input = QLineEdit(current_phone)
        status_combo = QComboBox()
        status_combo.addItems(["Active", "Inactive", "Pending"])
        status_combo.setCurrentText(current_status)
        
        layout.addRow("Name:", name_input)
        layout.addRow("Email:", email_input)
        layout.addRow("Phone:", phone_input)
        layout.addRow("Status:", status_combo)
        
        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save Changes")
        cancel_btn = QPushButton("Cancel")
        
        save_btn.clicked.connect(dialog.accept)
        cancel_btn.clicked.connect(dialog.reject)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow(button_layout)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name = name_input.text().strip()
            email = email_input.text().strip()
            phone = phone_input.text().strip()
            status = status_combo.currentText()
            
            if not name or not email:
                QMessageBox.warning(self, "Validation Error", "Name and email are required!")
                return
            
            # Update member in database with correct parameter order
            if self.member_controller.update_member(member_id, name, email, phone, "", "Standard", status):
                QMessageBox.information(self, "Success", "Member updated successfully!")
                self.load_members_data()
            else:
                QMessageBox.warning(self, "Error", "Failed to update member. Please try again.")

    def deactivate_member(self):
        """Deactivate the selected member"""
        current_row = self.members_table.currentRow()
        if current_row < 0:
            self.show_warning_dialog("No Selection", "Please select a member to deactivate.")
            return
        
        # Get member details
        member_id = self.members_table.item(current_row, 0).text()
        member_name = self.members_table.item(current_row, 1).text()
        
        # Create custom confirmation dialog
        reply = self.show_confirmation_dialog(
            "Confirm Deactivation", 
            f"Are you sure you want to deactivate member:\n\n{member_name} ({member_id})?\n\nThis will mark the member as inactive."
        )
        
        if reply:
            if self.member_controller.deactivate_member(member_id):
                self.show_success_dialog("Success", "Member deactivated successfully!")
                self.load_members_data()
            else:
                self.show_warning_dialog("Error", "Failed to deactivate member. Please try again.")

    def delete_member(self):
        """Delete the selected member permanently"""
        current_row = self.members_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "No Selection", "Please select a member to delete.")
            return
        
        # Get member details
        member_id = self.members_table.item(current_row, 0).text()
        member_name = self.members_table.item(current_row, 1).text()
        
        # Validate member ID format before deletion
        if not member_id.startswith('M') or not member_id[1:].isdigit():
            reply = QMessageBox.question(
                self,
                "Invalid Member ID Detected",
                f"This member has an invalid ID: {member_id}\n\n"
                f"This appears to be corrupted data. Do you want to delete it from the database?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
        else:
            # Create confirmation dialog for valid members
            reply = QMessageBox.question(
                self,
                "Confirm Deletion",
                f"⚠️ WARNING: This action cannot be undone!\n\n"
                f"Are you sure you want to permanently delete:\n\n"
                f"{member_name} ({member_id})?\n\n"
                f"All associated records will be removed.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.member_controller.delete_member(member_id):
                QMessageBox.information(self, "Success", "Member deleted successfully!")
                self.load_members_data()
            else:
                QMessageBox.warning(self, "Error", "Failed to delete member. Please try again.")

    def view_member_history(self):
        """View member's borrowing history"""
        current_row = self.members_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "No Selection", "Please select a member to view history.")
            return
        
        # Get member details
        member_id = self.members_table.item(current_row, 0).text()
        member_name = self.members_table.item(current_row, 1).text()
        
        # Create history dialog
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Borrowing History: {member_name}")
        dialog.setMinimumSize(700, 400)
        
        layout = QVBoxLayout(dialog)
        
        # Header
        header = QLabel(f"Member: {member_name} ({member_id})")
        header.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        layout.addWidget(header)
        
        # History table
        history_table = QTableWidget()
        history_table.setColumnCount(4)
        history_table.setHorizontalHeaderLabels(["Book Title", "Borrow Date", "Return Date", "Status"])
        history_table.horizontalHeader().setStretchLastSection(True)
        history_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        # Get history from database
        history = self.member_controller.get_member_history(member_id)
        
        if history:
            history_table.setRowCount(len(history))
            for row, record in enumerate(history):
                history_table.setItem(row, 0, QTableWidgetItem(str(record.get("title", ""))))
                history_table.setItem(row, 1, QTableWidgetItem(str(record.get("borrow_date", ""))))
                history_table.setItem(row, 2, QTableWidgetItem(str(record.get("return_date", "Not returned"))))
                history_table.setItem(row, 3, QTableWidgetItem(str(record.get("status", ""))))
        else:
            history_table.setRowCount(1)
            no_history = QTableWidgetItem("No borrowing history found for this member.")
            no_history.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            history_table.setItem(0, 0, no_history)
            history_table.setSpan(0, 0, 1, 4)
        
        layout.addWidget(history_table)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec()
    
    def show_confirmation_dialog(self, title, message):
        """Show a custom confirmation dialog with visible buttons"""
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.setMinimumWidth(400)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Message label
        msg_label = QLabel(message)
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet("font-size: 13px; color: #2d3748; line-height: 1.5;")
        layout.addWidget(msg_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        yes_button = QPushButton("Yes")
        yes_button.setFixedSize(100, 35)
        yes_button.setCursor(Qt.CursorShape.PointingHandCursor)
        yes_button.setStyleSheet("""
            QPushButton {
                background-color: #e53e3e;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #c53030;
            }
        """)
        yes_button.clicked.connect(lambda: dialog.done(1))
        
        no_button = QPushButton("No")
        no_button.setFixedSize(100, 35)
        no_button.setCursor(Qt.CursorShape.PointingHandCursor)
        no_button.setStyleSheet("""
            QPushButton {
                background-color: #718096;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #4a5568;
            }
        """)
        no_button.clicked.connect(lambda: dialog.done(0))
        
        button_layout.addWidget(no_button)
        button_layout.addWidget(yes_button)
        layout.addLayout(button_layout)
        
        return dialog.exec() == 1
    
    def show_success_dialog(self, title, message):
        """Show a custom success dialog with visible button"""
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.setMinimumWidth(350)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Message label
        msg_label = QLabel(message)
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet("font-size: 13px; color: #2d3748;")
        layout.addWidget(msg_label)
        
        # OK button
        ok_button = QPushButton("OK")
        ok_button.setFixedSize(100, 35)
        ok_button.setCursor(Qt.CursorShape.PointingHandCursor)
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #48bb78;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #38a169;
            }
        """)
        ok_button.clicked.connect(dialog.accept)
        
        button_container = QHBoxLayout()
        button_container.addStretch()
        button_container.addWidget(ok_button)
        layout.addLayout(button_container)
        
        dialog.exec()
    
    def show_warning_dialog(self, title, message):
        """Show a custom warning dialog with visible button"""
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.setMinimumWidth(350)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Message label
        msg_label = QLabel(message)
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet("font-size: 13px; color: #2d3748;")
        layout.addWidget(msg_label)
        
        # OK button
        ok_button = QPushButton("OK")
        ok_button.setFixedSize(100, 35)
        ok_button.setCursor(Qt.CursorShape.PointingHandCursor)
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #ed8936;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #dd6b20;
            }
        """)
        ok_button.clicked.connect(dialog.accept)
        
        button_container = QHBoxLayout()
        button_container.addStretch()
        button_container.addWidget(ok_button)
        layout.addLayout(button_container)
        
        dialog.exec()


if __name__ == '__main__':
    import sys
    
    app = QApplication(sys.argv)
    
    window = MemberManagementPage()
    window.showMaximized()
    
    sys.exit(app.exec())
