"""
Fine Management View for LibTracker
Complete interface for managing library fines and penalties
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QPushButton, QTableWidget, QTableWidgetItem,
                            QFrame, QLineEdit, QComboBox, QDialog, QFormLayout,
                            QDoubleSpinBox, QSpinBox, QTextEdit, QMessageBox, QDateEdit,
                            QAbstractItemView, QHeaderView, QMenu, QScrollArea,
                            QGraphicsDropShadowEffect)
from PyQt6.QtCore import Qt, QDate, QTimer
from PyQt6.QtGui import QFont, QColor
from datetime import datetime

from controllers.fine_controller import FineController
from config.settings import FINE_CURRENCY, FINE_PER_DAY, FINE_GRACE_PERIOD


class StatCard(QFrame):
    """Modern stat card matching dashboard design pattern."""

    def __init__(self, title, value, icon_char="■", color="#667eea"):
        super().__init__()
        self._color = color
        self.value_label = None
        self.init_ui(title, value, icon_char, color)

    def init_ui(self, title, value, icon_char, color):
        self.setFixedHeight(135)
        self.setStyleSheet("""
            QFrame { 
                background-color: white; 
                border: 1px solid #E2E8F0; 
                border-radius: 12px; 
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(4)

        # Header: title + icon
        header = QHBoxLayout()
        title_lbl = QLabel(title.upper())
        title_lbl.setStyleSheet("color: #64748B; font-size: 11px; font-weight: bold; border: none;")
        header.addWidget(title_lbl)
        header.addStretch()

        icon_box = QFrame()
        icon_box.setFixedSize(40, 40)
        icon_box.setStyleSheet(f"background-color: {color}20; border-radius: 8px; border: none;")
        icon_lbl = QLabel(icon_char)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet(f"color: {color}; font-size: 18px; border: none;")
        icon_layout = QHBoxLayout(icon_box)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.addWidget(icon_lbl)
        header.addWidget(icon_box)

        # Value
        self.value_label = QLabel(str(value))
        self.value_label.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        self.value_label.setStyleSheet("color: #0F172A; border: none;")

        layout.addLayout(header)
        layout.addWidget(self.value_label)

    def update_value(self, new_value):
        """Update the card value."""
        if self.value_label:
            self.value_label.setText(str(new_value))


class FineManagementView(QWidget):
    """Main fine management interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = FineController()
        self.current_user_id = 1  # Should be set from session
        self.init_ui()
        self.load_fines()
    
    def init_ui(self):
        """Initialize the user interface"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: #F7FAFC; }")
        
        content_widget = QWidget()
        content_widget.setStyleSheet("background-color: #F7FAFC;")
        layout = QVBoxLayout(content_widget)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_layout = QHBoxLayout()
        header_layout.setSpacing(15)
        
        title = QLabel("Fine & Penalty Management")
        title.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
            color: #2d3748;
            padding: 5px 0;
        """)
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Last updated
        self.last_updated_label = QLabel("Last Updated: Never")
        self.last_updated_label.setStyleSheet("font-size: 13px; color: #718096;")
        header_layout.addWidget(self.last_updated_label)
        
        # Refresh button
        refresh_btn = QPushButton("⟳ Refresh")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #059669; }
        """)
        refresh_btn.clicked.connect(self.load_fines)
        header_layout.addWidget(refresh_btn)
        
        # Add manual fine button
        add_fine_btn = QPushButton("➕ Add Fine")
        add_fine_btn.setStyleSheet("""
            QPushButton {
                background-color: #667eea;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #5a67d8; }
        """)
        add_fine_btn.clicked.connect(self.add_manual_fine)
        header_layout.addWidget(add_fine_btn)
        
        layout.addLayout(header_layout)
        
        # Statistics cards
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(15)
        
        self.pending_count_card = StatCard("Pending Fines", "0", "⏳", "#f59e0b")
        self.pending_amount_card = StatCard(f"Pending Amount ({FINE_CURRENCY})", "0.00", "💰", "#ef4444")
        self.paid_count_card = StatCard("Paid Fines", "0", "✓", "#10b981")
        self.paid_amount_card = StatCard(f"Collected ({FINE_CURRENCY})", "0.00", "📈", "#667eea")
        
        stats_layout.addWidget(self.pending_count_card)
        stats_layout.addWidget(self.pending_amount_card)
        stats_layout.addWidget(self.paid_count_card)
        stats_layout.addWidget(self.paid_amount_card)
        
        layout.addLayout(stats_layout)
        
        # Filter section
        filter_frame = QFrame()
        filter_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setSpacing(12)
        
        # Search
        search_label = QLabel("🔍 Search:")
        search_label.setStyleSheet("font-weight: 600; color: #2d3748; font-size: 13px;")
        filter_layout.addWidget(search_label)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by member name, book title...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 12px 16px;
                border: 2px solid #e2e8f0;
                border-radius: 6px;
                background-color: #f7fafc;
                min-height: 42px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #667eea;
                background-color: white;
            }
        """)
        self.search_input.textChanged.connect(self.filter_table)
        filter_layout.addWidget(self.search_input, 1)
        
        # Status filter
        status_label = QLabel("Status:")
        status_label.setStyleSheet("color: #4a5568; font-size: 13px;")
        filter_layout.addWidget(status_label)
        
        self.status_filter = QComboBox()
        self.status_filter.addItems(["All", "Pending", "Paid", "Waived", "Cancelled"])
        self.status_filter.setStyleSheet("""
            QComboBox {
                padding: 10px 14px;
                border: 2px solid #e2e8f0;
                border-radius: 6px;
                background-color: #f7fafc;
                min-width: 130px;
                min-height: 42px;
            }
        """)
        self.status_filter.currentTextChanged.connect(self.load_fines)
        filter_layout.addWidget(self.status_filter)
        
        # Type filter
        type_label = QLabel("Type:")
        type_label.setStyleSheet("color: #4a5568; font-size: 13px;")
        filter_layout.addWidget(type_label)
        
        self.type_filter = QComboBox()
        self.type_filter.addItems(["All Types", "Overdue", "Damage", "Lost", "Other"])
        self.type_filter.setStyleSheet(self.status_filter.styleSheet())
        self.type_filter.currentTextChanged.connect(self.filter_table)
        filter_layout.addWidget(self.type_filter)
        
        layout.addWidget(filter_frame)
        
        # Fines table
        table_frame = QFrame()
        table_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
            }
        """)
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)
        self.fines_table = QTableWidget()
        self.fines_table.setColumnWidth(9, 130)
        self.fines_table.setColumnCount(10)
        self.fines_table.setHorizontalHeaderLabels([
            'Fine ID', 'Member', 'Type', 'Book Title', 'Days Overdue',
            'Amount', 'Status', 'Issued Date', 'Paid Date', 'Actions'
        ])
        self.fines_table.horizontalHeader().setStretchLastSection(True)
        self.fines_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.fines_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.fines_table.verticalHeader().setVisible(False)
        self.fines_table.setAlternatingRowColors(True)
        self.fines_table.setSortingEnabled(True)
        self.fines_table.setStyleSheet("""
            QTableWidget {
                border: none;
                gridline-color: #f7fafc;
            }
            QTableWidget::item {
                padding: 12px;
                border-bottom: 1px solid #f7fafc;
            }
            QTableWidget::item:selected {
                background-color: #edf2f7;
                color: #2d3748;
            }
            QHeaderView::section {
                background-color: #f7fafc;
                padding: 14px;
                font-weight: 600;
                font-size: 13px;
                color: #4a5568;
                border: none;
                border-bottom: 2px solid #e2e8f0;
            }
        """)
        
        # Set column widths
        header = self.fines_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        
        table_layout.addWidget(self.fines_table)
        layout.addWidget(table_frame)
        
        # Summary info
        self.summary_label = QLabel("Total fines: 0 | Showing: 0")
        self.summary_label.setStyleSheet("color: #718096; font-size: 13px; padding: 10px;")
        layout.addWidget(self.summary_label)
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
        self.setLayout(main_layout)
    
    def load_fines(self):
        """Load fines data"""
        try:
            # Get filter
            status_filter = self.status_filter.currentText().lower()
            status = None if status_filter == "all" else status_filter
            
            # Get fines
            fines = self.controller.get_all_fines_by_status(status)
            self.all_fines = fines  # Store for filtering
            
            # Get statistics
            stats = self.controller.get_fine_statistics()
            
            # Update stat cards
            self.pending_count_card.update_value(stats.get('pending_count', 0))
            self.pending_amount_card.update_value(f"{stats.get('pending_amount', 0):.2f}")
            self.paid_count_card.update_value(stats.get('paid_count', 0))
            self.paid_amount_card.update_value(f"{stats.get('paid_amount', 0):.2f}")
            
            # Populate table
            self.populate_table(fines)
            
            # Update timestamp
            self.last_updated_label.setText(f"Last Updated: {datetime.now().strftime('%I:%M:%S %p')}")
            
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to load fines: {str(e)}")
    
    def populate_table(self, fines):
        """Populate the fines table"""
        self.fines_table.setSortingEnabled(False)
        self.fines_table.setRowCount(len(fines))
        
        for row, fine in enumerate(fines):
            # Fine ID
            self.fines_table.setItem(row, 0, QTableWidgetItem(str(fine.get('id', ''))))
            
            # Member
            self.fines_table.setItem(row, 1, QTableWidgetItem(str(fine.get('member_name') or 'Unknown')))
            
            # Type
            fine_type = str(fine.get('fine_type') or '').capitalize()
            type_item = QTableWidgetItem(fine_type)
            if fine_type == 'Overdue':
                type_item.setForeground(QColor('#f59e0b'))
            elif fine_type == 'Lost':
                type_item.setForeground(QColor('#ef4444'))
            self.fines_table.setItem(row, 2, type_item)
            
            # Book title
            self.fines_table.setItem(row, 3, QTableWidgetItem(str(fine.get('book_title') or 'N/A')))
            
            # Days overdue
            days_overdue = fine.get('days_overdue') or 0
            days = str(days_overdue) if days_overdue > 0 else '-'
            self.fines_table.setItem(row, 4, QTableWidgetItem(days))
            
            # Amount
            amount = fine.get('amount') or 0
            amount_item = QTableWidgetItem(f"{FINE_CURRENCY}{amount:.2f}")
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            amount_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            self.fines_table.setItem(row, 5, amount_item)
            
            # Status
            status = str(fine.get('status') or '').capitalize()
            status_item = QTableWidgetItem(status)
            status_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            if status == 'Pending':
                status_item.setForeground(QColor('#f59e0b'))
            elif status == 'Paid':
                status_item.setForeground(QColor('#10b981'))
            elif status == 'Waived':
                status_item.setForeground(QColor('#667eea'))
            else:
                status_item.setForeground(QColor('#6b7280'))
            self.fines_table.setItem(row, 6, status_item)
            
            # Issued date
            issued_date = fine.get('issued_date')
            issued = str(issued_date).split()[0] if issued_date else 'N/A'
            self.fines_table.setItem(row, 7, QTableWidgetItem(issued))
            
            # Paid date
            paid_date = fine.get('paid_date')
            paid = str(paid_date).split()[0] if paid_date else '-'
            self.fines_table.setItem(row, 8, QTableWidgetItem(paid))
            
            # Actions
            actions_widget = QWidget()
            actions_widget.setStyleSheet("background: transparent;")
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(4, 4, 4, 4)
            actions_layout.setSpacing(4)

            edit_btn = QPushButton("Edit")
            edit_btn.setFixedSize(55, 26)
            edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            edit_btn.setStyleSheet(
                "QPushButton { background: #0D9488; color: white; border: none;"
                " border-radius: 5px; font-size: 11px; font-weight: 600; }"
                "QPushButton:hover { background: #0F766E; }"
            )
            edit_btn.clicked.connect(lambda checked, f=fine: self.edit_fine_dialog(f))
            actions_layout.addWidget(edit_btn)

            delete_btn = QPushButton("Delete")
            delete_btn.setFixedSize(55, 26)
            delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            delete_btn.setStyleSheet(
                "QPushButton { background: #DC2626; color: white; border: none;"
                " border-radius: 5px; font-size: 11px; font-weight: 600; }"
                "QPushButton:hover { background: #B91C1C; }"
            )
            delete_btn.clicked.connect(lambda checked, fid=fine.get('id'): self.delete_fine(fid))
            actions_layout.addWidget(delete_btn)

            self.fines_table.setCellWidget(row, 9, actions_widget)
            self.fines_table.setRowHeight(row, 42)
        
        self.fines_table.setSortingEnabled(True)
        self.summary_label.setText(f"Total fines: {len(fines)} | Showing: {len(fines)}")
    
    def filter_table(self):
        """Filter table based on search and type"""
        search_text = self.search_input.text().lower()
        type_filter = self.type_filter.currentText().lower()
        
        visible_count = 0
        for row in range(self.fines_table.rowCount()):
            show = True
            
            # Search filter
            if search_text:
                member = self.fines_table.item(row, 1).text().lower()
                book = self.fines_table.item(row, 3).text().lower()
                show = search_text in member or search_text in book
            
            # Type filter
            if show and type_filter != "all types":
                fine_type = self.fines_table.item(row, 2).text().lower()
                show = type_filter == fine_type
            
            self.fines_table.setRowHidden(row, not show)
            if show:
                visible_count += 1
        
        total = self.fines_table.rowCount()
        self.summary_label.setText(f"Total fines: {total} | Showing: {visible_count}")
    
    def show_actions_menu(self, fine):
        """Show actions menu for a fine"""
        menu = QMenu(self)
        
        if fine['status'] == 'pending':
            pay_action = menu.addAction("💳 Record Payment")
            pay_action.triggered.connect(lambda: self.pay_fine_dialog(fine))
            
            waive_action = menu.addAction("✓ Waive Fine")
            waive_action.triggered.connect(lambda: self.waive_fine_dialog(fine))
        
        view_action = menu.addAction("👁 View Details")
        view_action.triggered.connect(lambda: self.view_fine_details(fine))
        
        if fine['status'] == 'pending':
            delete_action = menu.addAction("🗑 Delete Fine")
            delete_action.triggered.connect(lambda: self.delete_fine(fine['id']))
        
        menu.exec(self.cursor().pos())
    
    def pay_fine_dialog(self, fine):
        """Show dialog to record fine payment"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Record Fine Payment")
        dialog.setMinimumWidth(400)
        
        layout = QFormLayout()
        
        # Display fine info
        info_label = QLabel(f"Fine for: {fine['member_name']}\nAmount: {FINE_CURRENCY}{fine['amount']:.2f}")
        info_label.setStyleSheet("font-weight: bold; padding: 10px; background-color: #f7fafc; border-radius: 4px;")
        layout.addRow(info_label)
        
        # Payment amount
        amount_spin = QDoubleSpinBox()
        amount_spin.setPrefix(f"{FINE_CURRENCY}")
        amount_spin.setDecimals(2)
        amount_spin.setMaximum(fine['amount'])
        amount_spin.setValue(fine['amount'])
        layout.addRow("Amount Paid:", amount_spin)
        
        # Payment method
        method_combo = QComboBox()
        method_combo.addItems(["Cash", "Credit Card", "Debit Card", "Online Transfer", "Check"])
        layout.addRow("Payment Method:", method_combo)
        
        # Buttons
        btn_layout = QHBoxLayout()
        pay_btn = QPushButton("Record Payment")
        pay_btn.clicked.connect(dialog.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(pay_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)
        
        dialog.setLayout(layout)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            amount = amount_spin.value()
            method = method_combo.currentText().lower()
            
            if self.controller.pay_fine(fine['id'], amount, method):
                QMessageBox.information(self, "Success", "Payment recorded successfully!")
                self.load_fines()
            else:
                QMessageBox.warning(self, "Error", "Failed to record payment")
    
    def waive_fine_dialog(self, fine):
        """Show dialog to waive a fine"""
        reason, ok = QMessageBox.getText(self, "Waive Fine",
                                        f"Reason for waiving {FINE_CURRENCY}{fine['amount']:.2f} fine:")
        
        if ok and reason:
            if self.controller.waive_fine(fine['id'], self.current_user_id, reason):
                QMessageBox.information(self, "Success", "Fine waived successfully!")
                self.load_fines()
            else:
                QMessageBox.warning(self, "Error", "Failed to waive fine")
    
    def view_fine_details(self, fine):
        """Show detailed fine information"""
        details = f"""
        <b>Fine Details</b><br><br>
        <b>Fine ID:</b> {fine['id']}<br>
        <b>Member:</b> {fine['member_name']}<br>
        <b>Type:</b> {fine['fine_type']}<br>
        <b>Book:</b> {fine['book_title'] or 'N/A'}<br>
        <b>Amount:</b> {FINE_CURRENCY}{fine['amount']:.2f}<br>
        <b>Status:</b> {fine['status']}<br>
        <b>Issued Date:</b> {fine['issued_date']}<br>
        <b>Days Overdue:</b> {fine['days_overdue']}<br>
        <b>Reason:</b> {fine['reason'] or 'N/A'}<br>
        """
        
        if fine['status'] == 'paid':
            details += f"""
            <b>Paid Date:</b> {fine['paid_date']}<br>
            <b>Paid Amount:</b> {FINE_CURRENCY}{fine['paid_amount']:.2f}<br>
            <b>Payment Method:</b> {fine['payment_method']}<br>
            """
        elif fine['status'] == 'waived':
            details += f"""
            <b>Waived Reason:</b> {fine['waived_reason']}<br>
            """
        
        msg = QMessageBox(self)
        msg.setWindowTitle("Fine Details")
        msg.setTextFormat(Qt.TextFormat.RichText)
        msg.setText(details)
        msg.exec()
    
    def delete_fine(self, fine_id):
        """Delete a fine"""
        reply = QMessageBox.question(self, "Confirm Delete",
                                    "Are you sure you want to delete this fine?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.controller.delete_fine(fine_id):
                QMessageBox.information(self, "Success", "Fine deleted successfully!")
                self.load_fines()
            else:
                QMessageBox.warning(self, "Error", "Failed to delete fine")
    
    def add_manual_fine(self):
        """Show dialog to add a manual fine"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Manual Fine")
        dialog.setMinimumWidth(500)
        
        layout = QFormLayout()
        
        # Member ID
        member_input = QLineEdit()
        member_input.setPlaceholderText("Enter member ID")
        layout.addRow("Member ID:", member_input)
        
        # Fine type
        type_combo = QComboBox()
        type_combo.addItems(["Overdue", "Damage", "Lost", "Other"])
        layout.addRow("Fine Type:", type_combo)
        
        # Amount
        amount_spin = QDoubleSpinBox()
        amount_spin.setPrefix(f"{FINE_CURRENCY}")
        amount_spin.setDecimals(2)
        amount_spin.setMaximum(10000)
        amount_spin.setValue(FINE_PER_DAY)
        layout.addRow("Amount:", amount_spin)
        
        # Reason
        reason_input = QTextEdit()
        reason_input.setMaximumHeight(80)
        reason_input.setPlaceholderText("Enter reason for fine")
        layout.addRow("Reason:", reason_input)
        
        # Buttons
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Add Fine")
        add_btn.clicked.connect(dialog.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)
        
        dialog.setLayout(layout)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
                        try:
                            member_id = member_input.text().strip()
                            if not member_id:
                                QMessageBox.warning(self, "Error", "Please enter a member ID")
                                return
                                
                            fine_type = type_combo.currentText().lower()
                            amount = amount_spin.value()
                            reason = reason_input.toPlainText()
                            
                            fine_id = self.controller.create_fine(
                                member_id=member_id,
                                amount=amount,
                                fine_type=fine_type,
                                reason=reason
                            )
                            
                            if fine_id:
                                QMessageBox.information(self, "Success", "Fine added successfully!")
                                self.load_fines()
                            else:
                                QMessageBox.warning(self, "Error", "Failed to add fine")
                        except Exception as e:
                            QMessageBox.warning(self, "Error", f"Failed to add fine: {str(e)}")

    def edit_fine_dialog(self, fine):
        """Show dialog to edit an existing fine"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Edit Fine")
        dialog.setMinimumWidth(450)

        layout = QFormLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        # Member info (read-only)
        member_label = QLabel(f"{fine.get('member_name', 'Unknown')} (ID: {fine.get('member_id', 'N/A')})")
        member_label.setStyleSheet("font-weight: bold; color: #334155;")
        layout.addRow("Member:", member_label)

        # Fine type
        type_combo = QComboBox()
        type_combo.addItems(["overdue", "damage", "lost", "other"])
        type_combo.setCurrentText(fine.get('fine_type') or 'overdue')
        layout.addRow("Type:", type_combo)

        # Amount
        amount_spin = QDoubleSpinBox()
        amount_spin.setPrefix(f"{FINE_CURRENCY}")
        amount_spin.setDecimals(2)
        amount_spin.setMaximum(10000)
        amount_spin.setValue(float(fine.get('amount') or 0))
        layout.addRow("Amount:", amount_spin)

        # Days overdue
        days_spin = QSpinBox()
        days_spin.setRange(0, 999)
        days_spin.setValue(int(fine.get('days_overdue') or 0))
        layout.addRow("Days Overdue:", days_spin)

        # Reason
        reason_input = QTextEdit()
        reason_input.setMaximumHeight(60)
        reason_input.setPlainText(fine.get('reason') or '')
        layout.addRow("Reason:", reason_input)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)

        save_btn = QPushButton("Save Changes")
        save_btn.setStyleSheet(
            "QPushButton { background: #0D9488; color: white; border: none;"
            " border-radius: 6px; padding: 10px 20px; font-weight: 600; }"
            "QPushButton:hover { background: #0F766E; }"
        )

        if fine.get('status') == 'pending':
            pay_btn = QPushButton("Mark Paid")
            pay_btn.setStyleSheet(
                "QPushButton { background: #10B981; color: white; border: none;"
                " border-radius: 6px; padding: 10px 20px; font-weight: 600; }"
                "QPushButton:hover { background: #059669; }"
            )
            btn_layout.addWidget(pay_btn)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet(
            "QPushButton { background: #F1F5F9; color: #475569; border: 1px solid #E2E8F0;"
            " border-radius: 6px; padding: 10px 20px; font-weight: 600; }"
            "QPushButton:hover { background: #E2E8F0; }"
        )

        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)

        dialog.setLayout(layout)

        save_btn.clicked.connect(
            lambda: self._save_fine_edit(
                fine['id'], amount_spin.value(), type_combo.currentText(),
                days_spin.value(), reason_input.toPlainText(), dialog
            )
        )
        if fine.get('status') == 'pending':
            pay_btn.clicked.connect(
                lambda: self._pay_fine(fine['id'], amount_spin.value(), dialog)
            )
        cancel_btn.clicked.connect(dialog.reject)

        dialog.exec()

    def _save_fine_edit(self, fine_id, amount, fine_type, days_overdue, reason, dialog):
        """Save fine edits"""
        try:
            if self.controller.update_fine(fine_id, amount, fine_type, days_overdue, reason):
                QMessageBox.information(self, "Success", "Fine updated successfully!")
                self.load_fines()
                dialog.accept()
            else:
                QMessageBox.warning(self, "Error", "Failed to update fine")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to update fine: {str(e)}")

    def _pay_fine(self, fine_id, amount, dialog):
        """Pay fine and close dialog"""
        if self.controller.pay_fine(fine_id, amount):
            QMessageBox.information(self, "Success", "Payment recorded successfully!")
            self.load_fines()
            dialog.accept()
        else:
            QMessageBox.warning(self, "Error", "Failed to record payment")