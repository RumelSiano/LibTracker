import sys
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QScrollArea,
    QPushButton,
    QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor

class BorrowingReportWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Borrowing Activity Report")
        self.resize(1180, 820)
        self.setStyleSheet("background-color: #f9fafb;")

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(28, 24, 28, 24)
        main_layout.setSpacing(20)

        self.create_header(main_layout)
        self.create_filter_row(main_layout)
        self.create_summary_cards(main_layout)
        self.create_table_area(main_layout)

        self.load_sample_data()

    def create_header(self, parent_layout):
        header = QHBoxLayout()
        title = QLabel("Borrowing Activity Report")
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: #111827;")
        header.addWidget(title)

        self.updated_label = QLabel(f"Last Updated: {datetime.now().strftime('%I:%M %p')}")
        self.updated_label.setStyleSheet("color: #6b7280; font-size: 14px;")
        header.addStretch()
        header.addWidget(self.updated_label)

        parent_layout.addLayout(header)

    def create_filter_row(self, parent_layout):
        filter_row = QHBoxLayout()
        filter_row.setSpacing(16)
        filter_row.setContentsMargins(0, 8, 0, 20)

        # Date Range
        date_part = QHBoxLayout()
        date_part.setSpacing(8)
        lbl_date = QLabel("Date Range:")
        lbl_date.setStyleSheet("font-weight: 500; color: #374151;")
        date_part.addWidget(lbl_date)

        self.preset_combo = QComboBox()
        self.preset_combo.setFixedWidth(160)
        self.preset_combo.addItems([
            "This Day", "This Week", "This Month",
            "Last 30 Days", "Last 90 Days", "This Year", "All Time"
        ])
        date_part.addWidget(self.preset_combo)
        filter_row.addLayout(date_part)

        # Search + Apply
        search_part = QHBoxLayout()
        search_part.setSpacing(10)
        search_part.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Book title, borrower name, ID...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 9px 12px;
                border: 1px solid #d1d5db;
                border-radius: 6px;
                background: white;
                min-width: 280px;
            }
        """)
        search_part.addWidget(self.search_input)

        apply_btn = QPushButton("Apply Filters")
        apply_btn.setFixedSize(130, 36)
        apply_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: 500;
            }
            QPushButton:hover { background-color: #2563eb; }
        """)
        apply_btn.clicked.connect(self.apply_filters)
        search_part.addWidget(apply_btn)

        filter_row.addLayout(search_part, stretch=1)

        parent_layout.addLayout(filter_row)

    def create_summary_cards(self, parent_layout):
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(24)
        cards_layout.setContentsMargins(0, 0, 0, 24)

        stats = [
            ("Total Borrowings",   "248",  "#10b981"),
            ("Currently Borrowed", "87",   "#3b82f6"),
            ("Overdue",            "12",   "#ef4444"),
            ("Fines Pending",      "₱1,450", "#f59e0b")
        ]

        for title, value, color in stats:
            card = QFrame()
            card.setFrameShape(QFrame.Shape.Box)
            card.setFrameShadow(QFrame.Shadow.Plain)
            card.setLineWidth(2)
            card.setStyleSheet("""
                QFrame {
                    border: 2px solid black;
                    border-radius: 8px;
                    background: white;
                    padding: 16px 24px;
                }
            """)

            card_layout = QVBoxLayout(card)
            card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.setSpacing(6)

            num_label = QLabel(value)
            num_label.setStyleSheet(f"font-size: 34px; font-weight: bold; color: {color}; margin: 0;")
            card_layout.addWidget(num_label)

            title_label = QLabel(title)
            title_label.setStyleSheet("font-size: 13px; color: #4b5563; font-weight: 500; margin: 0;")
            card_layout.addWidget(title_label)

            cards_layout.addWidget(card)

        parent_layout.addLayout(cards_layout)

    def create_table_area(self, parent_layout):
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "Date", "Book Title", "Borrower", "Due Date", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background: white;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                gridline-color: #f3f4f6;
            }
            QHeaderView::section {
                background: #1f2937;
                color: white;
                padding: 10px;
                border: none;
            }
            QTableWidget::item {
                padding: 8px;
            }
        """)
        self.table.verticalHeader().setVisible(False)

        scroll = QScrollArea()
        scroll.setWidget(self.table)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; }")

        parent_layout.addWidget(scroll, stretch=1)

    def load_sample_data(self):
        sample = [
            ("2026-01-25", "Python Crash Course",        "Juan Dela Cruz", "2026-02-08", "Active"),
            ("2026-01-24", "Clean Code",                 "Maria Santos",   "2026-02-07", "Overdue"),
            ("2026-01-23", "The Pragmatic Programmer",   "Pedro Reyes",    "2026-02-06", "Active"),
            ("2026-01-22", "Design Patterns",            "Ana Lim",        "2026-02-05", "Returned"),
            ("2026-01-21", "Introduction to Algorithms", "Carlos Gomez",   "2026-02-04", "Overdue"),
        ]

        self.table.setRowCount(len(sample))
        for r, (date, title, borrower, due, status) in enumerate(sample):
            items = [QTableWidgetItem(v) for v in (date, title, borrower, due, status)]
            
            if status == "Overdue":
                items[4].setForeground(QColor("#ef4444"))
                items[4].setFont(QFont("Segoe UI", weight=QFont.Weight.Bold))
            elif status == "Active":
                items[4].setForeground(QColor("#10b981"))

            for c, item in enumerate(items):
                self.table.setItem(r, c, item)

    def apply_filters(self):
        self.table.clearContents()
        self.load_sample_data()
        self.updated_label.setText(f"Last Updated: {datetime.now().strftime('%I:%M %p')}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BorrowingReportWindow()
    window.show()
    sys.exit(app.exec())