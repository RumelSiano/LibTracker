from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout, QFrame, 
    QPushButton, QTableWidget, QTableWidgetItem, QScrollArea,
    QGroupBox, QProgressBar, QSizePolicy, QSpacerItem, QTabWidget,
    QGraphicsDropShadowEffect, QHeaderView, QLineEdit, QCheckBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap, QPalette, QColor, QIcon
from PyQt6.QtSvgWidgets import QSvgWidget
import datetime
from datetime import timedelta

# Import the database connection
from controllers.dashboard_controller import DashboardController
from config.ui_theme import ACCENT_TEAL, ACCENT_NAVY, ACCENT_AMBER, ACCENT_ROSE
from chart_widget import ChartWidget

class ModernMetricCard(QFrame):
    """Modern metric card with clean design and shadow effect"""
    
    def __init__(self, title, subtitle, value, icon_char, color_hex, icon_path=None):
        super().__init__()
        self.title = title
        self.subtitle = subtitle
        self._value = value
        self.icon_char = icon_char
        self.color_hex = color_hex
        self.icon_path = icon_path
        
        self.value_label = None
        
        self.init_ui()
    
    def init_ui(self):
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

        # Header with title and icon
        header = QHBoxLayout()
        title_lbl = QLabel(self.title.upper())
        title_lbl.setStyleSheet("color: #64748B; font-size: 11px; font-weight: bold; border: none;")
        header.addWidget(title_lbl)
        header.addStretch()
        
        # Icon container
        if self.icon_path:
            # Use SVG icon if path is provided
            svg_widget = QSvgWidget(self.icon_path)
            svg_widget.setFixedSize(28, 28)
            
            icon_box = QFrame()
            icon_box.setFixedSize(40, 40)
            icon_box.setStyleSheet(f"background-color: {self.color_hex}20; border-radius: 8px; border: none;")
            
            icon_layout = QHBoxLayout(icon_box)
            icon_layout.setContentsMargins(6, 6, 6, 6)
            icon_layout.addWidget(svg_widget)
            
            header.addWidget(icon_box)
        else:
            # Fallback to simple colored box
            icon_box = QFrame()
            icon_box.setFixedSize(32, 32)
            icon_box.setStyleSheet("background-color: #F1F5F9; border-radius: 6px; border: none;")
            header.addWidget(icon_box)

        # Value label
        self.value_label = QLabel(str(self._value))
        self.value_label.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        self.value_label.setStyleSheet("color: #0F172A; border: none;")

        # Growth indicator (optional)
        self.growth_label = QLabel("")
        self.growth_label.setStyleSheet("color: #10B981; font-size: 11px; font-weight: bold; border: none;")

        layout.addLayout(header)
        layout.addWidget(self.value_label)
        layout.addWidget(self.growth_label)
    
    def set_value(self, value, growth=None):
        """Update the card value and optional growth indicator"""
        self._value = value
        if self.value_label:
            self.value_label.setText(str(value))
        
        # Update growth label if provided
        if growth and hasattr(self, 'growth_label'):
            self.growth_label.setText(growth)
            self.growth_label.setStyleSheet("color: #10B981; font-size: 11px; font-weight: bold; border: none;")

class CategoryStatWidget(QWidget):
    """Custom progress bar for category statistics"""
    def __init__(self, label, percentage, color):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 5, 0, 5)
        layout.setSpacing(4)

        header = QHBoxLayout()
        lbl = QLabel(label)
        lbl.setStyleSheet("color: #4A5568; font-size: 11px; font-weight: bold; border: none;")
        percent_lbl = QLabel(f"{percentage}%")
        percent_lbl.setStyleSheet("color: #718096; font-size: 11px; border: none;")
        
        header.addWidget(lbl)
        header.addStretch()
        header.addWidget(percent_lbl)

        bar = QProgressBar()
        bar.setFixedHeight(8)
        bar.setTextVisible(False)
        bar.setValue(percentage)
        bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: #EDF2F7;
                border-radius: 4px;
                border: none;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 4px;
            }}
        """)

        layout.addLayout(header)
        layout.addWidget(bar)

class CategoryStatsCard(QFrame):
    """Card displaying collection breakdown with progress bars"""
    def __init__(self):
        super().__init__()
        self.stat_widgets = []
        self.init_ui()
    
    def init_ui(self):
        self.setFixedWidth(350)
        self.setStyleSheet("QFrame { background-color: white; border-radius: 12px; border: none; }")
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)

        title = QLabel("COLLECTION BREAKDOWN")
        title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        title.setStyleSheet("color: #2D3748; margin-bottom: 10px; border: none;")
        layout.addWidget(title)

        # Default statistics (will be updated from database)
        self.stat_widgets = [
            CategoryStatWidget("Fiction & Literature", 45, "#4299E1"),
            CategoryStatWidget("Science & Technology", 30, "#48BB78"),
            CategoryStatWidget("History & Biography", 15, "#ED8936"),
            CategoryStatWidget("Magazines & Others", 10, "#A0AEC0")
        ]
        
        for widget in self.stat_widgets:
            layout.addWidget(widget)
        
        layout.addStretch()
    
    def update_categories(self, categories_data):
        """Update category statistics
        
        Args:
            categories_data: List of tuples (label, percentage, color)
        """
        # Clear existing widgets
        for widget in self.stat_widgets:
            widget.deleteLater()
        self.stat_widgets.clear()
        
        # Add new widgets
        layout = self.layout()
        for label, percentage, color in categories_data:
            widget = CategoryStatWidget(label, percentage, color)
            self.stat_widgets.append(widget)
            # Insert before the stretch
            layout.insertWidget(layout.count() - 1, widget)

class StatusTableCard(QFrame):
    """A card containing a table to show Active/Inactive status of members or items"""
    def __init__(self):
        super().__init__()
        self.table = None
        self.init_ui()
    
    def init_ui(self):
        self.setStyleSheet("QFrame { background-color: white; border-radius: 12px; border: none; }")
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Table Title
        title = QLabel("MEMBER MANAGEMENT")
        title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        title.setStyleSheet("color: #2D3748; margin-bottom: 10px;")
        layout.addWidget(title)

        # Create Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["NAME", "ID", "ROLE", "STATUS"])
        self.table.setRowCount(0)
        
        # Styling the table
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                gridline-color: #F7FAFC;
                border: none;
                font-size: 12px;
                color: #4A5568;
            }
            QHeaderView::section {
                background-color: #F7FAFC;
                padding: 8px;
                border: none;
                font-weight: bold;
                color: #718096;
                text-align: left;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #EDF2F7;
            }
        """)

        # Table behavior
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        layout.addWidget(self.table)
    
    def update_data(self, data):
        """Update table with provided data
        
        Args:
            data: List of tuples (name, id, role, status)
        """
        self.table.setRowCount(len(data))
        
        for row, (name, id_num, role, status) in enumerate(data):
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(id_num))
            self.table.setItem(row, 2, QTableWidgetItem(role))
            
            status_item = QTableWidgetItem(status)
            # Apply color based on status
            if status == "ACTIVE":
                status_item.setForeground(QColor("#38A169"))  # Green
            else:
                status_item.setForeground(QColor("#E53E3E"))  # Red
            
            self.table.setItem(row, 3, status_item)

class StatCard(QFrame):
    """A modern card widget for displaying statistics with enhanced visual design"""
    def __init__(self, title, value, subtitle="", color="#3498db", icon="■", trend=None):
        super().__init__()
        self._color = color
        self._icon = icon
        self._trend = trend
        self.title_label: QLabel | None = None
        self.value_label: QLabel | None = None
        self.subtitle_label: QLabel | None = None
        self.icon_label: QLabel | None = None
        self.trend_label: QLabel | None = None
        self.init_ui(title, value, subtitle)

    def init_ui(self, title, value, subtitle):
        self.setFrameStyle(QFrame.Shape.NoFrame)
        
        # Clean styling without hover effects (no interactive borders)
        self.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 white, stop:1 #fafbfc);
                border: 1px solid #e1e8ed;
                border-radius: 8px;
                margin: 2px;
            }}
            QLabel {{
                border: none;
                background-color: transparent;
            }}
        """)

        # Main layout - horizontal to place number on the right
        main_layout = QHBoxLayout()
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(12, 10, 12, 10)

        # Left side: Icon and title container
        left_layout = QVBoxLayout()
        left_layout.setSpacing(6)

        # Icon
        self.icon_label = QLabel(self._icon)
        self.icon_label.setStyleSheet(f"""
            font-size: 16px;
            color: {self._color};
            background-color: {self._color}20;
            border-radius: 12px;
            padding: 4px;
            min-width: 24px;
            max-width: 24px;
            min-height: 24px;
            max-height: 24px;
        """)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Title
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("""
            color: #495057;
            font-size: 10px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        """)

        # Subtitle (optional)
        if subtitle:
            self.subtitle_label = QLabel(subtitle)
            self.subtitle_label.setStyleSheet("""
                color: #6c757d;
                font-size: 9px;
                font-weight: 400;
                line-height: 1.3;
            """)
            self.subtitle_label.setWordWrap(True)

        left_layout.addWidget(self.icon_label)
        left_layout.addWidget(self.title_label)
        if subtitle:
            left_layout.addWidget(self.subtitle_label)
        left_layout.addStretch()

        # Right side: Value (large number)
        right_layout = QVBoxLayout()
        right_layout.setSpacing(2)
        
        # Trend indicator (optional) at top right
        if self._trend:
            self.trend_label = QLabel(self._trend)
            trend_color = "#28a745" if "↗" in self._trend or "+" in self._trend else "#dc3545"
            self.trend_label.setStyleSheet(f"""
                color: {trend_color};
                font-size: 8px;
                font-weight: 500;
            """)
            self.trend_label.setAlignment(Qt.AlignmentFlag.AlignRight)
            right_layout.addWidget(self.trend_label)

        # Value - large and on the right
        self.value_label = QLabel(str(value))
        self.value_label.setStyleSheet(f"""
            color: #212529;
            font-size: 32px;
            font-weight: 700;
        """)
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        
        right_layout.addStretch()
        right_layout.addWidget(self.value_label)
        right_layout.addStretch()

        # Add left and right to main layout
        main_layout.addLayout(left_layout)
        main_layout.addStretch()
        main_layout.addLayout(right_layout)

        self.setLayout(main_layout)
        self.setFixedHeight(140)
        self.setMinimumWidth(180)
        # Remove maximum width constraint to allow stretching
        # self.setMaximumWidth(200)

    def set_value(self, value, trend=None):
        """Update the card value and optional trend indicator"""
        if self.value_label:
            # Format large numbers with commas
            if isinstance(value, int) and value >= 1000:
                formatted_value = f"{value:,}"
            else:
                formatted_value = str(value)
            self.value_label.setText(formatted_value)
        
        # Update trend if provided
        if trend and self.trend_label:
            self.trend_label.setText(trend)
            trend_color = "#28a745" if "↗" in trend or "+" in trend else "#dc3545"
            self.trend_label.setStyleSheet(f"""
                color: {trend_color};
                font-size: 8px;
                font-weight: 500;
            """)

    def set_color(self, color):
        """Update the card's accent color"""
        self._color = color
        if self.icon_label:
            self.icon_label.setStyleSheet(f"""
                font-size: 16px;
                color: {color};
                background-color: {color}20;
                border-radius: 12px;
                padding: 4px;
                min-width: 24px;
                max-width: 24px;
                min-height: 24px;
                max-height: 24px;
            """)

class DashboardPage(QWidget):
    # Define signals for navigation
    navigate_to_books = pyqtSignal()
    navigate_to_add_book = pyqtSignal()
    navigate_to_reports = pyqtSignal()
    navigate_to_members = pyqtSignal()
    
    def __init__(self, user_role="Admin"):
        super().__init__()
        self.user_role = user_role
        self.controller = DashboardController()
        self.init_ui()
        self.setup_refresh_timer()
        self.refresh_data()
    



    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(25)  # Spacing for better separation
        main_layout.setContentsMargins(35, 35, 35, 35)  # Increased margins for modern look
        
        # Set background color for the entire dashboard
        self.setStyleSheet("""
            QWidget {
                background-color: #F7FAFC;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
        """)
        
        # Header
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Statistics Cards Row
        stats_layout = self.create_statistics_section()
        main_layout.addLayout(stats_layout)
        
        # Content Row - Recent Activity and Collection Breakdown
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        # Recent Activity Section (left side, takes more space)
        recent_activity = self.create_recent_activity_section()
        content_layout.addWidget(recent_activity, 2)
        
        # Category Stats Card (right side)
        self.category_stats = CategoryStatsCard()
        content_layout.addWidget(self.category_stats, 1)
        
        main_layout.addLayout(content_layout)
        
        # Remove stretch to allow better space utilization
        # main_layout.addStretch()
        
        self.setLayout(main_layout)
    
    def create_header(self):
        """Create the dashboard header"""
        header_frame = QFrame()
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(0)
        
        # Left side - Title
        title_container = QVBoxLayout()
        main_title = QLabel("LibTracker")
        main_title.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        main_title.setStyleSheet("color: #2D3748; border: none;")
        title_container.addWidget(main_title)
        
        header_layout.addLayout(title_container)
        header_layout.addStretch()
        
        # Right side - User info (dynamic based on role)
        user_info = QLabel(f"{self.user_role} | Dashboard")
        user_info.setStyleSheet("color: #4A5568; font-weight: bold; background: #EDF2F7; padding: 10px 20px; border-radius: 8px; border: none;")
        header_layout.addWidget(user_info)
        
        header_frame.setLayout(header_layout)
        
        return header_frame
    
    def create_statistics_section(self):
        """Create the statistics cards section with modern design"""
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(25)
        
        # Create modern metric cards with clean design
        self.total_books_card = ModernMetricCard(
            "Total Books", 
            "Inventory",
            0,
            "B",
            ACCENT_NAVY,
            icon_path="icon/book_management.svg"
        )
        
        self.total_members_card = ModernMetricCard(
            "Active Members", 
            "Users",
            0,
            "M",
            ACCENT_TEAL,
            icon_path="icon/customers.svg"
        )
        
        self.active_loans_card = ModernMetricCard(
            "Books Issued", 
            "Loans",
            0,
            "I",
            ACCENT_AMBER,
            icon_path="icon/reports-white.svg"
        )
        
        self.overdue_books_card = ModernMetricCard(
            "Overdue", 
            "Pending",
            0,
            "P",
            ACCENT_ROSE,
            icon_path="icon/overdue-white.svg"
        )
        
        # Add cards to layout
        stats_layout.addWidget(self.total_books_card)
        stats_layout.addWidget(self.total_members_card)
        stats_layout.addWidget(self.active_loans_card)
        stats_layout.addWidget(self.overdue_books_card)
        
        return stats_layout
    
    def create_charts_section(self):
        """Create the charts section with statistical visualizations"""
        group_box = QGroupBox("Library Statistics")
        group_box.setStyleSheet("""
            QGroupBox {
                font-weight: 600;
                font-size: 16px;
                color: #2c3e50;
                border: 2px solid #e9ecef;
                border-radius: 12px;
                margin-top: 12px;
                padding-top: 20px;
                background-color: #ffffff;
                min-height: 350px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 20px;
                padding: 0 10px 0 10px;
                background-color: #ffffff;
                color: #2c3e50;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 30, 20, 20)
        
        # Create tab widget to organize charts
        charts_tabs = QTabWidget()
        charts_tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #e9ecef;
                background-color: white;
                border-radius: 8px;
            }
            QTabBar::tab {
                background-color: #f8f9fa;
                color: #495057;
                border: 1px solid #e9ecef;
                border-bottom: none;
                padding: 8px 16px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }
            QTabBar::tab:selected {
                background-color: white;
                font-weight: bold;
                color: #3498db;
            }
            QTabBar::tab:hover:!selected {
                background-color: #e9ecef;
            }
        """)
        
        # Create charts for different statistics
        
        # Loans by Weekday Chart (Bar Chart)
        weekday_data = self.get_loans_by_weekday() or {
            'Monday': 0, 'Tuesday': 0, 'Wednesday': 0, 
            'Thursday': 0, 'Friday': 0, 'Saturday': 0, 'Sunday': 0
        }
        self.weekday_chart = ChartWidget("Loans by Weekday", "bar", weekday_data)
        
        # Book Acquisitions Chart (Line Chart)
        acquisitions_data = self.get_monthly_acquisition_data() or {
            '2025-05': 5, '2025-06': 8, '2025-07': 12, 
            '2025-08': 7, '2025-09': 15, '2025-10': 10
        }
        
        # Format month labels for display
        formatted_acquisitions = {}
        for month, count in acquisitions_data.items():
            # Convert YYYY-MM to MMM format
            try:
                month_dt = datetime.datetime.strptime(month, '%Y-%m')
                formatted_month = month_dt.strftime('%b')
                formatted_acquisitions[formatted_month] = count
            except:
                formatted_acquisitions[month] = count
                
        self.acquisitions_chart = ChartWidget("Monthly Book Acquisitions", "line", formatted_acquisitions)
        
        # Genre Distribution Chart
        genre_data = self.get_genre_distribution() or {
            'Fiction': 25, 'Non-Fiction': 18, 'Science': 12, 
            'History': 15, 'Biography': 8, 'Other': 22
        }
        self.genre_chart = ChartWidget("Books by Genre", "pie", genre_data)
        
        # Add charts to tabs
        charts_tabs.addTab(self.weekday_chart, "Loans")
        charts_tabs.addTab(self.acquisitions_chart, "Acquisitions")
        charts_tabs.addTab(self.genre_chart, "Genres")
        
        layout.addWidget(charts_tabs)
        
        # Add navigation buttons at the bottom
        nav_layout = QHBoxLayout()
        
        add_book_btn = QPushButton("Add Book")
        add_book_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        view_reports_btn = QPushButton("View Detailed Reports")
        view_reports_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        
        # Connect navigation signals
        try:
            add_book_btn.clicked.connect(lambda: self.navigate_to_add_book.emit())
            view_reports_btn.clicked.connect(lambda: self.navigate_to_reports.emit())
        except AttributeError:
            # Signals not defined, skip connection
            pass
        
        nav_layout.addWidget(add_book_btn)
        nav_layout.addWidget(view_reports_btn)
        
        layout.addLayout(nav_layout)
        
        group_box.setLayout(layout)
        
        return group_box
    
    def create_recent_activity_section(self):
        """Create the recent activity section with modern styling"""
        # Create frame instead of group box for cleaner look
        activity_frame = QFrame()
        activity_frame.setStyleSheet("QFrame { background-color: white; border-radius: 12px; border: none; }")
        
        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 4)
        activity_frame.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(activity_frame)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Add title
        title = QLabel("RECENT ACTIVITY")
        title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        title.setStyleSheet("color: #2D3748; border: none;")
        layout.addWidget(title)
        
        # Add search bar
        self.activity_search = QLineEdit()
        self.activity_search.setPlaceholderText("Search by Item, User, or Status...")
        self.activity_search.setFixedWidth(350)
        self.activity_search.setStyleSheet("padding: 10px; border: 1px solid #E2E8F0; border-radius: 8px; background: #F8FAFC;")
        self.activity_search.textChanged.connect(self.filter_activity_table)
        layout.addWidget(self.activity_search)
        layout.addSpacing(10)
        
        # Create activity table with clean styling
        self.activity_table = QTableWidget()
        self.activity_table.setColumnCount(4)
        self.activity_table.setHorizontalHeaderLabels(["", "ITEM", "USER", "STATUS"])
        self.activity_table.setStyleSheet("""
            QTableWidget {
                border: none;
                gridline-color: #F7FAFC;
                color: #4A5568;
                background-color: white;
                font-size: 12px;
            }
            QHeaderView::section {
                background-color: #F7FAFC;
                padding: 8px;
                border: none;
                font-weight: bold;
                color: #718096;
                text-align: left;
                font-size: 11px;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #EDF2F7;
            }
        """)
        
        # Set table properties
        header = self.activity_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.activity_table.setColumnWidth(0, 50)  # Fixed width for checkbox column
        self.activity_table.verticalHeader().setVisible(False)
        self.activity_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.activity_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.activity_table.setShowGrid(False)
        self.activity_table.setAlternatingRowColors(True)
        
        layout.addWidget(self.activity_table)
        
        # Add action buttons for selected activities
        action_layout = QHBoxLayout()
        action_layout.setSpacing(10)
        
        action_layout.addStretch()
        
        # Refresh button
        refresh_btn = QPushButton("Refresh")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                padding: 6px 16px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        refresh_btn.clicked.connect(self.update_recent_activity)
        action_layout.addWidget(refresh_btn)
        
        layout.addLayout(action_layout)
        
        return activity_frame
    
    def filter_activity_table(self, text):
        """Filters the activity table rows based on the search text."""
        search_query = text.lower()
        for row in range(self.activity_table.rowCount()):
            match_found = False
            # Search in columns 1 (Item), 2 (User), and 3 (Status)
            for col in [1, 2, 3]:
                item = self.activity_table.item(row, col)
                if item and search_query in item.text().lower():
                    match_found = True
                    break
            
            # Hide the row if no match is found, otherwise show it
            self.activity_table.setRowHidden(row, not match_found)
    
    def select_all_activities(self):
        """Select all checkboxes in the activity table"""
        for row in range(self.activity_table.rowCount()):
            if not self.activity_table.isRowHidden(row):
                checkbox = self.activity_table.cellWidget(row, 0)
                if checkbox and isinstance(checkbox, QCheckBox):
                    checkbox.setChecked(True)
    
    def deselect_all_activities(self):
        """Deselect all checkboxes in the activity table"""
        for row in range(self.activity_table.rowCount()):
            checkbox = self.activity_table.cellWidget(row, 0)
            if checkbox and isinstance(checkbox, QCheckBox):
                checkbox.setChecked(False)
    
    def view_selected_activity_details(self):
        """Show details of selected activities"""
        selected_activities = []
        for row in range(self.activity_table.rowCount()):
            checkbox = self.activity_table.cellWidget(row, 0)
            if checkbox and isinstance(checkbox, QCheckBox) and checkbox.isChecked():
                item = self.activity_table.item(row, 1).text() if self.activity_table.item(row, 1) else "N/A"
                user = self.activity_table.item(row, 2).text() if self.activity_table.item(row, 2) else "N/A"
                status = self.activity_table.item(row, 3).text() if self.activity_table.item(row, 3) else "N/A"
                selected_activities.append(f"• {item}\n  User: {user} | Status: {status}")
        
        if not selected_activities:
            QMessageBox.information(self, "No Selection", "Please select at least one activity to view details.")
            return
        
        # Create details dialog
        dialog = QDialog(self)
        dialog.setWindowTitle("Activity Details")
        dialog.setMinimumWidth(500)
        dialog.setMinimumHeight(400)
        
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel(f"Selected Activities ({len(selected_activities)})")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1e293b; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # Activity details
        details_text = QTextEdit()
        details_text.setReadOnly(True)
        details_text.setPlainText("\n\n".join(selected_activities))
        details_text.setStyleSheet("""
            QTextEdit {
                background-color: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 10px;
                font-size: 13px;
            }
        """)
        layout.addWidget(details_text)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.setFixedHeight(35)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec()
    
    def setup_refresh_timer(self):
        """Setup automatic data refresh"""
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_data)
        self.refresh_timer.start(30000)  # Refresh every 30 seconds
    
    def refresh_data(self):
        """Refresh all dashboard data"""
        try:
            self.update_statistics()
            self.update_recent_activity()
            self.update_category_stats()
        except Exception as e:
            print(f"Dashboard refresh error: {e}")
            # Still try to update with error states
            try:
                self.update_statistics()
                self.update_recent_activity()
                self.update_category_stats()
            except:
                pass
    
    def update_statistics(self):
        """Update the statistics cards with database data"""
        if True:  # controller handles connection
            try:
                # Get real data from database
                total_books = self.get_total_books_count()
                active_loans = self.get_active_loans_count()
                total_members = self.get_total_members_count()
                overdue_books = self.get_overdue_books_count()
                
                # Get trend data (compared to last week)
                books_trend = self.get_books_trend()
                loans_trend = self.get_loans_trend()
                members_trend = self.get_members_trend()
                overdue_trend = self.get_overdue_trend()
                
            except Exception as e:
                print(f"Database query error: {e}")
                # If database fails, show zero values
                total_books, active_loans, total_members, overdue_books = 0, 0, 0, 0
                books_trend, loans_trend, members_trend, overdue_trend = "", "", "", ""
        else:
            # No database connection, show zero values
            total_books, active_loans, total_members, overdue_books = 0, 0, 0, 0
            books_trend, loans_trend, members_trend, overdue_trend = "", "", "", ""
        
        # Update the cards with trend information
        self.total_books_card.set_value(total_books, books_trend)
        self.active_loans_card.set_value(active_loans, loans_trend)
        self.total_members_card.set_value(total_members, members_trend)
        self.overdue_books_card.set_value(overdue_books, overdue_trend)
    

    
    def get_total_books_count(self):
        return self.controller.get_total_books_count()

    def get_active_loans_count(self):
        return self.controller.get_active_loans_count()

    def get_total_members_count(self):
        return self.controller.get_total_members_count()

    def get_overdue_books_count(self):
        return self.controller.get_overdue_books_count()

    def get_books_trend(self):
        return self.controller.get_books_trend()

    def get_loans_trend(self):
        return self.controller.get_loans_trend()

    def get_members_trend(self):
        return self.controller.get_members_trend()

    def get_overdue_trend(self):
        return self.controller.get_overdue_trend()

    def update_recent_activity(self):
        """Update the recent activity table"""
        if True:  # controller handles connection
            activities = self.get_recent_activities_from_db()
        else:
            activities = [
                ("No Data", "--", "Disconnected"),
                ("Database", "--", "Error"),
                ("Connection", "--", "Required")
            ]
        
        # Update table - columns are "", ITEM, USER, STATUS
        self.activity_table.setRowCount(len(activities))
        for i, (item, user, status) in enumerate(activities):
            self.activity_table.setRowHeight(i, 50)
            
            # Add checkbox in first column
            check = QCheckBox()
            check.setStyleSheet("margin-left: 12px; border: none; background: transparent;")
            self.activity_table.setCellWidget(i, 0, check)
            
            # Add data in remaining columns
            self.activity_table.setItem(i, 1, QTableWidgetItem(item))
            self.activity_table.setItem(i, 2, QTableWidgetItem(user))
            self.activity_table.setItem(i, 3, QTableWidgetItem(status))
    
    def get_recent_activities_from_db(self):
        rows = self.controller.get_recent_activities()
        if not rows:
            return [("No Recent Activity","System","Ready"),("Waiting for transactions","LibTracker","Idle")]
        activities = []
        for row in rows:
            item = str(row.get("item","Unknown Activity"))
            user = str(row.get("user","Unknown User"))
            status = str(row.get("status","Pending"))
            if len(item) > 50: item = item[:47] + "..."
            if len(user) > 30: user = user[:27] + "..."
            activities.append((item, user, status))
        return activities


    def get_current_alerts(self):
        alerts = []
        try:
            alerts = self.controller.get_alert_data()
        except Exception as e:
            alerts.append(("!", f"Database error: {str(e)[:50]}..."))
        return alerts

    def get_dashboard_summary(self):
        return {
            'total_books': self.get_total_books_count(),
            'active_loans': self.get_active_loans_count(),
            'total_members': self.get_total_members_count(),
            'overdue_books': self.get_overdue_books_count(),
        }

    def get_loans_by_weekday(self):
        return self.controller.get_loans_by_weekday()

    def get_monthly_acquisition_data(self):
        return self.controller.get_monthly_acquisition_data()

    def get_genre_distribution(self):
        return self.controller.get_genre_distribution()

    def update_charts(self):
        """Update all chart data with fresh data from the database"""
        try:
            # Update loans by weekday chart
            weekday_data = self.get_loans_by_weekday()
            if weekday_data:
                self.weekday_chart.update_data(weekday_data)
            
            # Update monthly acquisitions chart
            acquisitions_data = self.get_monthly_acquisition_data()
            if acquisitions_data:
                # Format month labels for display
                formatted_acquisitions = {}
                for month, count in acquisitions_data.items():
                    try:
                        month_dt = datetime.datetime.strptime(month, '%Y-%m')
                        formatted_month = month_dt.strftime('%b')
                        formatted_acquisitions[formatted_month] = count
                    except:
                        formatted_acquisitions[month] = count
                
                self.acquisitions_chart.update_data(formatted_acquisitions)
            
            # Update genre distribution chart
            genre_data = self.get_genre_distribution()
            if genre_data:
                self.genre_chart.update_data(genre_data)
                
        except Exception as e:
            print(f"Error updating charts: {e}")
    
    def get_loans_by_weekday(self):
        return self.controller.get_loans_by_weekday()

    def get_monthly_acquisition_data(self):
        return self.controller.get_monthly_acquisition_data()

    def get_genre_distribution(self):
        return self.controller.get_genre_distribution()

    def update_category_stats(self):
        try:
            data = self.controller.get_category_stats_data()
            if data:
                self.category_stats.update_categories(data)
        except Exception as e:
            print(f"Error updating category stats: {e}")

    def closeEvent(self, event):
        """Clean up when dashboard is closed"""
        try:
            if hasattr(self, 'refresh_timer'):
                self.refresh_timer.stop()
        except:
            pass
        event.accept()