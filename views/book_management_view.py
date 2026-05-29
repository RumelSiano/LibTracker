import sys
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog, QPrintPreviewDialog
from controllers.book_controller import BookController
from datetime import datetime, date


class RecordBorrowingDialog(QDialog):
    """Separate dialog window for recording book borrowings"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_widget = parent
        self.controller = BookController() if not parent else parent.controller
        
        self.setWindowTitle("Record Borrowing")
        self.setFixedSize(450, 650)
        self.setStyleSheet("background-color: white; border-radius: 8px;")

        # Main Layout
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(15)

        # Header Section
        header_layout = QVBoxLayout()
        title_label = QLabel("Record Borrowing")
        title_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #1e293b; border: none;")
        
        subtitle_label = QLabel("Assign a book to a member")
        subtitle_label.setStyleSheet("font-size: 14px; color: #64748b; border: none;")
        
        header_layout.addWidget(title_label)
        header_layout.addWidget(subtitle_label)
        layout.addLayout(header_layout)

        # Form Fields Utility
        def add_field(label_text, widget):
            lbl = QLabel(label_text)
            lbl.setStyleSheet("font-weight: bold; color: #334155; font-size: 13px; margin-top: 5px;")
            layout.addWidget(lbl)
            
            widget.setStyleSheet("""
                background-color: #f8fafc; 
                border: 1px solid #e2e8f0; 
                border-radius: 6px; 
                padding: 8px; 
                color: #1e293b;
            """)
            widget.setFixedHeight(40)
            layout.addWidget(widget)

        # 1. Select Book Dropdown
        self.book_select = QComboBox()
        self.book_select.addItem("-- Select an available book --")
        add_field("Select Book", self.book_select)

        # 2. Member ID
        self.member_id_input = QLineEdit()
        self.member_id_input.setPlaceholderText("Enter member ID")
        add_field("Member ID", self.member_id_input)
        
        # 3. Member Name (auto-filled)
        self.member_name_input = QLineEdit()
        self.member_name_input.setPlaceholderText("Member name will appear here")
        self.member_name_input.setReadOnly(True)
        add_field("Member Name", self.member_name_input)
        
        # Add lookup button
        lookup_layout = QHBoxLayout()
        lookup_btn = QPushButton("Look up Member")
        lookup_btn.setFixedHeight(40)
        lookup_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        lookup_btn.clicked.connect(self.lookup_member)
        lookup_layout.addWidget(lookup_btn)
        layout.addLayout(lookup_layout)
        
        # Connect member ID input to auto-lookup
        self.member_id_input.textChanged.connect(self.auto_lookup_member)

        # 4. Due Date
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setMinimumDate(QDate.currentDate())  # Prevent past dates
        self.date_input.setDate(QDate.currentDate().addDays(14))
        add_field("Due Date", self.date_input)

        # 5. Notes (Optional)
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Any additional details...")
        self.notes_input.setFixedHeight(80)
        self.notes_input.setStyleSheet("""
            background-color: #f8fafc; 
            border: 1px solid #e2e8f0; 
            border-radius: 6px; 
            padding: 8px; 
            color: #1e293b;
        """)
        notes_lbl = QLabel("Notes (Optional)")
        notes_lbl.setStyleSheet("font-weight: bold; color: #334155; font-size: 13px; margin-top: 5px;")
        layout.addWidget(notes_lbl)
        layout.addWidget(self.notes_input)

        # Bottom Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setFixedSize(100, 45)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: white; border: 1px solid #e2e8f0; 
                color: #1e293b; font-weight: bold; border-radius: 6px;
            }
            QPushButton:hover { background-color: #f1f5f9; }
        """)
        self.cancel_btn.clicked.connect(self.reject)
        
        self.record_btn = QPushButton("Record Borrowing")
        self.record_btn.setFixedSize(150, 45)
        self.record_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb; color: white; 
                font-weight: bold; border-radius: 6px;
            }
            QPushButton:hover { background-color: #1d4ed8; }
        """)
        self.record_btn.clicked.connect(self.record_borrowing)

        button_layout.addWidget(self.cancel_btn)
        button_layout.addWidget(self.record_btn)
        
        layout.addStretch()
        layout.addLayout(button_layout)

        self.setLayout(layout)
        
        # Load available books
        self.load_available_books()
    
    def load_available_books(self):
        """Load available books into the dropdown"""
        try:
            self.book_select.clear()
            self.book_select.addItem("-- Select an available book --")
            
            # Get available books from database
            available_books = self.controller.get_available_books()
            
            for book in available_books:
                book_id = book.get('id', '')
                title = book.get('title', 'Unknown Title')
                author = book.get('author', 'Unknown Author')
                display_text = f"{title} by {author} (ID: {book_id})"
                self.book_select.addItem(display_text, book)
        except Exception as e:
            print(f"Error loading available books: {e}")
    
    def auto_lookup_member(self):
        """Auto-lookup member details when ID is entered"""
        member_id = self.member_id_input.text().strip()
        if len(member_id) >= 3:
            try:
                from controllers.member_controller import MemberController
                member_controller = MemberController()
                
                # Get all members and find matching ID
                members = member_controller.get_all_members()
                member_found = None
                
                for member in members:
                    if str(member.get('member_id', member.get('id', ''))) == member_id:
                        member_found = member
                        break
                
                if member_found:
                    self.member_name_input.setText(member_found['name'])
                    self.member_name_input.setStyleSheet("""
                        background-color: #f0fdf4;
                        border: 1px solid #86efac;
                        border-radius: 6px;
                        padding: 8px;
                        color: #166534;
                    """)
                else:
                    self.member_name_input.setText("Member not found")
                    self.member_name_input.setStyleSheet("""
                        background-color: #fef2f2;
                        border: 1px solid #fca5a5;
                        border-radius: 6px;
                        padding: 8px;
                        color: #991b1b;
                    """)
            except Exception as e:
                print(f"Error looking up member: {e}")
    
    def lookup_member(self):
        """Open a dialog to browse and select members"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Select Member")
        dialog.setModal(True)
        dialog.setMinimumSize(600, 400)
        
        layout = QVBoxLayout(dialog)
        
        # Search field
        search_input = QLineEdit()
        search_input.setPlaceholderText("Search by member ID or name...")
        layout.addWidget(search_input)
        
        # Members table
        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["Member ID", "Name", "Email", "Status"])
        table.horizontalHeader().setStretchLastSection(True)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(table)
        
        def load_members(search_text=""):
            try:
                from controllers.member_controller import MemberController
                member_controller = MemberController()
                
                # Get all members from Member Management
                all_members = member_controller.get_all_members()
                
                # Filter by search text if provided
                if search_text:
                    search_lower = search_text.lower()
                    members = [m for m in all_members 
                              if search_lower in str(m.get('member_id', m.get('id', ''))).lower() 
                              or search_lower in m.get('name', '').lower()]
                else:
                    members = all_members
                
                table.setRowCount(len(members))
                for row, member in enumerate(members):
                    member_id = str(member.get('member_id', member.get('id', '')))
                    name = str(member.get('name', ''))
                    email = str(member.get('email', ''))
                    status = str(member.get('status', 'Active'))
                    
                    table.setItem(row, 0, QTableWidgetItem(member_id))
                    table.setItem(row, 1, QTableWidgetItem(name))
                    table.setItem(row, 2, QTableWidgetItem(email))
                    
                    # Style status
                    status_item = QTableWidgetItem(status)
                    if status == "Active":
                        status_item.setForeground(QColor("#38a169"))
                    else:
                        status_item.setForeground(QColor("#e53e3e"))
                    table.setItem(row, 3, status_item)
                    
            except Exception as e:
                print(f"Error loading members: {e}")
        
        def on_member_selected():
            current_row = table.currentRow()
            if current_row >= 0:
                member_id = table.item(current_row, 0).text()
                member_name = table.item(current_row, 1).text()
                self.member_id_input.setText(member_id)
                self.member_name_input.setText(member_name)
                self.member_name_input.setStyleSheet("""
                    background-color: #f0fdf4;
                    border: 1px solid #86efac;
                    border-radius: 6px;
                    padding: 8px;
                    color: #166534;
                """)
                dialog.accept()
        
        table.doubleClicked.connect(on_member_selected)
        search_input.textChanged.connect(load_members)
        
        # Buttons
        button_layout = QHBoxLayout()
        select_btn = QPushButton("Select")
        select_btn.clicked.connect(on_member_selected)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        button_layout.addStretch()
        button_layout.addWidget(select_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        load_members()
        dialog.exec()
    
    # [CRUD:Borrowings:Create] ── RecordBorrowingDialog: validate and submit ──
    def record_borrowing(self):
        """Record the borrowing"""
        # Validate inputs
        if self.book_select.currentIndex() == 0:
            QMessageBox.warning(self, "Validation Error", "Please select a book.")
            return
        
        member_id = self.member_id_input.text().strip()
        member_name = self.member_name_input.text().strip()
        
        if not member_id:
            QMessageBox.warning(self, "Validation Error", "Please enter a member ID.")
            return
        
        if not member_name or member_name == "Member not found":
            QMessageBox.warning(self, "Validation Error", "Please select a valid member.")
            return
        
        # Get book data
        book_data = self.book_select.currentData()
        if not book_data:
            QMessageBox.warning(self, "Error", "Invalid book selection.")
            return
        
        book_id = book_data.get('id', '')
        due_date = self.date_input.date().toString("yyyy-MM-dd")
        notes = self.notes_input.toPlainText().strip()
        
        # Record the borrowing
        try:
            success = self.controller.record_borrowing(
                book_id=book_id,
                borrower_name=member_name,
                due_date=due_date,
                notes=notes if notes else None,
                member_id=member_id
            )
            
            if success:
                # Show receipt dialog
                self.show_receipt_dialog(book_data, member_name, member_id, due_date, notes)
                
                # Refresh parent if available
                if self.parent_widget and hasattr(self.parent_widget, 'load_current_borrowings'):
                    self.parent_widget.load_current_borrowings()
                if self.parent_widget and hasattr(self.parent_widget, 'load_available_books'):
                    self.parent_widget.load_available_books()
                
                self.accept()  # Close dialog with accepted status
            else:
                QMessageBox.warning(self, "Error", "Failed to record borrowing. Please try again.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred: {str(e)}")
    
    def show_receipt_dialog(self, book_data, member_name, member_id, due_date, notes):
        """Show a receipt dialog with print and save options"""
        receipt_dialog = QDialog(self)
        receipt_dialog.setWindowTitle("Borrowing Receipt")
        receipt_dialog.setMinimumSize(600, 550)
        
        layout = QVBoxLayout(receipt_dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Create receipt content
        receipt_text = self.generate_receipt_html(book_data, member_name, member_id, due_date, notes)
        
        # Text browser to display receipt
        receipt_display = QTextBrowser()
        receipt_display.setHtml(receipt_text)
        receipt_display.setStyleSheet("""
            QTextBrowser {
                background-color: white;
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        layout.addWidget(receipt_display)
        
        # Buttons layout
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        # Print button
        print_btn = QPushButton("Print Receipt")
        print_btn.setIcon(QIcon("./icon/print.svg") if QIcon("./icon/print.svg").availableSizes() else QIcon())
        print_btn.setFixedSize(140, 45)
        print_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
        """)
        print_btn.clicked.connect(lambda: self.print_receipt(receipt_text))
        
        # Save as PDF button
        save_pdf_btn = QPushButton("Save as PDF")
        save_pdf_btn.setFixedSize(140, 45)
        save_pdf_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        save_pdf_btn.clicked.connect(lambda: self.save_receipt_as_pdf(receipt_text, member_name, book_data.get('title', 'book')))
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.setFixedSize(100, 45)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #6b7280;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #4b5563;
            }
        """)
        close_btn.clicked.connect(receipt_dialog.accept)
        
        button_layout.addWidget(print_btn)
        button_layout.addWidget(save_pdf_btn)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        receipt_dialog.exec()
    
    def generate_receipt_html(self, book_data, member_name, member_id, due_date, notes):
        """Generate HTML formatted receipt"""
        borrow_date = datetime.now().strftime("%Y-%m-%d")
        transaction_id = f"BRW{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        book_title = book_data.get('title', 'N/A')
        book_author = book_data.get('author', 'N/A')
        book_id = book_data.get('id', 'N/A')
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    padding: 20px;
                }}
                .receipt {{
                    max-width: 500px;
                    margin: 0 auto;
                    border: 2px solid #333;
                    padding: 20px;
                }}
                h1 {{
                    text-align: center;
                    margin: 0 0 10px 0;
                    font-size: 24px;
                }}
                h2 {{
                    text-align: center;
                    margin: 0 0 20px 0;
                    font-size: 16px;
                    font-weight: normal;
                    color: #666;
                }}
                .info {{
                    margin: 15px 0;
                    padding: 10px 0;
                    border-bottom: 1px solid #ddd;
                }}
                .info:last-child {{
                    border-bottom: none;
                }}
                .label {{
                    font-weight: bold;
                    display: inline-block;
                    width: 150px;
                }}
                .dates {{
                    background: #f9f9f9;
                    padding: 15px;
                    margin: 15px 0;
                    border: 1px solid #ddd;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 20px;
                    padding-top: 15px;
                    border-top: 1px dashed #999;
                    font-size: 12px;
                    color: #666;
                }}
            </style>
        </head>
        <body>
            <div class="receipt">
                <h1>LibTracker</h1>
                <h2>Borrowing Receipt</h2>
                
                <div class="info">
                    <div><span class="label">Transaction ID:</span> {transaction_id}</div>
                    <div><span class="label">Date:</span> {borrow_date}</div>
                </div>
                
                <div class="info">
                    <div><span class="label">Member Name:</span> {member_name}</div>
                    <div><span class="label">Member ID:</span> {member_id}</div>
                </div>
                
                <div class="info">
                    <div><span class="label">Book Title:</span> {book_title}</div>
                    <div><span class="label">Author:</span> {book_author}</div>
                    <div><span class="label">Book ID:</span> {book_id}</div>
                </div>
                
                <div class="dates">
                    <div><span class="label">Borrowed On:</span> {borrow_date}</div>
                    <div><span class="label">Due Date:</span> {due_date}</div>
                </div>
                
                {f'<div class="info"><span class="label">Notes:</span> {notes}</div>' if notes else ''}
                
                <div class="footer">
                    <p>Please return by due date to avoid late fees.</p>
                    <p>LibTracker System</p>
                </div>
            </div>
        </body>
        </html>
        """
        return html
    
    def print_receipt(self, receipt_html):
        """Print the receipt"""
        try:
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            
            print_dialog = QPrintDialog(printer, self)
            if print_dialog.exec() == QDialog.DialogCode.Accepted:
                document = QTextDocument()
                document.setHtml(receipt_html)
                document.print(printer)
                QMessageBox.information(self, "Success", "Receipt sent to printer!")
        except Exception as e:
            QMessageBox.warning(self, "Print Error", f"Failed to print receipt: {str(e)}")
    
    def save_receipt_as_pdf(self, receipt_html, member_name, book_title):
        """Save the receipt as PDF"""
        try:
            # Create safe filename
            safe_member_name = "".join(c for c in member_name if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_book_title = "".join(c for c in book_title if c.isalnum() or c in (' ', '-', '_')).strip()[:30]
            default_filename = f"Receipt_{safe_member_name}_{safe_book_title}_{datetime.now().strftime('%Y%m%d')}.pdf"
            
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save Receipt as PDF",
                default_filename,
                "PDF Files (*.pdf)"
            )
            
            if file_path:
                printer = QPrinter(QPrinter.PrinterMode.HighResolution)
                printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
                printer.setOutputFileName(file_path)
                
                document = QTextDocument()
                document.setHtml(receipt_html)
                document.print(printer)
                
                QMessageBox.information(self, "Success", f"Receipt saved as PDF:\n{file_path}")
        except Exception as e:
            QMessageBox.warning(self, "Save Error", f"Failed to save PDF: {str(e)}")


class BookManagementPage(QWidget):
    def __init__(self):
        super().__init__()
        self.controller = BookController()
        self.current_books = []
        self.init_ui()
        self.setup_refresh_timer()
        
        # Load initial data
        self.load_books()
        self.load_categories()  # Load categories on initialization
        
        print("BookManagementPage initialized successfully")
        
    def setup_refresh_timer(self):
        """Setup automatic refresh timer"""
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.load_books)
        self.refresh_timer.start(60000)  # Refresh every minute
        
    def init_ui(self):
        # Set main styling
        self.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                font-family: 'Segoe UI', sans-serif;
            }
            QTabWidget::pane {
                border: 1px solid #dee2e6;
                border-radius: 8px;
                background-color: white;
            }
            QTabWidget::tab-bar {
                alignment: center;
            }
            QTabBar::tab {
                background-color: #e9ecef;
                color: #495057;
                border: 1px solid #dee2e6;
                padding: 12px 24px;
                margin-right: 2px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                font-weight: 600;
                min-width: 120px;
            }
            QTabBar::tab:selected {
                background-color: white;
                color: #2c3e50;
                border-bottom: 1px solid white;
            }
            QTabBar::tab:hover:!selected {
                background-color: #f1f3f4;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        
        # Add Book Tab
        self.add_book_tab = self.create_add_book_tab()
        self.tab_widget.addTab(self.add_book_tab, "Add Book")
        
        # Manage Categories Tab
        self.categories_tab = self.create_categories_tab()
        self.tab_widget.addTab(self.categories_tab, "Manage Categories")
        
        # Books List Tab
        self.books_tab = self.create_books_tab()
        self.tab_widget.addTab(self.books_tab, "Browse Books")
        
        # Current Borrowings Tab
        self.current_borrowings_tab = self.create_current_borrowings_tab()
        self.tab_widget.addTab(self.current_borrowings_tab, "Current Borrowings")
        
        # History Tab
        self.history_tab = self.create_history_tab()
        self.tab_widget.addTab(self.history_tab, "History")
        
        layout.addWidget(self.tab_widget)
        self.setLayout(layout)
    
    def create_add_book_tab(self):
        """Create the add book tab — card layout with logical sections."""
        tab = QWidget()
        outer = QVBoxLayout(tab)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # ── Title bar ──
        header = QHBoxLayout()
        title = QLabel("Add New Book")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #1E3A5F; border: none; background: transparent;")
        header.addWidget(title)
        header.addStretch()
        outer.addLayout(header)
        outer.addSpacing(12)

        # ── Scroll area ──
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        form_widget = QWidget()
        form_widget.setStyleSheet("QWidget { background: transparent; }")
        form_layout = QVBoxLayout(form_widget)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(0)

        # ── Card ──
        card = QFrame()
        card.setStyleSheet(
            "QFrame#addBookCard { background: white; border: 1px solid #E2E8F0; border-radius: 12px; }"
        )
        card.setObjectName("addBookCard")
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(28, 24, 28, 24)
        card_lay.setSpacing(0)

        # ═══════ helpers ═══════

        def _sep():
            line = QFrame()
            line.setFrameShape(QFrame.Shape.HLine)
            line.setStyleSheet(
                "QFrame { color: #E2E8F0; background: transparent;"
                " border: none; max-height: 1px; margin: 14px 0; }"
            )
            return line

        def _row(label_text, widget):
            """Label (120px left) + widget (stretch right)."""
            row = QHBoxLayout()
            row.setSpacing(12)
            lbl = QLabel(label_text)
            lbl.setFixedWidth(120)
            lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
            lbl.setStyleSheet("color: #334155; border: none; background: transparent;")
            row.addWidget(lbl)
            row.addWidget(widget, 1)
            return row

        def _pair(label1, w1, label2, w2):
            """Two labeled widgets side-by-side in equal columns."""
            row = QHBoxLayout()
            row.setSpacing(16)
            for lbl_text, w in ((label1, w1), (label2, w2)):
                col = QHBoxLayout()
                col.setSpacing(6)
                l = QLabel(lbl_text)
                l.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
                l.setStyleSheet("color: #334155; border: none; background: transparent;")
                col.addWidget(l)
                col.addWidget(w, 1)
                row.addLayout(col, 1)
            return row

        def _inp(placeholder="", h=38):
            w = QLineEdit()
            w.setPlaceholderText(placeholder)
            w.setFixedHeight(h)
            return w

        def _spin(min_v, max_v, default, h=38):
            w = QSpinBox()
            w.setRange(min_v, max_v)
            w.setValue(default)
            w.setFixedHeight(h)
            return w

        def _combo(items=None, h=38):
            w = QComboBox()
            w.setFixedHeight(h)
            if items:
                w.addItems(items)
            return w

        # ═══════ Section 1: Core info ═══════

        self.title_input = _inp("Enter book title")
        card_lay.addLayout(_row("Title *", self.title_input))
        card_lay.addSpacing(10)

        self.author_input = _inp("Enter author name")
        card_lay.addLayout(_row("Author *", self.author_input))
        card_lay.addSpacing(10)

        self.isbn_input = _inp("e.g. 978-0123456789")
        card_lay.addLayout(_row("ISBN *", self.isbn_input))

        card_lay.addWidget(_sep())

        # ═══════ Section 2: Classification ═══════

        cat_w = QWidget()
        cat_lay = QHBoxLayout(cat_w)
        cat_lay.setContentsMargins(0, 0, 0, 0)
        cat_lay.setSpacing(6)
        self.category_combo = _combo()
        cat_lay.addWidget(self.category_combo, 1)
        refresh_btn = QPushButton("⟳")
        refresh_btn.setFixedSize(38, 38)
        refresh_btn.setToolTip("Refresh categories")
        refresh_btn.setStyleSheet(
            "QPushButton { background: #0D9488; color: white; border: none;"
            " border-radius: 8px; font-size: 14px; font-weight: bold; }"
            "QPushButton:hover { background: #0F766E; }"
        )
        refresh_btn.clicked.connect(self.load_categories)
        cat_lay.addWidget(refresh_btn)

        self.publisher_input = _inp("Publisher (optional)")

        card_lay.addLayout(_pair("Category *", cat_w, "Publisher", self.publisher_input))
        card_lay.addSpacing(10)

        cur_year = datetime.now().year
        self.year_input = _spin(1000, cur_year, cur_year)
        self.purpose_combo = _combo(["Borrow", "Reference"])

        card_lay.addLayout(_pair("Year", self.year_input, "Purpose", self.purpose_combo))

        card_lay.addWidget(_sep())

        # ═══════ Section 3: Inventory ═══════

        copies_w = QWidget()
        copies_lay = QHBoxLayout(copies_w)
        copies_lay.setContentsMargins(0, 0, 0, 0)
        copies_lay.setSpacing(8)
        self.copies_input = _spin(1, 1000, 1)
        self.copies_input.valueChanged.connect(self.update_available_copies)
        copies_lay.addWidget(self.copies_input)
        avail_lbl = QLabel("Available")
        avail_lbl.setFont(QFont("Segoe UI", 11))
        avail_lbl.setStyleSheet("color: #64748B; border: none; background: transparent;")
        copies_lay.addWidget(avail_lbl)
        self.available_input = _spin(0, 1000, 1)
        copies_lay.addWidget(self.available_input)

        card_lay.addLayout(_row("Total Copies *", copies_w))

        card_lay.addWidget(_sep())

        # ═══════ Section 4: Description ═══════

        desc_lbl = QLabel("Description")
        desc_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        desc_lbl.setStyleSheet("color: #334155; border: none; background: transparent;")
        card_lay.addWidget(desc_lbl)
        card_lay.addSpacing(6)

        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(80)
        self.description_input.setPlaceholderText(
            "Enter book description, summary, or notes (optional)"
        )
        card_lay.addWidget(self.description_input)

        card_lay.addSpacing(18)

        # ═══════ Buttons ═══════

        btn_lay = QHBoxLayout()
        btn_lay.setSpacing(12)

        add_btn = QPushButton("Add Book")
        add_btn.setFixedHeight(42)
        add_btn.setMinimumWidth(140)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setStyleSheet(
            "QPushButton { background: #0D9488; color: white; border: none;"
            " border-radius: 8px; font-size: 14px; font-weight: 600; }"
            "QPushButton:hover { background: #0F766E; }"
            "QPushButton:pressed { background: #115E59; }"
        )
        add_btn.clicked.connect(self.add_book)

        clear_btn = QPushButton("Clear Form")
        clear_btn.setFixedHeight(42)
        clear_btn.setMinimumWidth(120)
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.setStyleSheet(
            "QPushButton { background: #F1F5F9; color: #475569; border: 1px solid #E2E8F0;"
            " border-radius: 8px; font-size: 14px; font-weight: 600; }"
            "QPushButton:hover { background: #E2E8F0; color: #334155; }"
        )
        clear_btn.clicked.connect(self.clear_add_book_form)

        btn_lay.addWidget(add_btn)
        btn_lay.addWidget(clear_btn)
        btn_lay.addStretch()
        card_lay.addLayout(btn_lay)

        form_layout.addWidget(card)
        scroll.setWidget(form_widget)
        outer.addWidget(scroll)

        self.load_categories()
        return tab
    
    # [CRUD:Categories:Read] ── Load categories into Add Book combo box ──
    def load_categories(self):
        """Load categories into the combo box"""
        try:
            print("Loading categories into combo box...")
            categories = self.controller.get_all_categories()
            self.category_combo.clear()
            
            if categories and len(categories) > 0:
                print(f"Found {len(categories)} categories")
                for category in categories:
                    self.category_combo.addItem(category['name'])
                    print(f"  Added category: {category['name']}")
            else:
                print("No categories found in database")
                self.category_combo.addItem("-- No categories available --")
        except Exception as e:
            print(f"Error loading categories: {e}")
            import traceback
            traceback.print_exc()
            self.category_combo.clear()
            self.category_combo.addItem("-- Error loading categories --")
    
    def create_categories_tab(self):
        """Create the manage categories tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        # ── Title ──
        title = QLabel("Manage Categories")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #1E3A5F; border: none; background: transparent;")
        layout.addWidget(title)

        # ── Add Category card ──
        add_frame = QFrame()
        add_frame.setStyleSheet(
            "QFrame#catAddCard { background: white; border: 1px solid #E2E8F0; border-radius: 12px; }"
        )
        add_frame.setObjectName("catAddCard")
        add_layout = QVBoxLayout(add_frame)
        add_layout.setContentsMargins(24, 20, 24, 20)
        add_layout.setSpacing(14)

        add_label = QLabel("Add New Category")
        add_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        add_label.setStyleSheet("color: #334155; border: none; background: transparent;")
        add_layout.addWidget(add_label)

        form_layout = QHBoxLayout()
        form_layout.setSpacing(12)

        self.new_category_name = QLineEdit()
        self.new_category_name.setPlaceholderText("Category name (e.g., Science Fiction)")
        self.new_category_name.setFixedHeight(38)
        form_layout.addWidget(self.new_category_name, 3)

        self.new_category_desc = QLineEdit()
        self.new_category_desc.setPlaceholderText("Description (optional)")
        self.new_category_desc.setFixedHeight(38)
        form_layout.addWidget(self.new_category_desc, 4)

        add_cat_btn = QPushButton("Add Category")
        add_cat_btn.setFixedHeight(38)
        add_cat_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_cat_btn.setStyleSheet(
            "QPushButton { background: #0D9488; color: white; border: none;"
            " border-radius: 8px; font-size: 13px; font-weight: 600; padding: 0 20px; }"
            "QPushButton:hover { background: #0F766E; }"
        )
        add_cat_btn.clicked.connect(self.add_category_action)
        form_layout.addWidget(add_cat_btn)

        add_layout.addLayout(form_layout)
        layout.addWidget(add_frame)

        # ── Existing Categories ──
        list_label = QLabel("Existing Categories")
        list_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        list_label.setStyleSheet("color: #334155; border: none; background: transparent;")
        layout.addWidget(list_label)

        self.categories_table = QTableWidget()
        self.categories_table.setColumnCount(4)
        self.categories_table.setHorizontalHeaderLabels(["ID", "Name", "Description", "Actions"])
        self.categories_table.horizontalHeader().setStretchLastSection(False)
        self.categories_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.categories_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        self.categories_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
        self.categories_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.categories_table.setColumnWidth(1, 160)
        self.categories_table.setColumnWidth(2, 180)
        self.categories_table.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.categories_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.categories_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.categories_table.setAlternatingRowColors(True)
        self.categories_table.verticalHeader().setVisible(False)
        self.categories_table.verticalHeader().setDefaultSectionSize(42)
        layout.addWidget(self.categories_table)

        self.load_categories_table()
        return tab
    # [CRUD:Categories:Read] ── Populate Existing Categories table ──
    def load_categories_table(self):
        """Load categories into the table"""
        try:
            categories = self.controller.get_all_categories()
            self.categories_table.setRowCount(len(categories))
            
            for row, category in enumerate(categories):
                # ID
                id_item = QTableWidgetItem(str(category['id']))
                id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.categories_table.setItem(row, 0, id_item)
                
                # Name
                name_item = QTableWidgetItem(category['name'])
                self.categories_table.setItem(row, 1, name_item)
                
                # Description
                desc_item = QTableWidgetItem(category['description'] or '')
                self.categories_table.setItem(row, 2, desc_item)
                
                # Actions
                actions_widget = QWidget()
                actions_widget.setStyleSheet("background: transparent;")
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(6, 4, 6, 4)
                actions_layout.setSpacing(6)
                actions_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

                edit_btn = QPushButton("Edit")
                edit_btn.setFixedSize(62, 26)
                edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                edit_btn.setStyleSheet(
                    "QPushButton { background: #0D9488; color: white; border: none;"
                    " border-radius: 5px; font-size: 11px; font-weight: 600;"
                    " padding: 0px; }"
                    "QPushButton:hover { background: #0F766E; }"
                )
                edit_btn.clicked.connect(lambda checked, cat=category: self.edit_category_action(cat))
                actions_layout.addWidget(edit_btn)

                delete_btn = QPushButton("Delete")
                delete_btn.setFixedSize(62, 26)
                delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                delete_btn.setStyleSheet(
                    "QPushButton { background: #DC2626; color: white; border: none;"
                    " border-radius: 5px; font-size: 11px; font-weight: 600;"
                    " padding: 0px; }"
                    "QPushButton:hover { background: #B91C1C; }"
                )
                delete_btn.clicked.connect(lambda checked, cat_id=category['id']: self.delete_category_action(cat_id))
                actions_layout.addWidget(delete_btn)

                self.categories_table.setCellWidget(row, 3, actions_widget)
                self.categories_table.setRowHeight(row, 42)
            
            print(f"Successfully loaded {len(categories)} categories into table")
                
        except Exception as e:
            print(f"Error loading categories table: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.warning(self, "Error", f"Failed to load categories: {str(e)}")
    
    # [CRUD:Categories:Create] ── Add new category from form ──
    def add_category_action(self):
        """Add a new category"""
        name = self.new_category_name.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Validation Error", "Please enter a category name")
            return
        
        description = self.new_category_desc.text().strip() or None
        
        print(f"Attempting to add category: '{name}'")
        
        try:
            result = self.controller.add_category(name, description)
            
            if result:
                QMessageBox.information(self, "Success", f"Category '{name}' added successfully!")
                self.new_category_name.clear()
                self.new_category_desc.clear()
                self.load_categories_table()
                self.load_categories()  # Refresh the combo box in Add Book tab
            else:
                QMessageBox.warning(self, "Error", "Category already exists or failed to add")
        except Exception as e:
            print(f"Exception adding category: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error", f"Failed to add category: {str(e)}")
    
    # [CRUD:Categories:Update] ── Edit category dialog ──
    def edit_category_action(self, category):
        """Edit an existing category."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Edit Category")
        dialog.setModal(True)
        dialog.setFixedSize(440, 240)
        dialog.setStyleSheet("QDialog { background: white; }")

        layout = QVBoxLayout(dialog)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 20, 24, 20)

        # ── Category Name ──
        name_label = QLabel("Category Name")
        name_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        name_label.setStyleSheet("color: #334155; border: none; background: transparent;")
        layout.addWidget(name_label)

        name_input = QLineEdit()
        name_input.setText(category['name'])
        name_input.setFixedHeight(38)
        layout.addWidget(name_input)

        # ── Description ──
        desc_label = QLabel("Description")
        desc_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        desc_label.setStyleSheet("color: #334155; border: none; background: transparent;")
        layout.addWidget(desc_label)

        desc_input = QLineEdit()
        desc_input.setText(category['description'] or '')
        desc_input.setFixedHeight(38)
        layout.addWidget(desc_input)

        layout.addStretch()

        # ── Buttons (right-aligned) ──
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(36)
        cancel_btn.setMinimumWidth(90)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setStyleSheet(
            "QPushButton { background: #F1F5F9; color: #475569; border: 1px solid #E2E8F0;"
            " border-radius: 8px; font-size: 13px; font-weight: 600; }"
            "QPushButton:hover { background: #E2E8F0; color: #334155; }"
        )
        cancel_btn.clicked.connect(dialog.reject)
        buttons_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Save Changes")
        save_btn.setFixedHeight(36)
        save_btn.setMinimumWidth(110)
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.setStyleSheet(
            "QPushButton { background: #0D9488; color: white; border: none;"
            " border-radius: 8px; font-size: 13px; font-weight: 600; }"
            "QPushButton:hover { background: #0F766E; }"
        )
        save_btn.clicked.connect(
            lambda: self.save_category_edit(
                category['id'], name_input.text(), desc_input.text(), dialog
            )
        )
        buttons_layout.addWidget(save_btn)

        layout.addLayout(buttons_layout)
        dialog.exec()
    
    def save_category_edit(self, category_id, name, description, dialog):
        """Save category edit"""
        name = name.strip()
        
        if not name:
            QMessageBox.warning(dialog, "Validation Error", "Please enter a category name")
            return
        
        description = description.strip() or None
        
        try:
            result = self.controller.update_category(category_id, name, description)
            
            if result:
                QMessageBox.information(self, "Success", f"Category updated successfully!")
                self.load_categories_table()
                self.load_categories()  # Refresh the combo box
                dialog.accept()
            else:
                QMessageBox.warning(self, "Error", "Category name already exists or failed to update")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update category: {str(e)}")
    
    # [CRUD:Categories:Delete] ── Delete category with confirmation ──
    def delete_category_action(self, category_id):
        """Delete a category"""
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this category?\n\nNote: Categories in use by books cannot be deleted.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                result = self.controller.delete_category(category_id)
                
                if result:
                    QMessageBox.information(self, "Success", "Category deleted successfully!")
                    self.load_categories_table()
                    self.load_categories()  # Refresh the combo box
                else:
                    QMessageBox.warning(
                        self, 
                        "Cannot Delete", 
                        "This category is currently in use by one or more books.\n\nPlease reassign or delete those books first."
                    )
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete category: {str(e)}")
    
    def create_books_tab(self):
        """Create the enhanced books browsing tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Enhanced search and filter section
        search_frame = QFrame()
        search_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 2px solid #e9ecef;
                border-radius: 12px;
                padding: 20px;
                margin: 5px;
            }
            QLineEdit {
                background-color: #f8f9fa;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                padding: 10px 15px;
                font-size: 14px;
                min-height: 20px;
            }
            QLineEdit:focus {
                border-color: #3498db;
                background-color: white;
            }
            QComboBox {
                background-color: #f8f9fa;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 14px;
                min-height: 20px;
                min-width: 150px;
            }
            QComboBox:hover {
                border-color: #a0aec0;
                background-color: #ffffff;
            }
            QComboBox:focus {
                border-color: #3498db;
                background-color: white;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 20px;
                font-size: 14px;
                font-weight: 600;
                min-height: 20px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        search_layout = QVBoxLayout(search_frame)
        search_layout.setSpacing(15)
        
        # Row 1: Search input
        search_row = QHBoxLayout()
        search_row.setSpacing(10)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by title, author, ISBN, or category...")
        self.search_input.textChanged.connect(self.search_books)
        search_row.addWidget(self.search_input)
        
        search_layout.addLayout(search_row)
        
        # Row 2: Filters and Action Buttons (Refresh and Clear Filters removed)
        filter_action_row = QHBoxLayout()
        filter_action_row.setSpacing(10)
        
        # Category filter
        self.category_filter = QComboBox()
        self.category_filter.addItem("All Categories")
        self.category_filter.currentTextChanged.connect(self.search_books)
        filter_action_row.addWidget(self.category_filter)
        
        # Purpose filter
        self.purpose_filter = QComboBox()
        self.purpose_filter.addItems(["All Purposes", "Borrow", "Reference"])
        self.purpose_filter.currentTextChanged.connect(self.search_books)
        filter_action_row.addWidget(self.purpose_filter)
        
        # Edit selected button (no emoji)
        self.edit_selected_btn = QPushButton("Edit")
        self.edit_selected_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        self.edit_selected_btn.clicked.connect(self.edit_selected_book)
        filter_action_row.addWidget(self.edit_selected_btn)
        
        # Delete selected button (no emoji)
        self.delete_selected_btn = QPushButton("Delete")
        self.delete_selected_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.delete_selected_btn.clicked.connect(self.delete_selected_book)
        filter_action_row.addWidget(self.delete_selected_btn)
        
        search_layout.addLayout(filter_action_row)
        
        layout.addWidget(search_frame)
        
        # Enhanced books table (Actions column removed)
        self.books_table = QTableWidget()
        self.books_table.setColumnCount(9)
        self.books_table.setHorizontalHeaderLabels([
            "ID", "Title", "Author", "ISBN", "Category", "Publisher", "Year", "Copies", "Available"
        ])
        
        # Modern table styling
        self.books_table.setStyleSheet("""
            QTableWidget {
                gridline-color: #e9ecef;
                background-color: white;
                alternate-background-color: #f8f9fa;
                selection-background-color: #e3f2fd;
                selection-color: #1976d2;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                font-size: 13px;
            }
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f1f3f4, stop:1 #e8eaf0);
                padding: 12px 8px;
                border: none;
                border-bottom: 2px solid #dee2e6;
                font-weight: 600;
                font-size: 12px;
                color: #2c3e50;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            QTableWidget::item {
                padding: 12px 8px;
                border-bottom: 1px solid #f1f3f4;
            }
            QTableWidget::item:selected {
                background-color: #e3f2fd;
                color: #1976d2;
            }
        """)
        
        # Set column widths
        header = self.books_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Title
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Author
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # ISBN
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # Category
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)  # Publisher
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)  # Year
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)  # Copies
        header.setSectionResizeMode(8, QHeaderView.ResizeMode.ResizeToContents)  # Available
        
        self.books_table.setAlternatingRowColors(True)
        self.books_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.books_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.books_table.setMinimumHeight(400)
        
        # Enable scrolling - Always show scrollbars when needed
        self.books_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.books_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.books_table.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        self.books_table.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        
        # Enable smooth scrolling
        self.books_table.setAutoScroll(True)
        self.books_table.setAutoScrollMargin(16)
        
        # Set row height for better readability
        self.books_table.verticalHeader().setDefaultSectionSize(50)
        self.books_table.verticalHeader().setMinimumSectionSize(50)
        
        layout.addWidget(self.books_table)
        
        return tab
    
    def open_record_borrowing_dialog(self):
        """Open the record borrowing dialog"""
        dialog = RecordBorrowingDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # Refresh the books table after recording
            self.load_books()
    
    def clear_filters(self):
        """Clear all search filters"""
        self.search_input.clear()
        self.category_filter.setCurrentIndex(0)
        self.purpose_filter.setCurrentIndex(0)
        self.load_books()
    
    def create_record_borrowing_tab(self):
        """Create the record new borrowing tab as a standalone tab with better space utilization"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)  # More generous margins
        
        # Borrowing form with scroll area and enhanced spacing
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 2px solid #e9ecef;
                border-radius: 15px;
                padding: 10px;
                margin: 10px;
            }
        """)
        form_frame_layout = QVBoxLayout(form_frame)
        form_frame_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create scroll area for the form
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                background-color: #f8f9fa;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #6c757d;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #495057;
            }
        """)
        
        # Create the scrollable content widget
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background-color: transparent;")
        form_layout = QVBoxLayout(scroll_content)
        form_layout.setContentsMargins(15, 15, 15, 15)
        form_layout.setSpacing(15)
        
        # Form title with better styling
        form_title = QLabel("Record New Borrowing")
        form_title.setStyleSheet("""
            font-size: 20px;
            font-weight: 700;
            color: #2c3e50;
            margin-bottom: 20px;
            padding: 15px;
            background-color: #f8f9fa;
            border-radius: 8px;
            border-left: 4px solid #3498db;
        """)
        form_layout.addWidget(form_title)
        
        # Book selection with improved styling
        book_section = QFrame()
        book_section.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 8px;
                padding: 15px;
                margin-bottom: 10px;
            }
        """)
        book_section_layout = QVBoxLayout(book_section)
        
        book_label = QLabel("Select Book:")
        book_label.setStyleSheet("""
            font-weight: 600; 
            margin-bottom: 8px;
            color: #2c3e50;
            font-size: 14px;
        """)
        book_section_layout.addWidget(book_label)
        
        self.book_combo = QComboBox()
        self.book_combo.setStyleSheet("""
            QComboBox {
                background-color: white;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 25px;
            }
            QComboBox:hover {
                border-color: #a0aec0;
                background-color: #f7fafc;
            }
            QComboBox:focus {
                border-color: #3498db;
                outline: none;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #666;
                margin-right: 10px;
            }
        """)
        self.book_combo.currentTextChanged.connect(self.on_book_selection_changed)
        book_section_layout.addWidget(self.book_combo)
        form_layout.addWidget(book_section)
        
        # Member information section
        member_section = QFrame()
        member_section.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 8px;
                padding: 15px;
                margin-bottom: 10px;
            }
        """)
        member_section_layout = QVBoxLayout(member_section)
        
        member_section_title = QLabel("👤 Member Information")
        member_section_title.setStyleSheet("""
            font-weight: 600; 
            margin-bottom: 15px;
            color: #2c3e50;
            font-size: 14px;
        """)
        member_section_layout.addWidget(member_section_title)
        
        # Member ID input with search functionality
        member_id_layout = QHBoxLayout()
        
        member_id_label = QLabel("Member ID:")
        member_id_label.setStyleSheet("font-weight: 500; margin-bottom: 5px;")
        
        self.member_id_input = QLineEdit()
        self.member_id_input.setPlaceholderText("Enter member ID (e.g., M001)")
        self.member_id_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 25px;
            }
            QLineEdit:focus {
                border-color: #3498db;
                outline: none;
            }
        """)
        self.member_id_input.textChanged.connect(self.on_member_id_changed)
        
        lookup_member_btn = QPushButton("Lookup")
        lookup_member_btn.setFixedSize(45, 45)
        lookup_member_btn.setStyleSheet("""
            QPushButton {
                background-color: #17a2b8;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #138496;
            }
        """)
        lookup_member_btn.setToolTip("Look up member information")
        lookup_member_btn.clicked.connect(self.lookup_member)
        
        member_section_layout.addWidget(member_id_label)
        member_id_layout.addWidget(self.member_id_input)
        member_id_layout.addWidget(lookup_member_btn)
        member_section_layout.addLayout(member_id_layout)
        
        # Member name input
        member_name_label = QLabel("Member Name:")
        member_name_label.setStyleSheet("font-weight: 500; margin-bottom: 5px; margin-top: 10px;")
        member_section_layout.addWidget(member_name_label)
        
        self.member_name_input = QLineEdit()
        self.member_name_input.setPlaceholderText("Enter member name")
        self.member_name_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 25px;
            }
            QLineEdit:focus {
                border-color: #3498db;
                outline: none;
            }
        """)
        member_section_layout.addWidget(self.member_name_input)
        
        form_layout.addWidget(member_section)
        
        # Date selection section
        date_section = QFrame()
        date_section.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 8px;
                padding: 15px;
                margin-bottom: 15px;
            }
        """)
        date_section_layout = QVBoxLayout(date_section)
        
        date_section_title = QLabel("📅 Borrowing Dates")
        date_section_title.setStyleSheet("""
            font-weight: 600; 
            margin-bottom: 15px;
            color: #2c3e50;
            font-size: 14px;
        """)
        date_section_layout.addWidget(date_section_title)
        
        # Date inputs in a grid
        date_grid = QGridLayout()
        
        # Borrow date
        borrow_date_label = QLabel("Borrow Date:")
        borrow_date_label.setStyleSheet("font-weight: 500; margin-bottom: 5px;")
        
        self.borrow_date = QDateEdit()
        self.borrow_date.setDate(QDate.currentDate())
        self.borrow_date.setMinimumDate(QDate.currentDate())  # Prevent past dates
        self.borrow_date.setCalendarPopup(True)
        self.borrow_date.setStyleSheet("""
            QDateEdit {
                background-color: white;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 25px;
            }
            QDateEdit:focus {
                border-color: #3498db;
                outline: none;
            }
        """)
        self.borrow_date.dateChanged.connect(self.on_borrow_date_changed)
        
        # Return date
        return_date_label = QLabel("Due Date:")
        return_date_label.setStyleSheet("font-weight: 500; margin-bottom: 5px;")
        
        self.return_date = QDateEdit()
        self.return_date.setDate(QDate.currentDate().addDays(14))  # Default 2 weeks
        self.return_date.setMinimumDate(QDate.currentDate())  # Prevent past dates
        self.return_date.setCalendarPopup(True)
        self.return_date.setStyleSheet("""
            QDateEdit {
                background-color: white;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 25px;
            }
            QDateEdit:focus {
                border-color: #3498db;
                outline: none;
            }
        """)
        
        # Quick date buttons
        quick_dates_layout = QHBoxLayout()
        
        week_btn = QPushButton("1 Week")
        week_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        week_btn.clicked.connect(lambda: self.set_due_date(7))
        
        two_week_btn = QPushButton("2 Weeks")
        two_week_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        two_week_btn.clicked.connect(lambda: self.set_due_date(14))
        
        month_btn = QPushButton("1 Month")
        month_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        month_btn.clicked.connect(lambda: self.set_due_date(30))
        
        quick_dates_layout.addWidget(week_btn)
        quick_dates_layout.addWidget(two_week_btn)
        quick_dates_layout.addWidget(month_btn)
        quick_dates_layout.addStretch()
        
        date_grid.addWidget(borrow_date_label, 0, 0)
        date_grid.addWidget(self.borrow_date, 1, 0)
        date_grid.addWidget(return_date_label, 0, 1)
        date_grid.addWidget(self.return_date, 1, 1)
        
        date_section_layout.addLayout(date_grid)
        date_section_layout.addWidget(QLabel("Quick due date options:"))
        date_section_layout.addLayout(quick_dates_layout)
        
        form_layout.addWidget(date_section)
        
        # Action buttons with improved styling
        button_section = QFrame()
        button_section.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                padding: 20px;
                border: 1px solid #e9ecef;
            }
        """)
        button_layout = QVBoxLayout(button_section)
        
        # Main action buttons
        main_buttons_layout = QHBoxLayout()
        
        record_borrow_btn = QPushButton("Record Borrowing")
        record_borrow_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 15px 25px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: 700;
                min-width: 180px;
                min-height: 50px;
            }
            QPushButton:hover {
                background-color: #218838;
                transform: translateY(-1px);
            }
            QPushButton:pressed {
                background-color: #1e7e34;
            }
            QPushButton:disabled {
                background-color: #6c757d;
                cursor: not-allowed;
            }
        """)
        record_borrow_btn.clicked.connect(self.record_borrowing)
        
        clear_form_btn = QPushButton("Clear Form")
        clear_form_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 15px 25px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: 600;
                min-width: 140px;
                min-height: 50px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        clear_form_btn.clicked.connect(self.clear_borrowing_form)
        
        main_buttons_layout.addWidget(record_borrow_btn)
        main_buttons_layout.addWidget(clear_form_btn)
        button_layout.addLayout(main_buttons_layout)
        
        # Secondary action buttons
        secondary_buttons_layout = QHBoxLayout()
        
        refresh_books_btn = QPushButton("Refresh Books")
        refresh_books_btn.setStyleSheet("""
            QPushButton {
                background-color: #17a2b8;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-size: 14px;
                font-weight: 500;
                min-width: 120px;
            }
            QPushButton:hover {
                background-color: #138496;
            }
        """)
        refresh_books_btn.clicked.connect(self.load_available_books)
        
        view_members_btn = QPushButton("View Members")
        view_members_btn.setStyleSheet("""
            QPushButton {
                background-color: #6f42c1;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-size: 14px;
                font-weight: 500;
                min-width: 120px;
            }
            QPushButton:hover {
                background-color: #5a2d91;
            }
        """)
        view_members_btn.clicked.connect(self.show_members_list)
        
        secondary_buttons_layout.addWidget(refresh_books_btn)
        secondary_buttons_layout.addWidget(view_members_btn)
        secondary_buttons_layout.addStretch()
        
        button_layout.addLayout(secondary_buttons_layout)
        form_layout.addWidget(button_section)
        
        # Add stretch to push form content to top
        form_layout.addStretch()
        
        # Set the scroll content and add scroll area to frame
        scroll_area.setWidget(scroll_content)
        form_frame_layout.addWidget(scroll_area)
        
        layout.addWidget(form_frame)
        
        # Load initial data for this tab
        self.load_available_books()
        
        return tab
    
    def create_current_borrowings_tab(self):
        """Create the current borrowings tab with improved visual separation"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header with title and count badge
        header_layout = QHBoxLayout()
        title_label = QLabel("CURRENT BORROWINGS")
        title_label.setStyleSheet("""
            font-weight: bold; 
            font-size: 20px; 
            color: #0f172a;
        """)
        
        self.active_count_badge = QLabel("0 ACTIVE")
        self.active_count_badge.setStyleSheet("""
            background-color: #e0e7ff; 
            color: #4338ca; 
            padding: 5px 12px; 
            border-radius: 15px; 
            font-weight: bold; 
            font-size: 11px;
        """)
        
        header_layout.addWidget(title_label)
        header_layout.addWidget(self.active_count_badge)
        header_layout.addStretch()
        
        # Statistics badges
        self.overdue_badge = QLabel("0 OVERDUE")
        self.overdue_badge.setStyleSheet("""
            background-color: #fee2e2; 
            color: #dc2626; 
            padding: 5px 12px; 
            border-radius: 15px; 
            font-weight: bold; 
            font-size: 11px;
        """)
        
        self.due_soon_badge = QLabel("0 DUE SOON")
        self.due_soon_badge.setStyleSheet("""
            background-color: #fef3c7; 
            color: #d97706; 
            padding: 5px 12px; 
            border-radius: 15px; 
            font-weight: bold; 
            font-size: 11px;
        """)
        
        header_layout.addWidget(self.overdue_badge)
        header_layout.addWidget(self.due_soon_badge)
        layout.addLayout(header_layout)
        
        # Current borrowings frame with shadow
        borrowings_frame = QFrame()
        borrowings_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                padding: 0px;
                margin: 0px;
            }
        """)
        
        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 4)
        borrowings_frame.setGraphicsEffect(shadow)
        
        borrowings_layout = QVBoxLayout(borrowings_frame)
        borrowings_layout.setSpacing(0)
        borrowings_layout.setContentsMargins(0, 0, 0, 0)
        
        # Search section (optional - can be removed if not needed)
        search_container = QWidget()
        search_container.setStyleSheet("background-color: white; padding: 15px;")
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(15, 10, 15, 10)
        
        self.borrowing_search = QLineEdit()
        self.borrowing_search.setPlaceholderText("Search by member ID, name, or book title...")
        self.borrowing_search.setStyleSheet("""
            QLineEdit {
                background-color: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                padding: 10px 15px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #3498db;
                background-color: white;
            }
        """)
        self.borrowing_search.textChanged.connect(self.filter_borrowings)
        
        self.status_filter = QComboBox()
        self.status_filter.addItems(["All Status", "Active", "Overdue"])
        self.status_filter.setStyleSheet("""
            QComboBox {
                background-color: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
                min-width: 120px;
            }
            QComboBox:hover {
                border-color: #cbd5e0;
            }
        """)
        self.status_filter.currentTextChanged.connect(self.filter_borrowings)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        refresh_btn.clicked.connect(self.load_current_borrowings)
        
        # Record Borrowing button
        record_borrowing_btn = QPushButton("Record Borrowing")
        record_borrowing_btn.setStyleSheet("""
            QPushButton {
                background-color: #f59e0b;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #d97706;
            }
        """)
        record_borrowing_btn.clicked.connect(self.open_record_borrowing_dialog)
        
        # History button
        history_btn = QPushButton("History")
        history_btn.setStyleSheet("""
            QPushButton {
                background-color: #6366f1;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #4f46e5;
            }
        """)
        history_btn.clicked.connect(self.show_borrowing_history)
        
        search_layout.addWidget(self.borrowing_search, 3)
        search_layout.addWidget(self.status_filter, 1)
        search_layout.addWidget(refresh_btn)
        search_layout.addWidget(record_borrowing_btn)
        search_layout.addWidget(history_btn)
        
        borrowings_layout.addWidget(search_container)
        
        # Borrowings table with visible row separators
        self.borrowings_table = QTableWidget()
        self.borrowings_table.setColumnCount(7)
        self.borrowings_table.setHorizontalHeaderLabels([
            'BOOK TITLE', 'BORROWER', 'DUE DATE', 'STATUS', 'TIME REMAINING', 'ACTIONS', 'RECEIPT'
        ])
        
        self.borrowings_table.setStyleSheet("""
            QTableWidget {
                background-color: transparent;
                alternate-background-color: #fafafa;
                border: none;
                outline: none;
            }
            QHeaderView::section {
                background-color: #ffffff;
                padding: 18px;
                padding-left: 20px;
                border: none;
                border-bottom: 2px solid #f1f5f9;
                color: #94a3b8;
                font-weight: bold;
                font-size: 11px;
                text-align: left;
            }
            QTableWidget::item {
                padding: 15px 12px;
                padding-left: 20px;
                border-bottom: 1px solid #f1f5f9;
                color: #1e293b;
                font-size: 13px;
            }
            QTableWidget::item:selected {
                background-color: #f8fafc;
                color: #1e293b;
            }
        """)
        
        # Configure header
        header = self.borrowings_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Book Title
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)     # Borrower
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)     # Due Date
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)     # Status
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)     # Time Remaining
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)     # Actions
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)     # Receipt
        
        self.borrowings_table.setColumnWidth(1, 180)  # Borrower
        self.borrowings_table.setColumnWidth(2, 120)  # Due Date
        self.borrowings_table.setColumnWidth(3, 100)  # Status
        self.borrowings_table.setColumnWidth(4, 150)  # Time Remaining
        self.borrowings_table.setColumnWidth(5, 120)  # Actions
        self.borrowings_table.setColumnWidth(6, 130)  # Receipt
        
        self.borrowings_table.verticalHeader().setVisible(False)
        self.borrowings_table.setShowGrid(False)
        self.borrowings_table.setAlternatingRowColors(True)
        self.borrowings_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.borrowings_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        borrowings_layout.addWidget(self.borrowings_table)
        
        layout.addWidget(borrowings_frame)
        
        # Load initial data for this tab
        self.load_current_borrowings()
        
        return tab
    
    def create_history_tab(self):
        """Create the history tab for returned borrowings with receipt access"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header with title
        header_layout = QHBoxLayout()
        title_label = QLabel("BORROWING HISTORY")
        title_label.setStyleSheet("""
            font-weight: bold; 
            font-size: 20px; 
            color: #0f172a;
        """)
        
        self.history_count_badge = QLabel("0 RECORDS")
        self.history_count_badge.setStyleSheet("""
            background-color: #dbeafe; 
            color: #1e40af; 
            padding: 5px 12px; 
            border-radius: 15px; 
            font-weight: bold; 
            font-size: 11px;
        """)
        
        header_layout.addWidget(title_label)
        header_layout.addWidget(self.history_count_badge)
        header_layout.addStretch()
        
        # Refresh button
        refresh_btn = QPushButton("⟳ Refresh")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        refresh_btn.clicked.connect(self.load_history)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # Search and filter section
        search_frame = QFrame()
        search_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        search_layout = QHBoxLayout(search_frame)
        
        # Search input
        self.history_search = QLineEdit()
        self.history_search.setPlaceholderText("Search by member name, book title, ID...")
        self.history_search.setStyleSheet("""
            QLineEdit {
                background-color: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                padding: 10px 15px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #3b82f6;
                background-color: white;
            }
        """)
        self.history_search.textChanged.connect(self.filter_history)
        search_layout.addWidget(self.history_search, 3)
        
        # Status filter
        status_label = QLabel("Status:")
        status_label.setStyleSheet("font-weight: 600; color: #475569; margin-left: 10px;")
        search_layout.addWidget(status_label)
        
        self.history_status_filter = QComboBox()
        self.history_status_filter.addItems(["All", "On Time", "Late"])
        self.history_status_filter.setStyleSheet("""
            QComboBox {
                background-color: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                padding: 8px 12px;
                min-width: 120px;
            }
        """)
        self.history_status_filter.currentTextChanged.connect(self.filter_history)
        search_layout.addWidget(self.history_status_filter, 1)
        
        layout.addWidget(search_frame)
        
        # History table
        table_frame = QFrame()
        table_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 0px;
            }
        """)
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(9)
        self.history_table.setHorizontalHeaderLabels([
            'BOOK TITLE', 'BORROWER', 'MEMBER ID', 'BORROWED', 'DUE DATE', 
            'RETURNED', 'DURATION', 'STATUS', 'ACTIONS'
        ])
        
        self.history_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                alternate-background-color: #f8fafc;
                border: none;
                outline: none;
            }
            QHeaderView::section {
                background-color: #f1f5f9;
                padding: 15px;
                border: none;
                border-bottom: 2px solid #cbd5e1;
                color: #475569;
                font-weight: bold;
                font-size: 11px;
                text-align: left;
            }
            QTableWidget::item {
                padding: 12px;
                border-bottom: 1px solid #f1f5f9;
                color: #1e293b;
                font-size: 13px;
            }
            QTableWidget::item:selected {
                background-color: #dbeafe;
                color: #1e293b;
            }
        """)
        
        # Configure header
        header = self.history_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Book Title
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)     # Borrower
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)     # Member ID
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)     # Borrowed
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)     # Due Date
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)     # Returned
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)     # Duration
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)     # Status
        header.setSectionResizeMode(8, QHeaderView.ResizeMode.Fixed)     # Actions
        
        self.history_table.setColumnWidth(1, 150)  # Borrower
        self.history_table.setColumnWidth(2, 90)   # Member ID
        self.history_table.setColumnWidth(3, 100)  # Borrowed
        self.history_table.setColumnWidth(4, 100)  # Due Date
        self.history_table.setColumnWidth(5, 100)  # Returned
        self.history_table.setColumnWidth(6, 90)   # Duration
        self.history_table.setColumnWidth(7, 130)  # Status
        self.history_table.setColumnWidth(8, 120)  # Actions
        
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.setShowGrid(False)
        self.history_table.setAlternatingRowColors(True)
        self.history_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.history_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        table_layout.addWidget(self.history_table)
        layout.addWidget(table_frame)
        
        # Load initial data
        self.load_history()
        
        return tab

    # Implementation methods from the original file
    # [CRUD:Books:Read] ── Search books by title/author/ISBN ──
    def search_books(self):
        """Enhanced search books based on multiple filters"""
        search_term = self.search_input.text().strip()
        category = self.category_filter.currentText()
        purpose = self.purpose_filter.currentText()
        
        if category == "All Categories":
            category = None
        if purpose == "All Purposes":
            purpose = None
        
        try:
            books = self.controller.search_books(search_term if search_term else None, category)
            
            # Additional filtering by purpose
            if purpose:
                books = [book for book in books if book.get('purpose') == purpose]
            
            self.populate_books_table(books)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Search failed: {str(e)}")
    
    # [CRUD:Books:Read] ── Load all books into table from database ──
    def load_books(self):
        """Load books from database and populate the table"""
        try:
            self.current_books = self.controller.search_books()
            self.populate_books_table(self.current_books)
            self.load_category_filter()
            self.update_book_count()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load books: {str(e)}")

    def update_book_count(self):
        """Update the book count in the header - removed since header was simplified"""
        pass
    
    def load_category_filter(self):
        """Load categories for the filter dropdown in Browse Books tab."""
        try:
            categories = self.controller.get_categories()
            self.category_filter.clear()
            self.category_filter.addItem("All Categories")
            self.category_filter.addItems(categories)
        except Exception as e:
            print(f"Error loading category filter: {e}")
    
    def populate_books_table(self, books):
        """Populate the books table with enhanced data"""
        self.books_table.setRowCount(len(books))
        
        for row, book in enumerate(books):
            # ID
            self.books_table.setItem(row, 0, QTableWidgetItem(str(book['id'])))
            
            # Title
            title_item = QTableWidgetItem(book['title'])
            title_item.setToolTip(book.get('description', 'No description available'))
            self.books_table.setItem(row, 1, title_item)
            
            # Author
            self.books_table.setItem(row, 2, QTableWidgetItem(book['author']))
            
            # ISBN
            self.books_table.setItem(row, 3, QTableWidgetItem(book['isbn']))
            
            # Category
            self.books_table.setItem(row, 4, QTableWidgetItem(book['category']))
            
            # Publisher
            publisher = book.get('publisher', 'N/A') or 'N/A'
            self.books_table.setItem(row, 5, QTableWidgetItem(publisher))
            
            # Year
            year = book.get('publication_year', 'N/A') or 'N/A'
            self.books_table.setItem(row, 6, QTableWidgetItem(str(year)))
            
            # Copies
            self.books_table.setItem(row, 7, QTableWidgetItem(str(book['copies'])))
            
            # Available
            available = book['available_copies']
            available_item = QTableWidgetItem(str(available))
            if available == 0:
                available_item.setForeground(QColor("#e74c3c"))
                available_item.setData(Qt.ItemDataRole.FontRole, QFont("", -1, QFont.Weight.Bold))
            elif available <= 2:
                available_item.setForeground(QColor("#f39c12"))
                available_item.setData(Qt.ItemDataRole.FontRole, QFont("", -1, QFont.Weight.Bold))
            else:
                available_item.setForeground(QColor("#27ae60"))
                available_item.setData(Qt.ItemDataRole.FontRole, QFont("", -1, QFont.Weight.Bold))
            self.books_table.setItem(row, 8, available_item)
            
            # Actions - Enhanced buttons with text
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(5, 5, 5, 5)
            actions_layout.setSpacing(5)
            
            # View button
            view_btn = QPushButton("View")
            view_btn.setToolTip("View full details")
            view_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    padding: 8px 12px;
                    border-radius: 5px;
                    font-size: 11px;
                    font-weight: 600;
                    min-width: 55px;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
            """)
            view_btn.clicked.connect(lambda checked, book_id=book['id']: self.view_book_details(book_id))
            
            # Edit button
            edit_btn = QPushButton("✏️ Edit")
            edit_btn.setToolTip("Edit book information")
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f39c12;
                    color: white;
                    border: none;
                    padding: 8px 12px;
                    border-radius: 5px;
                    font-size: 11px;
                    font-weight: 600;
                    min-width: 55px;
                }
                QPushButton:hover {
                    background-color: #e67e22;
                }
            """)
            edit_btn.clicked.connect(lambda checked, book_id=book['id']: self.edit_book(book_id))
            
            # Delete button
            delete_btn = QPushButton("�️")
            delete_btn.setToolTip("Delete book")
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    border: none;
                    padding: 8px 10px;
                    border-radius: 5px;
                    font-size: 11px;
                    font-weight: 600;
                    min-width: 35px;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
            """)
            delete_btn.clicked.connect(lambda checked, book_id=book['id']: self.delete_book(book_id))
            
            actions_layout.addWidget(view_btn)
            actions_layout.addWidget(edit_btn)
            actions_layout.addWidget(delete_btn)
    
    # [CRUD:Books:Update] ── Open edit dialog for selected book ──
    def edit_selected_book(self):
        """Edit the currently selected book"""
        selected_rows = self.books_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "No Selection", "Please select a book to edit.")
            return
        
        # Get the book ID from the first column of selected row
        row = selected_rows[0].row()
        book_id = int(self.books_table.item(row, 0).text())
        self.edit_book(book_id)
    
    # [CRUD:Books:Delete] ── Confirm and delete selected book ──
    def delete_selected_book(self):
        """Delete the currently selected book"""
        selected_rows = self.books_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "No Selection", "Please select a book to delete.")
            return
        
        # Get the book ID from the first column of selected row
        row = selected_rows[0].row()
        book_id = int(self.books_table.item(row, 0).text())
        self.delete_book(book_id)
    
    def view_book_details(self, book_id):
        """View detailed information about a book"""
        book_data = self.controller.get_book_by_id(book_id)
        if not book_data:
            QMessageBox.warning(self, "Error", "Book not found")
            return
        
        # Create a custom dialog for better presentation
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Book Details - {book_data['title']}")
        dialog.setMinimumWidth(500)
        dialog.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
            }
            QLabel {
                color: #2c3e50;
                font-size: 13px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # Title
        title_label = QLabel(f"<h2 style='color: #3498db;'>{book_data['title']}</h2>")
        layout.addWidget(title_label)
        
        # Details in a formatted way
        details_text = f"""
        <p><b>Author:</b> {book_data['author']}</p>
        <p><b>ISBN:</b> {book_data['isbn']}</p>
        <p><b>Category:</b> {book_data['category']}</p>
        <p><b>Publisher:</b> {book_data.get('publisher', 'N/A') or 'N/A'}</p>
        <p><b>Publication Year:</b> {book_data.get('publication_year', 'N/A') or 'N/A'}</p>
        <p><b>Total Copies:</b> {book_data['copies']}</p>
        <p><b>Available:</b> <span style='color: {"#27ae60" if book_data["available_copies"] > 0 else "#e74c3c"};'>{book_data['available_copies']}</span></p>
        <p><b>Purpose:</b> {book_data['purpose']}</p>
        """
        
        details_label = QLabel(details_text)
        details_label.setWordWrap(True)
        layout.addWidget(details_label)
        
        # Description
        if book_data.get('description'):
            desc_label = QLabel("<p><b>Description:</b></p>")
            layout.addWidget(desc_label)
            
            desc_text = QLabel(book_data.get('description', 'No description available'))
            desc_text.setWordWrap(True)
            desc_text.setStyleSheet("padding: 10px; background-color: white; border-radius: 5px;")
            layout.addWidget(desc_text)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.setLayout(layout)
        dialog.exec()

    # [CRUD:Books:Update] ── Submit edited book data to database ──
    def edit_book(self, book_id):
        """Edit an existing book"""
        book_data = self.controller.get_book_by_id(book_id)
        if not book_data:
            QMessageBox.warning(self, "Error", "Book not found")
            return
        
        # Create edit dialog
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Edit Book - {book_data['title']}")
        dialog.setMinimumWidth(600)
        dialog.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
            }
            QLabel {
                color: #2c3e50;
                font-weight: 600;
            }
            QLineEdit, QTextEdit, QSpinBox, QComboBox {
                background-color: white;
                border: 2px solid #e9ecef;
                border-radius: 5px;
                padding: 8px;
                font-size: 13px;
            }
            QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus {
                border-color: #3498db;
            }
        """)
        
        layout = QFormLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # Title
        title_input = QLineEdit(book_data['title'])
        layout.addRow("Title:", title_input)
        
        # Author
        author_input = QLineEdit(book_data['author'])
        layout.addRow("Author:", author_input)
        
        # ISBN
        isbn_input = QLineEdit(book_data['isbn'])
        layout.addRow("ISBN:", isbn_input)
        
        # Category
        category_input = QLineEdit(book_data['category'])
        layout.addRow("Category:", category_input)
        
        # Publisher
        publisher_input = QLineEdit(book_data.get('publisher', '') or '')
        layout.addRow("Publisher:", publisher_input)
        
        # Year
        year_input = QSpinBox()
        current_year = datetime.now().year
        year_input.setRange(1000, current_year)
        year_input.setValue(int(book_data.get('publication_year', current_year) or current_year))
        layout.addRow("Publication Year:", year_input)
        
        # Copies
        copies_input = QSpinBox()
        copies_input.setRange(1, 1000)
        copies_input.setValue(int(book_data['copies']))
        layout.addRow("Total Copies:", copies_input)
        
        # Purpose
        purpose_input = QComboBox()
        purpose_input.addItems(["Borrow", "Reference"])
        purpose_input.setCurrentText(book_data['purpose'])
        layout.addRow("Purpose:", purpose_input)
        
        # Description
        desc_input = QTextEdit(book_data.get('description', '') or '')
        desc_input.setMaximumHeight(100)
        layout.addRow("Description:", desc_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("💾 Save Changes")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow("", button_layout)
        
        dialog.setLayout(layout)
        
        # Connect buttons
        def save_changes():
            try:
                updated_data = {
                    'title': title_input.text().strip(),
                    'author': author_input.text().strip(),
                    'isbn': isbn_input.text().strip(),
                    'category': category_input.text().strip(),
                    'publisher': publisher_input.text().strip(),
                    'publication_year': year_input.value(),
                    'copies': copies_input.value(),
                    'purpose': purpose_input.currentText(),
                    'description': desc_input.toPlainText().strip()
                }
                
                # Validate
                if not updated_data['title'] or not updated_data['author'] or not updated_data['isbn']:
                    QMessageBox.warning(dialog, "Validation Error", "Title, Author, and ISBN are required!")
                    return
                
                # Update in database
                self.controller.update_book(book_id, updated_data)
                QMessageBox.information(dialog, "Success", "Book updated successfully!")
                dialog.accept()
                self.load_books()  # Refresh the table
                
            except Exception as e:
                QMessageBox.critical(dialog, "Error", f"Failed to update book: {str(e)}")
        
        save_btn.clicked.connect(save_changes)
        cancel_btn.clicked.connect(dialog.reject)
        
        dialog.exec()

    # [CRUD:Books:Delete] ── Remove book from database ──
    def delete_book(self, book_id):
        """Delete a book from the database"""
        book_data = self.controller.get_book_by_id(book_id)
        if not book_data:
            QMessageBox.warning(self, "Error", "Book not found")
            return
        
        # Confirm deletion
        reply = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete '{book_data['title']}'?\n\n"
            f"This action cannot be undone!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.controller.delete_book(book_id)
                QMessageBox.information(self, "Success", "Book deleted successfully!")
                self.load_books()  # Refresh the table
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete book: {str(e)}")
    
    def on_book_selection_changed(self):
        """Handle book selection change"""
        current_data = self.book_combo.currentData()
        if current_data:
            # Could add logic here to show book details or availability
            pass
    
    def on_member_id_changed(self):
        """Handle member ID input change"""
        member_id = self.member_id_input.text().strip()
        if len(member_id) >= 3:  # Start lookup after 3 characters
            self.auto_lookup_member(member_id)
    
    def auto_lookup_member(self, member_id):
        """Automatically lookup member information"""
        try:
            connection = self.controller.get_connection()
            cursor = connection.cursor()
            
            cursor.execute("SELECT name FROM members WHERE id = %s", (member_id,))
            result = cursor.fetchone()
            
            if result:
                self.member_name_input.setText(result['name'])
                self.member_name_input.setStyleSheet("""
                    QLineEdit {
                        background-color: #e8f5e8;
                        border: 2px solid #28a745;
                        border-radius: 8px;
                        padding: 12px 16px;
                        font-size: 14px;
                        min-height: 25px;
                    }
                """)
            else:
                self.member_name_input.clear()
                self.member_name_input.setStyleSheet("""
                    QLineEdit {
                        background-color: white;
                        border: 2px solid #e9ecef;
                        border-radius: 8px;
                        padding: 12px 16px;
                        font-size: 14px;
                        min-height: 25px;
                    }
                """)
            
            cursor.close()
            connection.close()
            
        except Exception as e:
            print(f"Error looking up member: {e}")
    
    def lookup_member(self):
        """Manual member lookup"""
        member_id = self.member_id_input.text().strip()
        if not member_id:
            QMessageBox.information(self, "Information", "Please enter a member ID first.")
            return
        
        try:
            connection = self.controller.get_connection()
            cursor = connection.cursor()
            
            cursor.execute("SELECT * FROM members WHERE id = %s", (member_id,))
            result = cursor.fetchone()
            
            if result:
                self.member_name_input.setText(result['name'])
                QMessageBox.information(self, "Member Found", 
                                       f"Member Details:\n"
                                       f"ID: {result['id']}\n"
                                       f"Name: {result['name']}\n"
                                       f"Email: {result.get('email', 'N/A')}\n"
                                       f"Phone: {result.get('phone', 'N/A')}")
            else:
                QMessageBox.warning(self, "Member Not Found", 
                                   f"No member found with ID: {member_id}\n\n"
                                   f"You can still proceed to create a new member record.")
            
            cursor.close()
            connection.close()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to lookup member: {str(e)}")
    
    def on_borrow_date_changed(self):
        """Handle borrow date change"""
        # Ensure due date is after borrow date
        borrow_date = self.borrow_date.date()
        due_date = self.return_date.date()
        
        if due_date <= borrow_date:
            self.return_date.setDate(borrow_date.addDays(14))
    
    def set_due_date(self, days):
        """Set due date relative to borrow date"""
        borrow_date = self.borrow_date.date()
        self.return_date.setDate(borrow_date.addDays(days))
    
    # [CRUD:Borrowings:Create] ── Record Borrowing tab: validate and submit ──
    def record_borrowing(self):
        """Record a new book borrowing with enhanced validation"""
        # Validate inputs
        book_id = self.book_combo.currentData()
        member_id = self.member_id_input.text().strip()
        member_name = self.member_name_input.text().strip()
        borrow_date = self.borrow_date.date().toPython()
        due_date = self.return_date.date().toPython()
        
        # Enhanced validation
        validation_errors = []
        
        if not book_id:
            validation_errors.append("Please select a book.")
        
        if not member_id:
            validation_errors.append("Please enter member ID.")
        elif len(member_id) < 3:
            validation_errors.append("Member ID must be at least 3 characters long.")
        
        if not member_name:
            validation_errors.append("Please enter member name.")
        elif len(member_name.strip()) < 2:
            validation_errors.append("Member name must be at least 2 characters long.")
        
        if borrow_date > due_date:
            validation_errors.append("Due date must be after borrow date.")
        
        if due_date < date.today():
            validation_errors.append("Due date cannot be in the past.")
        
        # Check if member already has this book
        try:
            connection = self.controller.get_connection()
            cursor = connection.cursor()
            
            cursor.execute("""
                SELECT COUNT(*) as count FROM borrowings 
                WHERE member_id = %s AND book_id = %s AND status IN ('Borrowed', 'Overdue')
            """, (member_id, book_id))
            
            existing_borrow = cursor.fetchone()['count']
            if existing_borrow > 0:
                validation_errors.append("This member already has this book borrowed.")
            
            cursor.close()
            connection.close()
            
        except Exception as e:
            validation_errors.append(f"Database error during validation: {str(e)}")
        
        if validation_errors:
            error_message = "Please fix the following issues:\n\n" + "\n".join(f"• {error}" for error in validation_errors)
            QMessageBox.warning(self, "Validation Error", error_message)
            return
        
        # Confirmation dialog with details
        days_duration = (due_date - borrow_date).days
        book_title = self.book_combo.currentText()
        
        confirm_message = f"""Confirm Book Borrowing:

Book: {book_title}
Member: {member_name} ({member_id})
Borrow Date: {borrow_date.strftime('%Y-%m-%d')}
Due Date: {due_date.strftime('%Y-%m-%d')}
Duration: {days_duration} days

Are you sure you want to record this borrowing?"""
        
        reply = QMessageBox.question(self, "Confirm Borrowing", confirm_message,
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        try:
            # Create the borrowing record
            if self.create_borrowing_record(book_id, member_id, member_name, borrow_date, due_date):
                success_message = f"""✅ Borrowing Recorded Successfully!

Book: {book_title}
Member: {member_name} ({member_id})
Due Date: {due_date.strftime('%A, %B %d, %Y')}

The book inventory has been updated automatically."""
                
                QMessageBox.information(self, "Success", success_message)
                
                # Clear form and refresh data
                self.clear_borrowing_form()
                self.load_available_books()
                self.load_current_borrowings()
                self.load_books()  # Refresh main books list
            else:
                QMessageBox.warning(self, "Error", "Failed to record borrowing. Please try again.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to record borrowing: {str(e)}")
    
    # [CRUD:Borrowings:Create] ── Insert borrowing record with receipt ──
    def create_borrowing_record(self, book_id, member_id, member_name, borrow_date, due_date):
        """Create a borrowing record in the database"""
        try:
            connection = self.controller.get_connection()
            cursor = connection.cursor()
            
            # First, check if the book is still available
            cursor.execute("SELECT available_copies FROM books WHERE id = %s", (book_id,))
            result = cursor.fetchone()
            
            if not result or result['available_copies'] <= 0:
                cursor.close()
                connection.close()
                QMessageBox.warning(self, "Error", "This book is no longer available for borrowing.")
                return False
            
            # Check if member exists, if not create them
            cursor.execute("SELECT id FROM members WHERE id = %s", (member_id,))
            if not cursor.fetchone():
                # Create new member record
                cursor.execute("""
                    INSERT INTO members (id, name, email, phone, address)
                    VALUES (%s, %s, '', '', '')
                """, (member_id, member_name))
            
            # Insert borrowing record
            cursor.execute("""
                INSERT INTO borrowings (book_id, member_id, borrow_date, due_date, status)
                VALUES (%s, %s, %s, %s, 'Borrowed')
            """, (book_id, member_id, borrow_date, due_date))
            
            # Update available copies
            cursor.execute("""
                UPDATE books SET available_copies = available_copies - 1 
                WHERE id = %s AND available_copies > 0
            """, (book_id,))
            
            # Log the activity
            cursor.execute("""
                INSERT INTO activity_log (member_id, action_type, details)
                VALUES (%s, 'BorrowBook', %s)
            """, (member_id, f"Borrowed book ID {book_id} - Due: {due_date}"))
            
            connection.commit()
            cursor.close()
            connection.close()
            return True
            
        except Exception as e:
            print(f"Error creating borrowing record: {e}")
            if 'connection' in locals():
                connection.rollback()
                cursor.close()
                connection.close()
            return False
    
    def clear_borrowing_form(self):
        """Clear the borrowing form"""
        self.book_combo.setCurrentIndex(0)
        self.member_id_input.clear()
        self.member_name_input.clear()
        self.borrow_date.setDate(QDate.currentDate())
        self.return_date.setDate(QDate.currentDate().addDays(14))
    
    def load_available_books(self):
        """Load available books for borrowing"""
        # Check if book_combo exists (only exists in the borrowing tab)
        if not hasattr(self, 'book_combo'):
            return
            
        self.book_combo.clear()
        self.book_combo.addItem("Select a book...", None)
        
        try:
            books = self.controller.get_all_books()
            for book in books:
                # Only show books that are available for borrowing and have available copies
                if book.get('purpose', 'Borrow') == 'Borrow' and book.get('available_copies', 0) > 0:
                    book_text = f"{book['title']} by {book['author']} (Available: {book['available_copies']})"
                    self.book_combo.addItem(book_text, book['id'])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to load books: {str(e)}")
    
    def show_members_list(self):
        """Show a dialog with list of members"""
        try:
            connection = self.controller.get_connection()
            cursor = connection.cursor()
            
            cursor.execute("SELECT id, name, email FROM members ORDER BY id")
            members = cursor.fetchall()
            
            cursor.close()
            connection.close()
            
            if not members:
                QMessageBox.information(self, "No Members", "No members found in the database.")
                return
            
            # Create dialog to show members
            dialog = QDialog(self)
            dialog.setWindowTitle("Library Members")
            dialog.setMinimumSize(600, 400)
            
            layout = QVBoxLayout(dialog)
            
            # Members table
            table = QTableWidget()
            table.setColumnCount(3)
            table.setHorizontalHeaderLabels(['Member ID', 'Name', 'Email'])
            table.setRowCount(len(members))
            
            for row, member in enumerate(members):
                table.setItem(row, 0, QTableWidgetItem(member['id']))
                table.setItem(row, 1, QTableWidgetItem(member['name']))
                table.setItem(row, 2, QTableWidgetItem(member.get('email', '')))
            
            table.horizontalHeader().setStretchLastSection(True)
            table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            
            # Connect double-click to select member
            def on_member_selected():
                current_row = table.currentRow()
                if current_row >= 0:
                    member_id = table.item(current_row, 0).text()
                    member_name = table.item(current_row, 1).text()
                    self.member_id_input.setText(member_id)
                    self.member_name_input.setText(member_name)
                    dialog.close()
            
            table.doubleClicked.connect(on_member_selected)
            
            layout.addWidget(QLabel("Double-click a member to select:"))
            layout.addWidget(table)
            
            # Close button
            close_btn = QPushButton("Close")
            close_btn.clicked.connect(dialog.close)
            layout.addWidget(close_btn)
            
            dialog.exec()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load members: {str(e)}")
    
    # [CRUD:Borrowings:Read] ── Display active borrowings in table ──
    def load_current_borrowings(self):
        """Load current borrowings into the table with improved visual separation"""
        try:
            self.borrowings_table.setRowCount(0)
            
            connection = self.controller.get_connection()
            cursor = connection.cursor()
            
            # Get current borrowings with book and member info
            cursor.execute("""
                SELECT b.id, b.member_id, b.book_id, bk.title, bk.author, 
                       b.borrow_date, b.due_date, b.status, m.name
                FROM borrowings b
                JOIN books bk ON b.book_id = bk.id
                LEFT JOIN members m ON b.member_id = m.id
                WHERE b.status IN ('Borrowed', 'Overdue')
                ORDER BY b.due_date ASC, b.borrow_date DESC
            """)
            
            borrowings = cursor.fetchall()
            
            self.borrowings_table.setRowCount(len(borrowings))
            
            # Initialize counters
            today = date.today()
            overdue_count = 0
            due_soon_count = 0  # Due within 3 days
            
            for row, borrowing in enumerate(borrowings):
                borrow_id = borrowing['id']
                member_id = borrowing['member_id']
                book_id = borrowing['book_id']
                title = borrowing['title']
                author = borrowing['author']
                borrow_date = borrowing['borrow_date']
                due_date = borrowing['due_date']
                status = borrowing['status']
                member_name = borrowing['name'] or 'Unknown Member'
                
                # Ensure dates are date objects (not datetime)
                if isinstance(borrow_date, datetime):
                    borrow_date = borrow_date.date()
                if isinstance(due_date, datetime):
                    due_date = due_date.date()
                
                # Calculate days left
                days_left = (due_date - today).days
                
                # Check if overdue and update status
                if due_date < today and status == 'Borrowed':
                    cursor.execute("UPDATE borrowings SET status = 'Overdue' WHERE id = %s", (borrow_id,))
                    status = 'Overdue'
                
                # Update counters
                if status == 'Overdue':
                    overdue_count += 1
                elif 0 <= days_left <= 3:
                    due_soon_count += 1
                
                # Book Title (Column 0)
                book_text = f"{title}\n{author}"
                book_item = QTableWidgetItem(book_text)
                book_item.setToolTip(f"Title: {title}\nAuthor: {author}")
                self.borrowings_table.setItem(row, 0, book_item)
                
                # Borrower (Column 1)
                borrower_item = QTableWidgetItem(member_name)
                borrower_item.setToolTip(f"Member ID: {member_id}")
                self.borrowings_table.setItem(row, 1, borrower_item)
                
                # Due Date (Column 2)
                due_date_item = QTableWidgetItem(due_date.strftime('%m/%d/%Y'))
                self.borrowings_table.setItem(row, 2, due_date_item)
                
                # Status Badge (Column 3) - Color segregation logic
                is_overdue = (status == 'Overdue')
                bg_color = "#fef2f2" if is_overdue else "#f0fdf4"  # Red vs Green background
                txt_color = "#dc2626" if is_overdue else "#16a34a"  # Red vs Green text
                
                status_container = QWidget()
                status_layout = QHBoxLayout(status_container)
                status_layout.setContentsMargins(15, 0, 0, 0)
                
                status_lbl = QLabel("Overdue" if is_overdue else "Active")
                status_lbl.setFixedSize(70, 24)
                status_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                status_lbl.setStyleSheet(f"""
                    background-color: {bg_color}; 
                    color: {txt_color}; 
                    border-radius: 12px; 
                    font-weight: bold;
                    font-size: 11px;
                """)
                
                status_layout.addWidget(status_lbl)
                status_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
                self.borrowings_table.setCellWidget(row, 3, status_container)
                
                # Time Remaining (Column 4) - Using same color logic
                if days_left < 0:
                    time_text = f"{abs(days_left)} days overdue"
                    time_item = QTableWidgetItem(time_text)
                    time_item.setForeground(QColor(txt_color))
                elif days_left == 0:
                    time_text = "Due today"
                    time_item = QTableWidgetItem(time_text)
                    time_item.setForeground(QColor("#ea580c"))
                else:
                    time_text = f"{days_left} days remaining"
                    time_item = QTableWidgetItem(time_text)
                    time_item.setForeground(QColor(txt_color))
                
                font = QFont()
                font.setBold(True)
                time_item.setFont(font)
                self.borrowings_table.setItem(row, 4, time_item)
                
                # Return Button (Column 5)
                return_btn = QPushButton("Return")
                return_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #3b82f6;
                        color: white;
                        border: none;
                        padding: 8px 16px;
                        border-radius: 6px;
                        font-size: 12px;
                        font-weight: 600;
                    }
                    QPushButton:hover {
                        background-color: #2563eb;
                    }
                """)
                return_btn.clicked.connect(lambda checked, bid=borrow_id: self.return_book(bid))
                self.borrowings_table.setCellWidget(row, 5, return_btn)
                
                # View Receipt Button (Column 6)
                receipt_btn = QPushButton("View Receipt")
                receipt_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #10b981;
                        color: white;
                        border: none;
                        padding: 8px 12px;
                        border-radius: 6px;
                        font-size: 12px;
                        font-weight: 600;
                    }
                    QPushButton:hover {
                        background-color: #059669;
                    }
                """)
                receipt_btn.clicked.connect(lambda checked, b_data={
                    'title': title,
                    'author': author,
                    'isbn': 'N/A',
                    'id': book_id
                }, m_name=member_name, m_id=member_id, d_date=due_date.strftime('%Y-%m-%d'), b_date=borrow_date.strftime('%Y-%m-%d'): 
                    self.view_borrowing_receipt(b_data, m_name, m_id, d_date, b_date))
                self.borrowings_table.setCellWidget(row, 6, receipt_btn)
                
                # Set row height for better readability (increased from 70 to 80)
                self.borrowings_table.setRowHeight(row, 80)
            
            connection.commit()
            cursor.close()
            connection.close()
            
            # Update statistics badges
            self.active_count_badge.setText(f"{len(borrowings)} ACTIVE")
            self.overdue_badge.setText(f"{len(borrowings)} OVERDUE")
            self.due_soon_badge.setText(f"{due_soon_count} DUE SOON")
            
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to load borrowings: {str(e)}")
    
    # [CRUD:Borrowings:Read] ── Show borrowing/return history ──
    def load_history(self):
        """Load borrowing history (returned books) into the history table"""
        try:
            self.history_table.setRowCount(0)
            
            history_records = self.controller.get_borrowing_history()
            self.history_records = history_records  # Store for filtering
            
            self.history_table.setRowCount(len(history_records))
            
            for row, record in enumerate(history_records):
                borrow_id = record['id']
                title = record['title']
                author = record['author']
                member_name = record['member_name'] or 'Unknown Member'
                member_id = record['member_id']
                borrow_date = record['borrow_date']
                due_date = record['due_date']
                return_date = record['return_date']
                
                # Ensure dates are date objects
                if isinstance(borrow_date, datetime):
                    borrow_date = borrow_date.date()
                if isinstance(due_date, datetime):
                    due_date = due_date.date()
                if isinstance(return_date, datetime):
                    return_date = return_date.date()
                
                # Calculate duration
                if return_date and borrow_date:
                    duration_days = (return_date - borrow_date).days
                    duration_text = f"{duration_days} days"
                else:
                    duration_text = "N/A"
                
                # Determine if returned on time or late
                if return_date and due_date:
                    was_late = return_date > due_date
                    days_diff = (return_date - due_date).days
                    if was_late:
                        status_text = f"Late ({days_diff} days)"
                        status_color = "#dc2626"
                    else:
                        status_text = "On Time"
                        status_color = "#16a34a"
                else:
                    status_text = "Returned"
                    status_color = "#64748b"
                
                # Book Title with Author
                book_text = f"{title}\n{author}"
                book_item = QTableWidgetItem(book_text)
                book_item.setFont(QFont("Segoe UI", 10))
                self.history_table.setItem(row, 0, book_item)
                
                # Borrower
                borrower_item = QTableWidgetItem(member_name)
                self.history_table.setItem(row, 1, borrower_item)
                
                # Member ID
                member_id_item = QTableWidgetItem(member_id)
                member_id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.history_table.setItem(row, 2, member_id_item)
                
                # Borrowed Date
                borrowed_item = QTableWidgetItem(borrow_date.strftime('%m/%d/%Y'))
                borrowed_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.history_table.setItem(row, 3, borrowed_item)
                
                # Due Date
                due_item = QTableWidgetItem(due_date.strftime('%m/%d/%Y'))
                due_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.history_table.setItem(row, 4, due_item)
                
                # Returned Date
                returned_item = QTableWidgetItem(return_date.strftime('%m/%d/%Y') if return_date else 'N/A')
                returned_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.history_table.setItem(row, 5, returned_item)
                
                # Duration
                duration_item = QTableWidgetItem(duration_text)
                duration_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.history_table.setItem(row, 6, duration_item)
                
                # Status
                status_item = QTableWidgetItem(status_text)
                status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                status_item.setForeground(QColor(status_color))
                font = QFont()
                font.setBold(True)
                status_item.setFont(font)
                self.history_table.setItem(row, 7, status_item)
                
                # Actions - View Receipt button
                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(5, 0, 5, 0)
                actions_layout.setSpacing(5)
                
                receipt_btn = QPushButton("📄 Receipt")
                receipt_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #3b82f6;
                        color: white;
                        border: none;
                        padding: 6px 12px;
                        border-radius: 5px;
                        font-size: 12px;
                        font-weight: 600;
                    }
                    QPushButton:hover {
                        background-color: #2563eb;
                    }
                """)
                receipt_btn.clicked.connect(lambda checked, rec=record: self.view_history_receipt(rec))
                actions_layout.addWidget(receipt_btn)
                
                self.history_table.setCellWidget(row, 8, actions_widget)
                
                # Set row height
                self.history_table.setRowHeight(row, 65)
            
            # Update count badge
            self.history_count_badge.setText(f"{len(history_records)} RECORDS")
            
        except Exception as e:
            print(f"Error loading history: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.warning(self, "Error", f"Failed to load history: {str(e)}")
    
    def filter_history(self):
        """Filter history table based on search and status"""
        search_text = self.history_search.text().lower()
        status_filter = self.history_status_filter.currentText()
        
        visible_count = 0
        for row in range(self.history_table.rowCount()):
            show_row = True
            
            # Check search filter
            if search_text:
                book_title = self.history_table.item(row, 0)
                borrower = self.history_table.item(row, 1)
                member_id = self.history_table.item(row, 2)
                
                match = False
                if book_title and search_text in book_title.text().lower():
                    match = True
                if borrower and search_text in borrower.text().lower():
                    match = True
                if member_id and search_text in member_id.text().lower():
                    match = True
                
                if not match:
                    show_row = False
            
            # Check status filter
            if show_row and status_filter != "All":
                status_item = self.history_table.item(row, 7)
                if status_item:
                    status_text = status_item.text()
                    if status_filter == "On Time" and status_text != "On Time":
                        show_row = False
                    elif status_filter == "Late" and "Late" not in status_text:
                        show_row = False
            
            self.history_table.setRowHidden(row, not show_row)
            if show_row:
                visible_count += 1
        
        # Update badge with filtered count
        if search_text or status_filter != "All":
            self.history_count_badge.setText(f"{visible_count} SHOWING")
        else:
            self.history_count_badge.setText(f"{self.history_table.rowCount()} RECORDS")
    
    def view_history_receipt(self, record):
        """View receipt for a returned borrowing"""
        try:
            # Prepare receipt data
            borrow_date = record['borrow_date']
            due_date = record['due_date']
            return_date = record['return_date']
            
            if isinstance(borrow_date, datetime):
                borrow_date = borrow_date.date()
            if isinstance(due_date, datetime):
                due_date = due_date.date()
            if isinstance(return_date, datetime):
                return_date = return_date.date()
            
            book_data = {
                'title': record['title'],
                'author': record['author'],
                'id': record['book_id']
            }
            
            member_name = record['member_name'] or 'Unknown Member'
            member_id = record['member_id']
            
            # Show receipt dialog
            self.show_history_receipt_dialog(
                book_data, member_name, member_id, 
                borrow_date, due_date, return_date
            )
            
        except Exception as e:
            print(f"Error viewing receipt: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.warning(self, "Error", f"Failed to load receipt: {str(e)}")
    
    def show_history_receipt_dialog(self, book_data, member_name, member_id, 
                                    borrow_date, due_date, return_date):
        """Show a receipt dialog for returned book"""
        receipt_dialog = QDialog(self)
        receipt_dialog.setWindowTitle("Borrowing Receipt - Returned")
        receipt_dialog.setMinimumSize(600, 600)
        
        layout = QVBoxLayout(receipt_dialog)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Create receipt content
        receipt_text = self.generate_history_receipt_html(
            book_data, member_name, member_id, 
            borrow_date, due_date, return_date
        )
        
        # Text browser to display receipt
        receipt_display = QTextBrowser()
        receipt_display.setHtml(receipt_text)
        receipt_display.setStyleSheet("""
            QTextBrowser {
                border: none;
                background-color: white;
                padding: 20px;
            }
        """)
        layout.addWidget(receipt_display)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        print_btn = QPushButton("🖨 Print Receipt")
        print_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #2563eb; }
        """)
        print_btn.clicked.connect(lambda: self.print_receipt(receipt_text))
        button_layout.addWidget(print_btn)
        
        save_pdf_btn = QPushButton("Save as PDF")
        save_pdf_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #059669; }
        """)
        save_pdf_btn.clicked.connect(lambda: self.save_receipt_as_pdf(
            receipt_text, member_name, book_data.get('title', 'book')
        ))
        button_layout.addWidget(save_pdf_btn)
        
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #5a6268; }
        """)
        close_btn.clicked.connect(receipt_dialog.close)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        receipt_dialog.exec()
    
    def generate_history_receipt_html(self, book_data, member_name, member_id, 
                                      borrow_date, due_date, return_date):
        """Generate HTML receipt for returned book"""
        # Calculate if it was late
        was_late = return_date > due_date if (return_date and due_date) else False
        days_diff = (return_date - due_date).days if (return_date and due_date) else 0
        
        status_color = "#dc2626" if was_late else "#16a34a"
        status_text = f"Returned Late ({days_diff} days overdue)" if was_late else "Returned On Time"
        
        duration = (return_date - borrow_date).days if (return_date and borrow_date) else 0
        
        html = f"""
        <html>
        <head>
            <style>
                body {{
                    font-family: 'Segoe UI', Arial, sans-serif;
                    margin: 20px;
                    color: #1e293b;
                }}
                .header {{
                    text-align: center;
                    border-bottom: 3px solid #3b82f6;
                    padding-bottom: 15px;
                    margin-bottom: 25px;
                }}
                .header h1 {{
                    color: #1e40af;
                    margin: 5px 0;
                    font-size: 28px;
                }}
                .header p {{
                    color: #64748b;
                    margin: 3px 0;
                    font-size: 13px;
                }}
                .status-badge {{
                    background-color: {status_color};
                    color: white;
                    padding: 8px 16px;
                    border-radius: 20px;
                    display: inline-block;
                    margin: 10px 0;
                    font-weight: bold;
                    font-size: 14px;
                }}
                .section {{
                    margin: 20px 0;
                    padding: 15px;
                    background-color: #f8fafc;
                    border-radius: 8px;
                    border-left: 4px solid #3b82f6;
                }}
                .section-title {{
                    color: #1e40af;
                    font-weight: bold;
                    font-size: 14px;
                    margin-bottom: 10px;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                }}
                .info-row {{
                    display: flex;
                    justify-content: space-between;
                    margin: 8px 0;
                    padding: 5px 0;
                }}
                .info-label {{
                    font-weight: 600;
                    color: #475569;
                    font-size: 13px;
                }}
                .info-value {{
                    color: #1e293b;
                    font-size: 13px;
                }}
                .book-title {{
                    font-size: 18px;
                    font-weight: bold;
                    color: #1e40af;
                    margin-bottom: 5px;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 15px;
                    border-top: 2px solid #e2e8f0;
                    text-align: center;
                    font-size: 11px;
                    color: #94a3b8;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>LIBRARY BORROWING RECEIPT</h1>
                <p>LibTracker System</p>
                <p>Receipt Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                <div class="status-badge">{status_text}</div>
            </div>
            
            <div class="section">
                <div class="section-title">📖 Book Information</div>
                <div class="book-title">{book_data['title']}</div>
                <div class="info-row">
                    <span class="info-label">Author:</span>
                    <span class="info-value">{book_data['author']}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Book ID:</span>
                    <span class="info-value">{book_data['id']}</span>
                </div>
            </div>
            
            <div class="section">
                <div class="section-title">Borrower Information</div>
                <div class="info-row">
                    <span class="info-label">Name:</span>
                    <span class="info-value">{member_name}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Member ID:</span>
                    <span class="info-value">{member_id}</span>
                </div>
            </div>
            
            <div class="section">
                <div class="section-title">Borrowing Details</div>
                <div class="info-row">
                    <span class="info-label">Borrowed Date:</span>
                    <span class="info-value">{borrow_date.strftime('%B %d, %Y')}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Due Date:</span>
                    <span class="info-value">{due_date.strftime('%B %d, %Y')}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Returned Date:</span>
                    <span class="info-value">{return_date.strftime('%B %d, %Y')}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Total Duration:</span>
                    <span class="info-value">{duration} days</span>
                </div>
            </div>
            
            <div class="footer">
                <p>Thank you for using our library services!</p>
                <p>This is an automated receipt. No signature required.</p>
            </div>
        </body>
        </html>
        """
        return html
    
    def show_borrowing_history(self):
        """Show dialog with borrowing history (returned books)"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Borrowing History")
        dialog.setModal(True)
        dialog.setMinimumSize(1000, 600)
        dialog.setStyleSheet("background-color: #f8f9fa;")
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_layout = QHBoxLayout()
        title_label = QLabel("Borrowing History")
        title_label.setStyleSheet("""
            font-weight: bold; 
            font-size: 20px; 
            color: #0f172a;
        """)
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        close_btn.clicked.connect(dialog.close)
        header_layout.addWidget(close_btn)
        
        layout.addLayout(header_layout)
        
        # Search field for history
        search_input = QLineEdit()
        search_input.setPlaceholderText("Search history by member name, book title...")
        search_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                padding: 10px 15px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
        """)
        layout.addWidget(search_input)
        
        # History table
        history_table = QTableWidget()
        history_table.setColumnCount(7)
        history_table.setHorizontalHeaderLabels([
            'BOOK TITLE', 'BORROWER', 'BORROWED DATE', 'DUE DATE', 'RETURNED DATE', 'DURATION', 'STATUS'
        ])
        
        history_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                alternate-background-color: #fafafa;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                outline: none;
            }
            QHeaderView::section {
                background-color: #f8fafc;
                padding: 15px;
                border: none;
                border-bottom: 2px solid #e2e8f0;
                color: #64748b;
                font-weight: bold;
                font-size: 11px;
                text-align: left;
            }
            QTableWidget::item {
                padding: 12px;
                border-bottom: 1px solid #f1f5f9;
                color: #1e293b;
                font-size: 13px;
            }
            QTableWidget::item:selected {
                background-color: #e0f2fe;
                color: #1e293b;
            }
        """)
        
        # Configure header
        header = history_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Book Title
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)     # Borrower
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)     # Borrowed Date
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)     # Due Date
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)     # Returned Date
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)     # Duration
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)     # Status
        
        history_table.setColumnWidth(1, 150)  # Borrower
        history_table.setColumnWidth(2, 110)  # Borrowed Date
        history_table.setColumnWidth(3, 110)  # Due Date
        history_table.setColumnWidth(4, 110)  # Returned Date
        history_table.setColumnWidth(5, 100)  # Duration
        history_table.setColumnWidth(6, 100)  # Status
        
        history_table.verticalHeader().setVisible(False)
        history_table.setShowGrid(False)
        history_table.setAlternatingRowColors(True)
        history_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        history_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        layout.addWidget(history_table)
        
        # Load history data
        try:
            connection = self.controller.get_connection()
            cursor = connection.cursor()
            
            # Get returned borrowings with book and member info
            cursor.execute("""
                SELECT b.id, b.member_id, b.book_id, bk.title, bk.author, 
                       b.borrow_date, b.due_date, b.return_date, b.status, m.name
                FROM borrowings b
                JOIN books bk ON b.book_id = bk.id
                LEFT JOIN members m ON b.member_id = m.id
                WHERE b.status = 'Returned'
                ORDER BY b.return_date DESC
                LIMIT 500
            """)
            
            history_records = cursor.fetchall()
            history_table.setRowCount(len(history_records))
            
            for row, record in enumerate(history_records):
                title = record['title']
                author = record['author']
                member_name = record['name'] or 'Unknown Member'
                borrow_date = record['borrow_date']
                due_date = record['due_date']
                return_date = record['return_date']
                
                # Ensure dates are date objects
                if isinstance(borrow_date, datetime):
                    borrow_date = borrow_date.date()
                if isinstance(due_date, datetime):
                    due_date = due_date.date()
                if isinstance(return_date, datetime):
                    return_date = return_date.date()
                
                # Calculate duration
                if return_date and borrow_date:
                    duration_days = (return_date - borrow_date).days
                    duration_text = f"{duration_days} days"
                else:
                    duration_text = "N/A"
                
                # Determine if returned on time or late
                if return_date and due_date:
                    was_late = return_date > due_date
                    status_text = "Returned Late" if was_late else "Returned On Time"
                    status_color = "#dc2626" if was_late else "#16a34a"
                else:
                    status_text = "Returned"
                    status_color = "#64748b"
                
                # Book Title
                book_text = f"{title}\n{author}"
                book_item = QTableWidgetItem(book_text)
                history_table.setItem(row, 0, book_item)
                
                # Borrower
                borrower_item = QTableWidgetItem(member_name)
                history_table.setItem(row, 1, borrower_item)
                
                # Borrowed Date
                borrowed_item = QTableWidgetItem(borrow_date.strftime('%m/%d/%Y'))
                history_table.setItem(row, 2, borrowed_item)
                
                # Due Date
                due_item = QTableWidgetItem(due_date.strftime('%m/%d/%Y'))
                history_table.setItem(row, 3, due_item)
                
                # Returned Date
                returned_item = QTableWidgetItem(return_date.strftime('%m/%d/%Y') if return_date else 'N/A')
                history_table.setItem(row, 4, returned_item)
                
                # Duration
                duration_item = QTableWidgetItem(duration_text)
                history_table.setItem(row, 5, duration_item)
                
                # Status
                status_item = QTableWidgetItem(status_text)
                status_item.setForeground(QColor(status_color))
                font = QFont()
                font.setBold(True)
                status_item.setFont(font)
                history_table.setItem(row, 6, status_item)
                
                # Set row height
                history_table.setRowHeight(row, 60)
            
            cursor.close()
            connection.close()
            
            # Add search functionality
            def filter_history():
                search_text = search_input.text().lower()
                for row in range(history_table.rowCount()):
                    should_show = False
                    for col in range(history_table.columnCount()):
                        item = history_table.item(row, col)
                        if item and search_text in item.text().lower():
                            should_show = True
                            break
                    history_table.setRowHidden(row, not should_show)
            
            search_input.textChanged.connect(filter_history)
            
            # Show record count
            count_label = QLabel(f"Total records: {len(history_records)}")
            count_label.setStyleSheet("color: #64748b; font-size: 12px;")
            layout.addWidget(count_label)
            
        except Exception as e:
            QMessageBox.warning(dialog, "Error", f"Failed to load borrowing history: {str(e)}")
        
        dialog.exec()
    
    # [CRUD:Borrowings:Update] ── Mark book as returned ──
    def return_book(self, borrow_id):
        """Handle book return with enhanced feedback and fine calculation"""
        try:
            from controllers.fine_controller import FineController
            from config.settings import FINE_CURRENCY, FINE_GRACE_PERIOD
            
            fine_controller = FineController()
            
            # Get borrowing details first for confirmation
            connection = self.controller.get_connection()
            cursor = connection.cursor()
            
            cursor.execute("""
                SELECT b.id, b.book_id, b.member_id, b.borrow_date, b.due_date, b.status,
                       bk.title, bk.author, m.name
                FROM borrowings b
                JOIN books bk ON b.book_id = bk.id
                LEFT JOIN members m ON b.member_id = m.id
                WHERE b.id = %s
            """, (borrow_id,))
            
            borrowing_info = cursor.fetchone()
            cursor.close()
            connection.close()
            
            if not borrowing_info:
                QMessageBox.warning(self, "Error", "Borrowing record not found.")
                return
            
            book_id = borrowing_info['book_id']
            member_id = borrowing_info['member_id']
            book_title = borrowing_info['title']
            book_author = borrowing_info['author']
            member_name = borrowing_info['name'] or 'Unknown Member'
            borrow_date = borrowing_info['borrow_date']
            due_date = borrowing_info['due_date']
            status = borrowing_info['status']
            
            # Calculate if it was returned late and fine amount
            today = date.today()
            days_borrowed = (today - borrow_date).days
            days_overdue = (today - due_date).days
            
            # Better display for days borrowed
            if days_borrowed == 0:
                days_text = "Same day return"
            elif days_borrowed == 1:
                days_text = "1 day"
            else:
                days_text = f"{days_borrowed} days"
            
            # Calculate fine if overdue
            fine_amount = 0
            fine_message = ""
            if days_overdue > FINE_GRACE_PERIOD:
                fine_amount = fine_controller.calculate_overdue_fine(days_overdue)
                if fine_amount > 0:
                    fine_message = f"\n\n💰 FINE NOTICE:\nThis book is {days_overdue} day(s) overdue.\nFine Amount: {FINE_CURRENCY}{fine_amount:.2f}\n(After {FINE_GRACE_PERIOD}-day grace period)"
            elif days_overdue > 0:
                fine_message = f"\n\n⚠ This book is {days_overdue} day(s) overdue.\n(Within {FINE_GRACE_PERIOD}-day grace period - No fine)"
            
            # Simple confirmation message
            confirm_message = f"""Return this book?

Book: {book_title} by {book_author}
Member: {member_name} ({member_id})
Borrowed: {borrow_date.strftime('%Y-%m-%d')}
Due Date: {due_date.strftime('%Y-%m-%d')}
Days Borrowed: {days_text}{fine_message}"""
            
            # Create simple custom dialog
            dialog = QDialog(self)
            dialog.setWindowTitle("Confirm Return")
            dialog.setModal(True)
            dialog.setFixedSize(500, 300)
            
            layout = QVBoxLayout(dialog)
            layout.setSpacing(15)
            layout.setContentsMargins(20, 20, 20, 20)
            
            # Message text
            message_label = QLabel(confirm_message)
            message_label.setWordWrap(True)
            if fine_amount > 0:
                message_label.setStyleSheet("color: #dc2626; font-weight: bold;")
            layout.addWidget(message_label)
            
            layout.addStretch()
            
            # Buttons
            button_layout = QHBoxLayout()
            button_layout.addStretch()
            
            no_btn = QPushButton("Cancel")
            no_btn.setFixedSize(100, 35)
            no_btn.setStyleSheet("background-color: #6c757d; color: white; border-radius: 4px;")
            no_btn.clicked.connect(dialog.reject)
            
            yes_btn = QPushButton("Process Return")
            yes_btn.setFixedSize(120, 35)
            yes_btn.setStyleSheet("background-color: #3b82f6; color: white; border-radius: 4px; font-weight: bold;")
            yes_btn.clicked.connect(dialog.accept)
            
            button_layout.addWidget(no_btn)
            button_layout.addWidget(yes_btn)
            
            layout.addLayout(button_layout)
            
            if dialog.exec() == QDialog.DialogCode.Accepted:
                connection = self.controller.get_connection()
                cursor = connection.cursor()
                
                # Update borrowing record
                cursor.execute("""
                    UPDATE borrowings 
                    SET status = 'Returned', return_date = CURDATE()
                    WHERE id = %s
                """, (borrow_id,))
                
                # Update available copies
                cursor.execute("""
                    UPDATE books SET available_copies = available_copies + 1 
                    WHERE id = %s
                """, (book_id,))
                
                # Create fine if applicable
                fine_created = False
                if fine_amount > 0:
                    fine_id = fine_controller.create_overdue_fine(
                        member_id=member_id,
                        borrowing_id=borrow_id,
                        days_overdue=days_overdue,
                        book_title=book_title
                    )
                    if fine_id:
                        fine_created = True
                
                # Log the activity
                activity_details = f"Returned '{book_title}' - {days_borrowed} days borrowed"
                if fine_created:
                    activity_details += f" - Fine: {FINE_CURRENCY}{fine_amount:.2f}"
                
                cursor.execute("""
                    INSERT INTO activity_log (member_id, action_type, details)
                    VALUES (%s, 'ReturnBook', %s)
                """, (member_id, activity_details))
                
                connection.commit()
                
                # Success message
                success_message = f"""✅ Book Returned Successfully!

Book: {book_title}
Member: {member_name} ({member_id})
Return Date: {today.strftime('%A, %B %d, %Y')}
Total Days Borrowed: {days_text}"""
                
                if fine_created:
                    success_message += f"""\n\n💰 Fine Created:
Amount: {FINE_CURRENCY}{fine_amount:.2f}
Days Overdue: {days_overdue}
Status: Pending Payment

Please process payment in Fines & Penalties section."""
                elif days_overdue > 0 and not fine_created:
                    success_message += f"\n\n✓ No fine applied (within grace period)"
                
                success_message += "\n\nThe book inventory has been updated automatically."
                
                QMessageBox.information(self, "Return Successful", success_message)
                
                # Refresh data
                self.load_current_borrowings()
                self.load_available_books()
                self.load_books()  # Refresh main books list
                
                cursor.close()
                connection.close()
                
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error", f"Failed to return book: {str(e)}")
    
    def filter_borrowings(self):
        """Filter borrowings based on search text and status"""
        search_text = self.borrowing_search.text().lower()
        status_filter = self.status_filter.currentText()
        
        visible_count = 0
        for row in range(self.borrowings_table.rowCount()):
            show_row = True
            
            # Text search in book title and borrower columns
            if search_text:
                book_item = self.borrowings_table.item(row, 0)  # Book Title
                borrower_item = self.borrowings_table.item(row, 1)  # Borrower
                due_date_item = self.borrowings_table.item(row, 2)  # Due Date
                
                book_text = book_item.text().lower() if book_item else ""
                borrower_text = borrower_item.text().lower() if borrower_item else ""
                due_date_text = due_date_item.text().lower() if due_date_item else ""
                
                if (search_text not in book_text and 
                    search_text not in borrower_text and 
                    search_text not in due_date_text):
                    show_row = False
            
            # Status filter - check the status widget in column 3
            if show_row and status_filter != "All Status":
                status_widget = self.borrowings_table.cellWidget(row, 3)
                if status_widget:
                    status_label = status_widget.findChild(QLabel)
                    if status_label:
                        status_text = status_label.text().lower()
                        if status_filter == "Active" and "active" not in status_text:
                            show_row = False
                        elif status_filter == "Overdue" and "overdue" not in status_text:
                            show_row = False
            
            self.borrowings_table.setRowHidden(row, not show_row)
            if show_row:
                visible_count += 1
        
        # Update count badge to show filtered results
        if search_text or status_filter != "All Status":
            self.active_count_badge.setText(f"{visible_count} SHOWING")
        else:
            self.active_count_badge.setText(f"{self.borrowings_table.rowCount()} ACTIVE")
    
    def update_available_copies(self):
        """Update available copies when total copies changes"""
        self.available_input.setValue(self.copies_input.value())
    
    # [CRUD:Books:Create] ── Add Book form submission ──
    def add_book(self):
        """Add a new book to the database"""
        # Validate required fields
        if not all([self.title_input.text().strip(), 
                   self.author_input.text().strip(), 
                   self.isbn_input.text().strip(), 
                   self.category_combo.currentText().strip()]):
            QMessageBox.warning(self, "Validation Error", 
                              "Please fill in all required fields (Title, Author, ISBN, Category)")
            return
        
        # Validate publication year is not in the future
        current_year = datetime.now().year
        if self.year_input.value() > current_year:
            QMessageBox.warning(self, "Validation Error", 
                              f"Publication year cannot be in the future (current year: {current_year})")
            return
        
        # Check if available copies doesn't exceed total copies
        if self.available_input.value() > self.copies_input.value():
            QMessageBox.warning(self, "Validation Error", 
                              "Available copies cannot exceed total copies")
            return
        
        # Prepare book data
        book_data = {
            'title': self.title_input.text().strip(),
            'author': self.author_input.text().strip(),
            'isbn': self.isbn_input.text().strip(),
            'category': self.category_combo.currentText().strip(),
            'publisher': self.publisher_input.text().strip() or None,
            'publication_year': self.year_input.value() or None,
            'copies': self.copies_input.value(),
            'available_copies': self.available_input.value(),
            'purpose': self.purpose_combo.currentText(),
            'description': self.description_input.toPlainText().strip() or None
        }
        
        try:
            result = self.controller.add_book(book_data)
            
            if result:
                QMessageBox.information(self, "Success", 
                                      f"Book '{book_data['title']}' added successfully!")
                self.clear_add_book_form()
                # Refresh the books list in the Browse Books tab
                self.load_books()
            else:
                # Get more detailed error information
                error_msg = getattr(self.db, 'last_error', 'Unknown database error')
                QMessageBox.critical(self, "Error", f"Failed to add book to database\nError: {error_msg}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add book: {str(e)}")
    
    def clear_add_book_form(self):
        """Clear all form fields in the add book tab"""
        self.title_input.clear()
        self.author_input.clear()
        self.isbn_input.clear()
        self.category_combo.setCurrentIndex(0)
        self.publisher_input.clear()
        self.year_input.setValue(datetime.now().year)
        self.copies_input.setValue(1)
        self.available_input.setValue(1)
        self.purpose_combo.setCurrentIndex(0)
        self.description_input.clear()
        
        self.title_input.setFocus()
    
    def return_selected_books(self):
        """Return multiple selected books at once"""
        try:
            # Get all selected rows
            selected_rows = set()
            for row in range(self.borrowings_table.rowCount()):
                if not self.borrowings_table.isRowHidden(row):
                    # Check if there's a checkbox or selection
                    selected_rows.add(row)
            
            if not selected_rows:
                QMessageBox.information(
                    self,
                    "No Selection",
                    "Please select books to return using the Return button on each row."
                )
                return
            
            # Show a dialog to select which books to return
            dialog = QDialog(self)
            dialog.setWindowTitle("Return Books")
            dialog.setModal(True)
            dialog.setMinimumWidth(600)
            dialog.setMinimumHeight(400)
            
            layout = QVBoxLayout(dialog)
            
            label = QLabel("Select books to mark as returned:")
            label.setStyleSheet("font-weight: bold; font-size: 14px; margin-bottom: 10px;")
            layout.addWidget(label)
            
            # Create a list widget with checkboxes
            list_widget = QListWidget()
            list_widget.setStyleSheet("""
                QListWidget {
                    border: 1px solid #e2e8f0;
                    border-radius: 6px;
                    padding: 5px;
                }
                QListWidget::item {
                    padding: 8px;
                    border-bottom: 1px solid #f1f5f9;
                }
                QListWidget::item:hover {
                    background-color: #f8fafc;
                }
            """)
            
            # Store borrowing IDs with list items
            borrowing_ids = []
            
            connection = self.controller.get_connection()
            cursor = connection.cursor()
            
            cursor.execute("""
                SELECT b.id, bk.title, bk.author, m.name, b.due_date
                FROM borrowings b
                JOIN books bk ON b.book_id = bk.id
                LEFT JOIN members m ON b.member_id = m.id
                WHERE b.status IN ('Borrowed', 'Overdue')
                ORDER BY b.due_date ASC
            """)
            
            borrowings = cursor.fetchall()
            cursor.close()
            connection.close()
            
            for borrowing in borrowings:
                item_text = f"{borrowing['title']} by {borrowing['author']} - {borrowing['name']} (Due: {borrowing['due_date'].strftime('%m/%d/%Y')})"
                item = QListWidgetItem(item_text)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Unchecked)
                list_widget.addItem(item)
                borrowing_ids.append(borrowing['id'])
            
            layout.addWidget(list_widget)
            
            # Buttons
            button_layout = QHBoxLayout()
            
            select_all_btn = QPushButton("Select All")
            select_all_btn.clicked.connect(lambda: self._select_all_items(list_widget, True))
            
            deselect_all_btn = QPushButton("Deselect All")
            deselect_all_btn.clicked.connect(lambda: self._select_all_items(list_widget, False))
            
            return_btn = QPushButton("Return Selected")
            return_btn.setStyleSheet("""
                QPushButton {
                    background-color: #10b981;
                    color: white;
                    padding: 10px 20px;
                    border-radius: 6px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background-color: #059669;
                }
            """)
            
            cancel_btn = QPushButton("Cancel")
            cancel_btn.clicked.connect(dialog.reject)
            
            button_layout.addWidget(select_all_btn)
            button_layout.addWidget(deselect_all_btn)
            button_layout.addStretch()
            button_layout.addWidget(return_btn)
            button_layout.addWidget(cancel_btn)
            
            layout.addLayout(button_layout)
            
            # Handle return action
            def process_returns():
                selected_borrowing_ids = []
                for i in range(list_widget.count()):
                    item = list_widget.item(i)
                    if item.checkState() == Qt.CheckState.Checked:
                        selected_borrowing_ids.append(borrowing_ids[i])
                
                if not selected_borrowing_ids:
                    QMessageBox.warning(dialog, "No Selection", "Please select at least one book to return.")
                    return
                
                # Confirm return
                reply = QMessageBox.question(
                    dialog,
                    "Confirm Return",
                    f"Are you sure you want to mark {len(selected_borrowing_ids)} book(s) as returned?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                
                if reply == QMessageBox.StandardButton.Yes:
                    success_count = 0
                    for borrow_id in selected_borrowing_ids:
                        try:
                            self.return_book(borrow_id)
                            success_count += 1
                        except:
                            pass
                    
                    QMessageBox.information(
                        dialog,
                        "Success",
                        f"Successfully returned {success_count} book(s)."
                    )
                    dialog.accept()
                    self.load_current_borrowings()
            
            return_btn.clicked.connect(process_returns)
            
            dialog.exec()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to process returns:\n{str(e)}")
    
    def _select_all_items(self, list_widget, checked):
        """Helper to select/deselect all items in a list widget"""
        state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
        for i in range(list_widget.count()):
            list_widget.item(i).setCheckState(state)
    
    def sort_borrowings_by_column(self, column):
        """Sort borrowings table by column"""
        # This will be triggered when header is clicked if we enable sorting
        pass
    
    def view_borrowing_receipt(self, book_data, member_name, member_id, due_date, borrow_date):
        """Display receipt for an existing borrowing"""
        receipt_dialog = QDialog(self)
        receipt_dialog.setWindowTitle("Borrowing Receipt")
        receipt_dialog.setMinimumSize(600, 550)
        
        layout = QVBoxLayout(receipt_dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Generate receipt HTML with borrow date
        receipt_text = self.generate_borrowing_receipt_html(book_data, member_name, member_id, due_date, borrow_date)
        
        # Text browser to display receipt
        receipt_display = QTextBrowser()
        receipt_display.setHtml(receipt_text)
        receipt_display.setStyleSheet("""
            QTextBrowser {
                background-color: white;
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        layout.addWidget(receipt_display)
        
        # Buttons layout
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        # Print button
        print_btn = QPushButton("Print Receipt")
        print_btn.setFixedSize(140, 45)
        print_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
        """)
        print_btn.clicked.connect(lambda: self.print_borrowing_receipt(receipt_text))
        
        # Save as PDF button
        save_pdf_btn = QPushButton("Save as PDF")
        save_pdf_btn.setFixedSize(140, 45)
        save_pdf_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        save_pdf_btn.clicked.connect(lambda: self.save_borrowing_receipt_as_pdf(receipt_text, member_name, book_data.get('title', 'book')))
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.setFixedSize(100, 45)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #6b7280;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #4b5563;
            }
        """)
        close_btn.clicked.connect(receipt_dialog.accept)
        
        button_layout.addWidget(print_btn)
        button_layout.addWidget(save_pdf_btn)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        receipt_dialog.exec()
    
    def generate_borrowing_receipt_html(self, book_data, member_name, member_id, due_date, borrow_date):
        """Generate HTML formatted receipt for existing borrowing"""
        transaction_id = f"BRW{borrow_date.replace('-', '')}"
        
        book_title = book_data.get('title', 'N/A')
        book_author = book_data.get('author', 'N/A')
        book_id = book_data.get('id', 'N/A')
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    padding: 20px;
                }}
                .receipt {{
                    max-width: 500px;
                    margin: 0 auto;
                    border: 2px solid #333;
                    padding: 20px;
                }}
                h1 {{
                    text-align: center;
                    margin: 0 0 10px 0;
                    font-size: 24px;
                }}
                h2 {{
                    text-align: center;
                    margin: 0 0 20px 0;
                    font-size: 16px;
                    font-weight: normal;
                    color: #666;
                }}
                .info {{
                    margin: 15px 0;
                    padding: 10px 0;
                    border-bottom: 1px solid #ddd;
                }}
                .info:last-child {{
                    border-bottom: none;
                }}
                .label {{
                    font-weight: bold;
                    display: inline-block;
                    width: 150px;
                }}
                .dates {{
                    background: #f9f9f9;
                    padding: 15px;
                    margin: 15px 0;
                    border: 1px solid #ddd;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 20px;
                    padding-top: 15px;
                    border-top: 1px dashed #999;
                    font-size: 12px;
                    color: #666;
                }}
            </style>
        </head>
        <body>
            <div class="receipt">
                <h1>LibTracker</h1>
                <h2>Borrowing Receipt</h2>
                
                <div class="info">
                    <div><span class="label">Transaction ID:</span> {transaction_id}</div>
                    <div><span class="label">Date:</span> {borrow_date}</div>
                </div>
                
                <div class="info">
                    <div><span class="label">Member Name:</span> {member_name}</div>
                    <div><span class="label">Member ID:</span> {member_id}</div>
                </div>
                
                <div class="info">
                    <div><span class="label">Book Title:</span> {book_title}</div>
                    <div><span class="label">Author:</span> {book_author}</div>
                    <div><span class="label">Book ID:</span> {book_id}</div>
                </div>
                
                <div class="dates">
                    <div><span class="label">Borrowed On:</span> {borrow_date}</div>
                    <div><span class="label">Due Date:</span> {due_date}</div>
                </div>
                
                <div class="footer">
                    <p>Please return by due date to avoid late fees.</p>
                    <p>LibTracker System</p>
                </div>
            </div>
        </body>
        </html>
        """
        return html
    
    def print_borrowing_receipt(self, receipt_html):
        """Print the receipt"""
        try:
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            
            print_dialog = QPrintDialog(printer, self)
            if print_dialog.exec() == QDialog.DialogCode.Accepted:
                document = QTextDocument()
                document.setHtml(receipt_html)
                document.print(printer)
                QMessageBox.information(self, "Success", "Receipt sent to printer!")
        except Exception as e:
            QMessageBox.warning(self, "Print Error", f"Failed to print receipt: {str(e)}")
    
    def save_borrowing_receipt_as_pdf(self, receipt_html, member_name, book_title):
        """Save the receipt as PDF"""
        try:
            # Create safe filename
            safe_member_name = "".join(c for c in member_name if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_book_title = "".join(c for c in book_title if c.isalnum() or c in (' ', '-', '_')).strip()[:30]
            default_filename = f"Receipt_{safe_member_name}_{safe_book_title}_{datetime.now().strftime('%Y%m%d')}.pdf"
            
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save Receipt as PDF",
                default_filename,
                "PDF Files (*.pdf)"
            )
            
            if file_path:
                printer = QPrinter(QPrinter.PrinterMode.HighResolution)
                printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
                printer.setOutputFileName(file_path)
                
                document = QTextDocument()
                document.setHtml(receipt_html)
                document.print(printer)
                
                QMessageBox.information(self, "Success", f"Receipt saved as PDF:\n{file_path}")
        except Exception as e:
            QMessageBox.warning(self, "Save Error", f"Failed to save PDF: {str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BookManagementPage()
    window.show()
    sys.exit(app.exec())