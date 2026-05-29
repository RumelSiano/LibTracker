import sys
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                             QPushButton, QFrame, QListWidget, QScrollArea, QTableWidget,
                             QTableWidgetItem, QHeaderView)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor
from models.book_model import BooksDatabase

class SearchSys(QWidget):
    def __init__(self):
        super().__init__()
        self.db = BooksDatabase()
        self.init_ui()
        
    def init_ui(self):
        # Main layout 
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 25, 40, 25)
        main_layout.setSpacing(15)
        
        # Search card 
        search_card = QFrame()
        search_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                padding: 25px;
                border: 2px solid #e2e8f0;
            }
        """)
        
        search_layout = QVBoxLayout(search_card)
        search_layout.setSpacing(15)
        
        # Search input 
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter book title, author, ISBN, or keywords...")
        self.search_input.setFixedHeight(48)
        self.search_input.setFont(QFont("Segoe UI", 11))
        self.search_input.returnPressed.connect(self.search_books)
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 12px 16px;
                border: 2px solid #cbd5e0;
                border-radius: 8px;
                background-color: #f7fafc;
                color: #2d3748;
                font-size: 11px;
            }
            QLineEdit:focus {
                border: 2px solid #3182ce;
                background-color: white;
                outline: none;
            }
            QLineEdit::placeholder {
                color: #a0aec0;
            }
        """)
        search_layout.addWidget(self.search_input)
        
        # Search button 
        search_btn = QPushButton("Search")
        search_btn.setFixedHeight(48)
        search_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        search_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        search_btn.clicked.connect(self.search_books)
        search_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3182ce, stop:1 #2c5282);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2c5282, stop:1 #2a4365);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1e3a5f, stop:1 #1a2332);
            }
        """)
        search_layout.addWidget(search_btn)
        
        # Results table with balanced styling
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(5)
        self.results_table.setHorizontalHeaderLabels(["Title", "Author", "ISBN", "Status", "Available/Total"])
        self.results_table.horizontalHeader().setStretchLastSection(False)
        self.results_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.results_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.results_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.results_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.results_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.results_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.results_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.results_table.setAlternatingRowColors(True)
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.setMinimumHeight(350)
        self.results_table.setMaximumHeight(500)
        self.results_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                gridline-color: #e2e8f0;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #f7fafc;
            }
            QTableWidget::item:selected {
                background-color: #bee3f8;
                color: #2c5282;
            }
            QHeaderView::section {
                background-color: #edf2f7;
                color: #2d3748;
                padding: 10px;
                border: none;
                border-bottom: 2px solid #cbd5e0;
                font-weight: bold;
                font-size: 11px;
            }
            QTableWidget::item:alternate {
                background-color: #f7fafc;
            }
        """)
        search_layout.addWidget(self.results_table)
        
        main_layout.addWidget(search_card)
        
        self.setLayout(main_layout)
        
    def search_books(self):
        query = self.search_input.text().strip()
        
        # Clear previous results
        self.results_table.setRowCount(0)
        
        if query:
            try:
                # Search for books in the database
                books = self.db.search_books(search_term=query, limit=100)
                
                if books:
                    self.results_table.setRowCount(len(books))
                    for row, book in enumerate(books):
                        title = book.get("title", "Unknown Title")
                        author = book.get("author", "Unknown Author")
                        isbn = book.get("isbn", "No ISBN")
                        available = book.get("available", 0)
                        total = book.get("quantity", 0)
                        
                        # Determine status
                        if available > 0:
                            status = "Available"
                        else:
                            status = "Borrowed"
                        
                        # Create table items
                        title_item = QTableWidgetItem(title)
                        author_item = QTableWidgetItem(author)
                        isbn_item = QTableWidgetItem(isbn)
                        status_item = QTableWidgetItem(status)
                        copies_item = QTableWidgetItem(f"{available}/{total}")
                        
                        # Apply color styling to status
                        if available > 0:
                            status_item.setForeground(QColor("#38a169"))
                        else:
                            status_item.setForeground(QColor("#e53e3e"))
                        
                        # Center align some columns
                        isbn_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                        status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                        copies_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                        
                        # Add items to table
                        self.results_table.setItem(row, 0, title_item)
                        self.results_table.setItem(row, 1, author_item)
                        self.results_table.setItem(row, 2, isbn_item)
                        self.results_table.setItem(row, 3, status_item)
                        self.results_table.setItem(row, 4, copies_item)
                else:
                    # Show "no results" message
                    self.results_table.setRowCount(1)
                    no_results = QTableWidgetItem("No books found matching your search.")
                    no_results.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.results_table.setItem(0, 0, no_results)
                    self.results_table.setSpan(0, 0, 1, 5)
            except Exception as e:
                print(f"Search error: {e}")
                self.results_table.setRowCount(1)
                error_item = QTableWidgetItem(f"Error occurred while searching: {str(e)}")
                error_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.results_table.setItem(0, 0, error_item)
                self.results_table.setSpan(0, 0, 1, 5)
        else:
            # Show prompt message
            self.results_table.setRowCount(1)
            prompt_item = QTableWidgetItem("Please enter a search term to find books.")
            prompt_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.results_table.setItem(0, 0, prompt_item)
            self.results_table.setSpan(0, 0, 1, 5)
