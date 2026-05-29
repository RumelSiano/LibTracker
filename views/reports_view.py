"""
LibTracker Reports — remade with Overview, Circulation, Audit, and Inventory tabs.
"""

from datetime import datetime, date, timedelta
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QTabWidget,
    QTableWidget, QTableWidgetItem, QAbstractItemView, QPushButton, QFrame,
    QMessageBox, QFileDialog, QDateEdit, QLineEdit, QComboBox, QScrollArea,
    QHeaderView, QSizePolicy, 
)
from PyQt6.QtCore import Qt, QDate, QTimer
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog

from controllers.report_controller import ReportController
from views.reports.report_cards import StatCard
from chart_widget import ChartWidget
from config.ui_theme import (
    PRIMARY, SECONDARY, ACCENT_NAVY, ACCENT_TEAL, ACCENT_AMBER, ACCENT_ROSE,
    TEXT_MUTED, APP_FONT_FAMILY,
)


def _chart_frame(widget):
    frame = QFrame()
    frame.setStyleSheet(
        "QFrame { background: white; border: 1px solid #E2E8F0; border-radius: 10px; }"
    )
    lay = QVBoxLayout(frame)
    lay.setContentsMargins(8, 8, 8, 8)
    lay.addWidget(widget)
    return frame


def _table_card(title, table, count_text="0 items"):
    """Wrap a table in a styled card with a header row showing title and row count.

    Returns (frame, count_label) so the caller can update the count later.
    """
    frame = QFrame()
    frame.setStyleSheet(
        "QFrame#tableCard { background: white; border: 1px solid #E2E8F0; border-radius: 10px; }"
    )
    frame.setObjectName("tableCard")
    lay = QVBoxLayout(frame)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)

    # ── Header row ──
    header = QFrame()
    header.setStyleSheet("QFrame { border: none; background: transparent; }")
    header_lay = QHBoxLayout(header)
    header_lay.setContentsMargins(16, 12, 16, 10)

    title_lbl = QLabel(title)
    title_lbl.setFont(QFont(APP_FONT_FAMILY, 12, QFont.Weight.Bold))
    title_lbl.setStyleSheet(f"color: {SECONDARY}; border: none; background: transparent;")
    header_lay.addWidget(title_lbl)
    header_lay.addStretch()

    count_lbl = QLabel(count_text)
    count_lbl.setFont(QFont(APP_FONT_FAMILY, 10))
    count_lbl.setStyleSheet(
        f"color: {TEXT_MUTED}; border: none; background: transparent; padding: 2px 8px;"
    )
    header_lay.addWidget(count_lbl)

    lay.addWidget(header)

    # ── Separator ──
    sep = QFrame()
    sep.setFrameShape(QFrame.Shape.HLine)
    sep.setStyleSheet(
        "QFrame { color: #E2E8F0; background: transparent; border: none; max-height: 1px; }"
    )
    lay.addWidget(sep)

    # ── Table override: remove border-radius from global stylesheet ──
    table.setStyleSheet(
        "QTableWidget { border: none; border-radius: 0px; }"
        "QHeaderView::section { border-bottom: 1px solid #E2E8F0; }"
    )
    lay.addWidget(table)

    return frame, count_lbl


def _fill_table(table, rows, keys=None):
    """Fill table rows without resetting headers or column count."""
    table.setSortingEnabled(False)
    table.setRowCount(len(rows))
    for r, row in enumerate(rows):
        if isinstance(row, dict):
            klist = keys or list(row.keys())
            for c, key in enumerate(klist):
                val = row.get(key, "")
                table.setItem(r, c, QTableWidgetItem(str(val) if val is not None else ""))
        else:
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(str(val) if val is not None else ""))
    table.setSortingEnabled(True)


class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        try:
            print("ReportsPage: init controller...")
            self.controller = ReportController()
            print("ReportsPage: controller OK")
            # NOTE: date range state is read directly from the QDateEdit widgets
            # (self.circ_start, self.circ_end, self.audit_start, self.audit_end)
            # that are created in _build_circulation_tab / _build_audit_tab.
            # Do NOT add shadow attributes (_circ_start etc.) here — they caused
            # AttributeError crashes when the widget names changed.
            print("ReportsPage: building UI...")
            self._build_ui()
            print("ReportsPage: UI OK, scheduling refresh...")
            QTimer.singleShot(100, self.refresh_all)
            print("ReportsPage: __init__ complete")
        except Exception as e:
            print(f"ReportsPage __init__ FAILED: {e}")
            import traceback
            traceback.print_exc()
            layout = QVBoxLayout(self)
            err = QLabel(f"Reports page failed to load:\n{e}")
            err.setWordWrap(True)
            err.setStyleSheet("color: red; font-size: 14px; padding: 20px;")
            layout.addWidget(err)

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh_all()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        header = QHBoxLayout()
        title = QLabel("Library Reports")
        title.setFont(QFont(APP_FONT_FAMILY, 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {SECONDARY};")
        header.addWidget(title)
        header.addStretch()
        self.last_updated = QLabel("")
        self.last_updated.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 11px;")
        header.addWidget(self.last_updated)
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_all)
        header.addWidget(refresh_btn)
        export_pdf_btn = QPushButton("Export PDF")
        export_pdf_btn.clicked.connect(self._export_full_report_pdf)
        header.addWidget(export_pdf_btn)
        root.addLayout(header)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_overview_tab(), "Overview")
        self.tabs.addTab(self._build_circulation_tab(), "Circulation & Loans")
        self.tabs.addTab(self._build_audit_tab(), "Audit & Security")
        self.tabs.addTab(self._build_inventory_tab(), "Inventory & Integrity")
        root.addWidget(self.tabs)

    def _build_overview_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)

        cards = QHBoxLayout()
        self.ov_books = StatCard("Book titles", 0, "B", ACCENT_NAVY)
        self.ov_copies = StatCard("Total copies", 0, "C", ACCENT_TEAL)
        self.ov_members = StatCard("Members", 0, "M", PRIMARY)
        self.ov_loans = StatCard("Active loans", 0, "L", ACCENT_AMBER)
        self.ov_overdue = StatCard("Overdue", 0, "!", ACCENT_ROSE)
        for c in (self.ov_books, self.ov_copies, self.ov_members, self.ov_loans, self.ov_overdue):
            cards.addWidget(c)
        lay.addLayout(cards)

        grid = QGridLayout()
        self.chart_category = ChartWidget("Books by category", "pie", {})
        self.chart_status = ChartWidget("Loan status", "pie", {})
        self.chart_avail = ChartWidget("Copy availability", "bar", {})
        self.chart_trend = ChartWidget("Borrowing trend (30 days)", "line", {})
        grid.addWidget(_chart_frame(self.chart_category), 0, 0)
        grid.addWidget(_chart_frame(self.chart_status), 0, 1)
        grid.addWidget(_chart_frame(self.chart_avail), 1, 0)
        grid.addWidget(_chart_frame(self.chart_trend), 1, 1)
        lay.addLayout(grid)
        return w

    def _build_circulation_tab(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        w = QWidget()
        lay = QVBoxLayout(w)

        filt = QHBoxLayout()
        filt.addWidget(QLabel("From:"))
        self.circ_start = QDateEdit()
        self.circ_start.setCalendarPopup(True)
        self.circ_start.setDate(QDate.currentDate().addDays(-30))
        filt.addWidget(self.circ_start)
        filt.addWidget(QLabel("To:"))
        self.circ_end = QDateEdit()
        self.circ_end.setCalendarPopup(True)
        self.circ_end.setDate(QDate.currentDate())
        filt.addWidget(self.circ_end)
        for days, label in ((0, "Today"), (7, "7 days"), (30, "30 days"), (365, "Year")):
            b = QPushButton(label)
            b.setProperty("class", "secondary")
            b.clicked.connect(lambda _, d=days: self._set_circ_range(d))
            filt.addWidget(b)
        apply_btn = QPushButton("Apply")
        apply_btn.clicked.connect(self._refresh_circulation)
        filt.addWidget(apply_btn)
        lay.addLayout(filt)

        eff = QHBoxLayout()
        self.circ_on_time = StatCard("On-time returns", 0, "✓", ACCENT_TEAL)
        self.circ_late = StatCard("Late returns", 0, "!", ACCENT_AMBER)
        self.circ_open = StatCard("Still borrowed", 0, "○", ACCENT_NAVY)
        self.circ_overdue_n = StatCard("Overdue items", 0, "⚠", ACCENT_ROSE)
        for c in (self.circ_on_time, self.circ_late, self.circ_open, self.circ_overdue_n):
            eff.addWidget(c)
        lay.addLayout(eff)

        charts = QHBoxLayout()
        self.circ_chart_trend = ChartWidget("Borrowing volume", "line", {})
        self.circ_chart_eff = ChartWidget("Return efficiency", "pie", {})
        self.circ_chart_cat = ChartWidget("Borrows by category", "bar", {})
        self.circ_chart_top = ChartWidget("Top books", "bar", {})
        charts.addWidget(_chart_frame(self.circ_chart_trend), 1)
        charts.addWidget(_chart_frame(self.circ_chart_eff), 1)
        lay.addLayout(charts)
        charts2 = QHBoxLayout()
        charts2.addWidget(_chart_frame(self.circ_chart_cat), 1)
        charts2.addWidget(_chart_frame(self.circ_chart_top), 1)
        lay.addLayout(charts2)

        self.circ_table = self._new_table(
            ["Borrow date", "Book", "Member", "Member ID", "Due", "Returned", "Status"]
        )
        card, self.circ_count = _table_card("Borrowing activity", self.circ_table)
        lay.addWidget(card)

        self.overdue_table = self._new_table(
            ["Book", "Member", "Email", "Phone", "Due date", "Days overdue", "Status"]
        )
        card, self.overdue_count = _table_card("Overdue books registry", self.overdue_table)
        lay.addWidget(card)

        scroll.setWidget(w)
        return scroll

    def _build_audit_tab(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        w = QWidget()
        lay = QVBoxLayout(w)
        filt = QHBoxLayout()
        filt.addWidget(QLabel("From:"))
        self.audit_start = QDateEdit()
        self.audit_start.setCalendarPopup(True)
        self.audit_start.setDate(QDate.currentDate().addDays(-30))
        filt.addWidget(self.audit_start)
        filt.addWidget(QLabel("To:"))
        self.audit_end = QDateEdit()
        self.audit_end.setCalendarPopup(True)
        self.audit_end.setDate(QDate.currentDate())
        filt.addWidget(self.audit_end)
        apply_btn = QPushButton("Apply")
        apply_btn.clicked.connect(self._refresh_audit)
        filt.addWidget(apply_btn)
        lay.addLayout(filt)

        self.audit_chart = ChartWidget("Actions by type", "bar", {})
        lay.addWidget(_chart_frame(self.audit_chart))

        self.staff_table = self._new_table(["Timestamp", "Actor", "Action", "Details"])
        card, self.staff_count = _table_card("Staff / structural activity", self.staff_table)
        lay.addWidget(card)

        self.circ_audit_table = self._new_table(["Timestamp", "Actor", "Action", "Details"])
        card, self.circ_audit_count = _table_card("Circulation audit (borrow / return)", self.circ_audit_table)
        lay.addWidget(card)

        self.auth_table = self._new_table(["Timestamp", "Actor", "Action", "Details"])
        card, self.auth_count = _table_card("Authentication sessions", self.auth_table)
        lay.addWidget(card)

        scroll.setWidget(w)
        return scroll

    def _build_inventory_tab(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        w = QWidget()
        lay = QVBoxLayout(w)

        charts = QHBoxLayout()
        self.inv_chart_purpose = ChartWidget("Borrow vs Reference", "pie", {})
        self.inv_chart_stock = ChartWidget("Available vs on loan", "bar", {})
        charts.addWidget(_chart_frame(self.inv_chart_purpose), 1)
        charts.addWidget(_chart_frame(self.inv_chart_stock), 1)
        lay.addLayout(charts)

        self.inv_table = self._new_table(
            ["Title", "Author", "Category", "Copies", "Available", "On loan", "Purpose"]
        )
        card, self.inv_count = _table_card("Physical stock & availability", self.inv_table)
        lay.addWidget(card)

        self.backup_table = self._new_table(["Table", "Configured", "Row count"])
        card, self.backup_count = _table_card("Database backup status", self.backup_table)
        lay.addWidget(card)

        scroll.setWidget(w)
        return scroll

    @staticmethod
    def _new_table(headers):
        t = QTableWidget()
        t.setColumnCount(len(headers))
        t.setHorizontalHeaderLabels(headers)
        t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        t.setAlternatingRowColors(True)
        t.horizontalHeader().setStretchLastSection(True)
        return t

    def _date_str(self, qdate):
        return qdate.toString("yyyy-MM-dd")

    def _set_circ_range(self, days):
        end = QDate.currentDate()
        if days == 0:
            start = end
        else:
            start = end.addDays(-days)
        self.circ_start.setDate(start)
        self.circ_end.setDate(end)
        self._refresh_circulation()

    def refresh_all(self):
        self.last_updated.setText(f"Last updated: {datetime.now().strftime('%I:%M %p')}")
        self._refresh_overview()
        self._refresh_circulation()
        self._refresh_audit()
        self._refresh_inventory()

    def _refresh_overview(self):
        kpis = self.controller.get_overview_kpis()
        self.ov_books.update_data(kpis.get("total_books", 0))
        self.ov_copies.update_data(kpis.get("total_copies", 0))
        self.ov_members.update_data(kpis.get("total_members", 0))
        self.ov_loans.update_data(kpis.get("active_loans", 0))
        self.ov_overdue.update_data(kpis.get("overdue_count", 0))

        charts = self.controller.get_overview_charts()
        self.chart_category.update_data(charts.get("category", {}))
        self.chart_status.update_data(charts.get("status", {}))
        self.chart_avail.update_data(charts.get("availability", {}))
        self.chart_trend.update_data(charts.get("trend", {}))

    def _refresh_circulation(self):
        start = self._date_str(self.circ_start.date())
        end = self._date_str(self.circ_end.date())
        data = self.controller.get_circulation_data(start, end)

        eff = data.get("efficiency", {})
        self.circ_on_time.update_data(eff.get("On time", 0))
        self.circ_late.update_data(eff.get("Late return", 0))
        self.circ_open.update_data(eff.get("Still borrowed", 0))
        overdue = data.get("overdue", [])
        self.circ_overdue_n.update_data(len(overdue))

        self.circ_chart_trend.update_data(data.get("trend", {}))
        self.circ_chart_eff.update_data(eff)
        self.circ_chart_cat.update_data(data.get("by_category", {}))
        self.circ_chart_top.update_data(data.get("top_books", {}))

        activity = data.get("activity", [])
        _fill_table(
            self.circ_table,
            activity,
            ["borrow_date", "book_title", "borrower_name", "member_id", "due_date", "return_date", "status"],
        )
        self.circ_count.setText(f"{len(activity)} items")

        _fill_table(
            self.overdue_table,
            overdue,
            ["book_title", "member_name", "email", "phone", "due_date", "days_overdue", "status"],
        )
        self.overdue_count.setText(f"{len(overdue)} items")
        for r, row in enumerate(overdue):
            days = int(row.get("days_overdue") or 0)
            if days > 0:
                item = self.overdue_table.item(r, 5)
                if item:
                    item.setForeground(QColor(ACCENT_ROSE))

    def _refresh_audit(self):
        start = self._date_str(self.audit_start.date())
        end = self._date_str(self.audit_end.date())
        data = self.controller.get_audit_data(start, end, include_staff=True)

        self.audit_chart.update_data(data.get("action_counts", {}))

        def fill_log(table, rows):
            _fill_table(
                table,
                rows,
                ["timestamp", "actor_name", "action_type", "details"],
            )

        fill_log(self.staff_table, data.get("staff", []))
        self.staff_count.setText(f"{len(data.get('staff', []))} items")
        fill_log(self.circ_audit_table, data.get("circulation", []))
        self.circ_audit_count.setText(f"{len(data.get('circulation', []))} items")
        fill_log(self.auth_table, data.get("auth", []))
        self.auth_count.setText(f"{len(data.get('auth', []))} items")

    def _refresh_inventory(self):
        data = self.controller.get_inventory_data()
        self.inv_chart_purpose.update_data(data.get("purpose", {}))
        self.inv_chart_stock.update_data(data.get("availability", {}))

        stock = data.get("stock", [])
        _fill_table(
            self.inv_table,
            stock,
            ["title", "author", "category", "copies", "available_copies", "on_loan", "purpose"],
        )
        self.inv_count.setText(f"{len(stock)} items")

        backup = data.get("backup", [])
        rows = [
            {
                "table": b.get("table", ""),
                "configured": b.get("configured", "No"),
                "rows": b.get("row_count", 0),
            }
            for b in backup
        ]
        _fill_table(
            self.backup_table,
            rows,
            ["table", "configured", "rows"],
        )
        self.backup_count.setText(f"{len(rows)} items")

    # ──────────────────────────────────────────────────────────────────────────
    # Small HTML helpers
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _status_style(status: str) -> str:
        """Return an inline CSS string for a loan status value so statuses are
        colour-coded in the PDF table without needing CSS class selectors
        (which QTextDocument's fallback renderer does not support).
        """
        mapping = {
            "Borrowed": "color:#D97706;font-weight:bold;",
            "Returned": "color:#0D9488;font-weight:bold;",
            "Overdue":  "color:#DC2626;font-weight:bold;",
        }
        return mapping.get(status, "")

    # ──────────────────────────────────────────────────────────────────────────
    # Chart capture helper
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _chart_to_base64(chart_widget, width=600, height=300):
        """Render a ChartWidget to a base64-encoded PNG for embedding in HTML.

        Uses QWidget.grab() instead of render() — grab() triggers a full
        repaint cycle so the chart content is actually present in the pixmap,
        whereas render() on a widget that hasn't been shown on screen produces
        a blank or partially-painted image.
        """
        import base64
        from PyQt6.QtCore import QSize, QBuffer, QIODevice
        from PyQt6.QtGui import QPixmap

        # Force the widget to a fixed size so the grab is consistent
        original_size = chart_widget.size()
        chart_widget.resize(width, height)
        chart_widget.repaint()

        pixmap = chart_widget.grab()

        # Restore original size
        chart_widget.resize(original_size)

        buffer = QBuffer()
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        pixmap.save(buffer, "PNG")
        buffer.close()
        encoded = base64.b64encode(bytes(buffer.data())).decode("utf-8")
        return f"data:image/png;base64,{encoded}"

    # ──────────────────────────────────────────────────────────────────────────
    # HTML generation
    # ──────────────────────────────────────────────────────────────────────────

    def _generate_report_html(self):
        """Generate a complete, fully-styled HTML report with embedded chart
        images and all data across all four tabs.

        Fixes applied vs. the original version:
          • Problem 1 — CSS is fully preserved; rendering is delegated to
            QWebEngineView (in _export_full_report_pdf) which supports all
            modern CSS, unlike QTextDocument which silently stripped styles.
          • Problem 2 — Each ChartWidget is rasterised to a base64 PNG and
            embedded as <img> so charts actually appear in the PDF.
          • Problem 3 — Reads date range from the actual QDateEdit widgets
            (self.circ_start etc.) directly; no dead shadow attributes.
          • Problem 4 — Category Distribution now shows BOTH title count AND
            total copy count in separate columns so numbers are unambiguous.
          • Problem 5 — actor_name falls back to actor_id when the controller
            returns a raw ID, and a note is added so it's obvious in the report.
        """
        now = datetime.now().strftime("%B %d, %Y at %I:%M %p")

        # ── Fetch all data (Problem 3 fix: read directly from the widgets) ────
        kpis = self.controller.get_overview_kpis()
        overview = self.controller.get_overview_charts()

        circ_start = self._date_str(self.circ_start.date())   # reads QDateEdit
        circ_end   = self._date_str(self.circ_end.date())
        circ       = self.controller.get_circulation_data(circ_start, circ_end)

        audit_start = self._date_str(self.audit_start.date()) # reads QDateEdit
        audit_end   = self._date_str(self.audit_end.date())
        audit       = self.controller.get_audit_data(audit_start, audit_end,
                                                     include_staff=True)
        inv = self.controller.get_inventory_data()

        # ── Capture chart images (Problem 2 fix) ──────────────────────────────
        img_cat       = self._chart_to_base64(self.chart_category)
        img_status    = self._chart_to_base64(self.chart_status)
        img_avail     = self._chart_to_base64(self.chart_avail)
        img_trend     = self._chart_to_base64(self.chart_trend)
        img_circ_trend= self._chart_to_base64(self.circ_chart_trend)
        img_circ_eff  = self._chart_to_base64(self.circ_chart_eff)
        img_circ_cat  = self._chart_to_base64(self.circ_chart_cat)
        img_circ_top  = self._chart_to_base64(self.circ_chart_top)
        img_audit     = self._chart_to_base64(self.audit_chart)
        img_inv_purp  = self._chart_to_base64(self.inv_chart_purpose)
        img_inv_stock = self._chart_to_base64(self.inv_chart_stock)

        # ── HTML helpers ──────────────────────────────────────────────────────
        def _esc(val):
            """HTML-escape a value so special chars don't break the table."""
            return str(val if val is not None else "").replace(
                "&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

        def _td(val, extra_style=""):
            style = f' style="{extra_style}"' if extra_style else ""
            return f"<td{style}>{_esc(val)}</td>"

        def _th(val):
            return f"<th>{_esc(val)}</th>"

        def _img_row(src_left, label_left, src_right, label_right):
            """Two charts side by side using flexbox — works in WebEngine.
            Each image is full-width within its 49% column so neither gets clipped.
            """
            return (
                f'<div style="display:flex;gap:8px;margin-bottom:16px;">'
                f'<div style="flex:1;min-width:0;">'
                f'<p style="margin:0 0 4px 0;font-weight:bold;color:#475569;'
                f'font-size:10px;">{label_left}</p>'
                f'<img src="{src_left}" style="width:100%;display:block;'
                f'border-radius:6px;border:1px solid #E2E8F0;"></div>'
                f'<div style="flex:1;min-width:0;">'
                f'<p style="margin:0 0 4px 0;font-weight:bold;color:#475569;'
                f'font-size:10px;">{label_right}</p>'
                f'<img src="{src_right}" style="width:100%;display:block;'
                f'border-radius:6px;border:1px solid #E2E8F0;"></div>'
                f'</div>'
            )

        # ── Section 1: Overview KPIs ──────────────────────────────────────────
        overview_rows = "".join(
            f"<tr>{_th(k)}{_td(v)}</tr>"
            for k, v in [
                ("Total book titles",  kpis.get("total_books", 0)),
                ("Total copies",       kpis.get("total_copies", 0)),
                ("Available copies",   kpis.get("available_copies", 0)),
                ("On loan",            kpis.get("on_loan_copies", 0)),
                ("Total members",      kpis.get("total_members", 0)),
                ("Active members",     kpis.get("active_members", 0)),
                ("Active loans",       kpis.get("active_loans", 0)),
                ("Overdue items",      kpis.get("overdue_count", 0)),
            ]
        )

        # Problem 4 fix: show BOTH title count AND copy count per category so
        # the two numbers (6 Fiction titles vs 614 Fiction copies) are distinct.
        raw_cat = overview.get("category", {})
        # raw_cat may be {category: title_count} — also pull copy counts from inv
        copy_by_cat = {}
        for s in inv.get("stock", []):
            c = s.get("category", "Unknown")
            copy_by_cat[c] = copy_by_cat.get(c, 0) + s.get("copies", 0)

        cat_rows = "".join(
            f"<tr>{_td(cat)}{_td(cnt)}{_td(copy_by_cat.get(cat, '—'))}</tr>"
            for cat, cnt in raw_cat.items()
        )

        # ── Section 2: Circulation ────────────────────────────────────────────
        eff = circ.get("efficiency", {})
        eff_rows = "".join(f"<tr>{_td(k)}{_td(v)}</tr>" for k, v in eff.items())

        top = circ.get("top_books", {})
        top_rows = "".join(
            f"<tr>{_td(t)}{_td(c)}</tr>"
            for t, c in sorted(top.items(), key=lambda x: x[1], reverse=True)[:10]
        )

        activity = circ.get("activity", [])[:50]
        act_rows = "".join(
            f"<tr>"
            f"{_td(a.get('borrow_date',''))}"
            f"{_td(a.get('book_title',''))}"
            f"{_td(a.get('borrower_name',''))}"
            f"{_td(a.get('member_id',''))}"
            f"{_td(a.get('due_date',''))}"
            f"{_td(a.get('return_date','') or '—')}"
            f"{_td(a.get('status',''), self._status_style(a.get('status','')))}"
            f"</tr>"
            for a in activity
        )

        overdue = circ.get("overdue", [])
        ovd_rows = "".join(
            f"<tr>"
            f"{_td(o.get('book_title',''))}"
            f"{_td(o.get('member_name',''))}"
            f"{_td(o.get('email',''))}"
            f"{_td(o.get('phone',''))}"
            f"{_td(o.get('due_date',''))}"
            f"{_td(o.get('days_overdue',''), 'color:#DC2626;font-weight:bold;')}"
            f"{_td(o.get('status',''), 'color:#DC2626;font-weight:bold;')}"
            f"</tr>"
            for o in overdue
        )

        # ── Section 3: Audit ──────────────────────────────────────────────────
        # Problem 5 fix: prefer actor_name; fall back to actor_id when the
        # controller returns a raw user ID instead of a resolved display name.
        def _resolve_actor(row):
            name = row.get("actor_name", "").strip()
            # If it looks like a raw ID (e.g. "T003", "M010") and no spaces,
            # label it as the ID explicitly so it's clear in the report.
            if name and (" " not in name) and len(name) <= 8:
                return f"{name} (ID)"
            return name or row.get("actor_id", row.get("user_id", "—"))

        def _audit_rows_html(rows, limit=50):
            return "".join(
                f"<tr>"
                f"{_td(str(r.get('timestamp', ''))[:19])}"
                f"{_td(_resolve_actor(r))}"
                f"{_td(r.get('action_type',''))}"
                f"{_td(r.get('details',''))}"
                f"</tr>"
                for r in rows[:limit]
            )

        staff_rows      = _audit_rows_html(audit.get("staff", []))
        circ_audit_rows = _audit_rows_html(audit.get("circulation", []))
        auth_rows       = _audit_rows_html(audit.get("auth", []))

        action_counts = audit.get("action_counts", {})
        act_count_rows = "".join(
            f"<tr>{_td(act)}{_td(cnt)}</tr>"
            for act, cnt in sorted(
                action_counts.items(), key=lambda x: x[1], reverse=True
            )
        )

        # ── Section 4: Inventory ──────────────────────────────────────────────
        stock = inv.get("stock", [])
        inv_rows = "".join(
            f"<tr>"
            f"{_td(s.get('title',''))}"
            f"{_td(s.get('author',''))}"
            f"{_td(s.get('category',''))}"
            f"{_td(s.get('copies', 0))}"
            f"{_td(s.get('available_copies', 0), 'color:#0D9488;font-weight:bold;')}"
            f"{_td(s.get('on_loan', 0), 'color:#D97706;' if s.get('on_loan',0) else '')}"
            f"{_td(s.get('purpose',''))}"
            f"</tr>"
            for s in stock[:50]
        )

        avail = inv.get("availability", {})
        avail_rows = "".join(f"<tr>{_td(k)}{_td(v)}</tr>" for k, v in avail.items())

        # ── Assemble HTML ─────────────────────────────────────────────────────
        # Problem 1 fix: the CSS here is FULLY supported because _export_full_
        # report_pdf now uses QWebEngineView, not QTextDocument.  Every rule
        # that was silently stripped before (border-collapse, nth-child, colours
        # on th/td, font-family) now renders correctly.
        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>LibTracker Full Report</title>
<style>
  /* ── Base ── */
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Segoe UI', Arial, sans-serif;
    margin: 20px 14px;
    color: #1E293B;
    font-size: 11px;
    line-height: 1.5;
    background: #ffffff;
  }}

  /* ── Header ── */
  .report-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 3px solid #0D9488;
    padding-bottom: 10px;
    margin-bottom: 6px;
  }}
  .report-header h1 {{
    color: #0F172A;
    font-size: 22px;
    font-weight: 700;
  }}
  .report-header .badge {{
    background: #0D9488;
    color: white;
    font-size: 10px;
    padding: 3px 10px;
    border-radius: 12px;
    font-weight: 600;
  }}
  .meta {{
    color: #64748B;
    font-size: 10px;
    margin-bottom: 24px;
    margin-top: 4px;
  }}

  /* ── Section headings ── */
  h2 {{
    color: #1E3A5F;
    font-size: 14px;
    font-weight: 700;
    margin: 28px 0 8px 0;
    padding: 6px 10px;
    background: #F1F5F9;
    border-left: 4px solid #0D9488;
    border-radius: 0 4px 4px 0;
  }}
  h3 {{
    color: #475569;
    font-size: 11px;
    font-weight: 600;
    margin: 16px 0 6px 0;
    padding-bottom: 3px;
    border-bottom: 1px solid #E2E8F0;
  }}

  /* ── Tables ── */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 18px 0;
    font-size: 10px;
  }}
  th {{
    background: #1E3A5F;
    color: white;
    padding: 6px 9px;
    text-align: left;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.3px;
  }}
  td {{
    padding: 5px 8px;
    border-bottom: 1px solid #E2E8F0;
    vertical-align: middle;
    word-break: break-word;
    overflow-wrap: break-word;
  }}
  tr:nth-child(even) td {{ background: #F8FAFC; }}
  tr:hover td {{ background: #EFF6FF; }}

  /* ── KPI table variant ── */
  .kpi-table {{ max-width: 520px; }}
  .kpi-table th {{
    background: #0D9488;
    width: 60%;
  }}
  .kpi-table td {{
    font-weight: 700;
    font-size: 12px;
    color: #1E3A5F;
  }}

  /* ── Category table ── */
  .cat-table th {{ background: #334155; }}

  /* ── Wide tables (7 cols) — tighter font/padding ── */
  .wide-table {{ font-size: 9px; }}
  .wide-table th, .wide-table td {{ padding: 4px 6px; }}

  /* ── Audit/log tables (4 cols) — give Details column room ── */
  .audit-table col.ts  {{ width: 17%; }}
  .audit-table col.actor {{ width: 13%; }}
  .audit-table col.action {{ width: 13%; }}
  .audit-table col.detail {{ width: 57%; }}

  /* ── Section wrapper ── */
  .section {{ margin-bottom: 8px; }}

  /* ── Footer ── */
  .footer {{
    margin-top: 32px;
    padding-top: 10px;
    border-top: 1px solid #CBD5E1;
    text-align: center;
    color: #94A3B8;
    font-size: 9px;
  }}

  /* ── Page break hints for print ── */
  h2 {{ page-break-before: auto; }}
  table {{ page-break-inside: auto; }}
  tr {{ page-break-inside: avoid; }}
</style>
</head>
<body>

<div class="report-header">
  <h1>LibTracker &mdash; Full Detail Report</h1>
  <span class="badge">AUTOMATED</span>
</div>
<p class="meta">Generated: {now}&nbsp;&nbsp;|&nbsp;&nbsp;Circulation period: {circ_start} to {circ_end}</p>

<!-- ═══════════════════ 1. OVERVIEW ═══════════════════ -->
<div class="section">
<h2>1. Overview KPIs</h2>
<table class="kpi-table">
  <tr><th>Metric</th><th>Value</th></tr>
  {overview_rows}
</table>

<h3>Category Distribution
  <span style="font-weight:normal;color:#94A3B8;">
    — Titles = number of distinct book records; Copies = physical stock
  </span>
</h3>
<table class="cat-table">
  <tr><th>Category</th><th>Titles</th><th>Total Copies</th></tr>
  {cat_rows or '<tr><td colspan="3">No data</td></tr>'}
</table>

<h3>Overview Charts</h3>
{_img_row(img_cat,    "Books by Category",
          img_status, "Loan Status")}
{_img_row(img_avail,  "Copy Availability",
          img_trend,  "Borrowing Trend (30 days)")}
</div>

<!-- ═══════════════════ 2. CIRCULATION ═══════════════════ -->
<div class="section">
<h2>2. Circulation &amp; Loans</h2>

<h3>Return Efficiency</h3>
<table class="kpi-table">
  <tr><th>Category</th><th>Count</th></tr>
  {eff_rows or '<tr><td colspan="2">No data</td></tr>'}
</table>

<h3>Top 10 Most Borrowed Books</h3>
<table>
  <tr><th>#</th><th>Book Title</th><th>Borrows</th></tr>
  {''.join(
      f"<tr>{_td(i+1)}{_td(t)}{_td(c)}</tr>"
      for i,(t,c) in enumerate(
          sorted(top.items(), key=lambda x: x[1], reverse=True)[:10]
      )
  ) or '<tr><td colspan="3">No data</td></tr>'}
</table>

<h3>Circulation Charts</h3>
{_img_row(img_circ_trend, "Borrowing Volume",
          img_circ_eff,   "Return Efficiency")}
{_img_row(img_circ_cat,   "Borrows by Category",
          img_circ_top,   "Top Books")}

<h3>Borrowing Activity</h3>
<table class="wide-table" width="100%">
  <tr>
    <th width="11%">Date</th><th width="23%">Book</th><th width="17%">Member</th>
    <th width="10%">Member ID</th><th width="11%">Due</th><th width="11%">Returned</th><th width="10%">Status</th>
  </tr>
  {act_rows or '<tr><td colspan="7">No activity in this period</td></tr>'}
</table>

<h3>Overdue Registry</h3>
<table class="wide-table" width="100%">
  <tr>
    <th width="22%">Book</th><th width="15%">Member</th><th width="22%">Email</th><th width="12%">Phone</th>
    <th width="10%">Due</th><th width="10%">Days Overdue</th><th width="9%">Status</th>
  </tr>
  {ovd_rows or '<tr><td colspan="7">No overdue items</td></tr>'}
</table>
</div>

<!-- ═══════════════════ 3. AUDIT ═══════════════════ -->
<div class="section">
<h2>3. Audit &amp; Security</h2>

<h3>Actions by Type</h3>
<table class="kpi-table">
  <tr><th>Action</th><th>Count</th></tr>
  {act_count_rows or '<tr><td colspan="2">No data</td></tr>'}
</table>

<h3>Audit Chart</h3>
<img src="{img_audit}" style="width:50%;border-radius:6px;
  border:1px solid #E2E8F0;margin-bottom:12px;">

<h3>Staff Activity</h3>
<table class="audit-table" width="100%">
  <tr><th width="17%">Timestamp</th><th width="13%">Actor</th><th width="13%">Action</th><th width="57%">Details</th></tr>
  {staff_rows or '<tr><td colspan="4">No staff activity in this period</td></tr>'}
</table>

<h3>Circulation Audit (Borrow / Return)</h3>
<table class="audit-table" width="100%">
  <tr><th width="17%">Timestamp</th><th width="13%">Actor</th><th width="13%">Action</th><th width="57%">Details</th></tr>
  {circ_audit_rows or '<tr><td colspan="4">No circulation audit in this period</td></tr>'}
</table>

<h3>Authentication Sessions</h3>
<table class="audit-table" width="100%">
  <tr><th width="17%">Timestamp</th><th width="13%">Actor</th><th width="13%">Action</th><th width="57%">Details</th></tr>
  {auth_rows or '<tr><td colspan="4">No auth sessions in this period</td></tr>'}
</table>
</div>

<!-- ═══════════════════ 4. INVENTORY ═══════════════════ -->
<div class="section">
<h2>4. Inventory &amp; Integrity</h2>

<h3>Availability Summary</h3>
<table class="kpi-table">
  <tr><th>Status</th><th>Copies</th></tr>
  {avail_rows or '<tr><td colspan="2">No data</td></tr>'}
</table>

<h3>Inventory Charts</h3>
{_img_row(img_inv_purp,   "Borrow vs Reference",
          img_inv_stock,  "Available vs On Loan")}

<h3>Full Stock Report</h3>
<table class="wide-table" width="100%">
  <tr>
    <th width="22%">Title</th><th width="19%">Author</th><th width="11%">Category</th>
    <th width="8%">Copies</th><th width="9%">Available</th><th width="8%">On Loan</th><th width="10%">Purpose</th>
  </tr>
  {inv_rows or '<tr><td colspan="7">No stock data</td></tr>'}
</table>
</div>

<p class="footer">LibTracker System &mdash; Automated Report &mdash; {now}</p>
</body>
</html>"""
        return html

    # ──────────────────────────────────────────────────────────────────────────
    # Export
    # ──────────────────────────────────────────────────────────────────────────

    def _export_full_report_pdf(self):
        """Export the complete report as a fully styled PDF.

        Problem 1 fix: replaced QTextDocument (which only supports HTML 3.2-
        level CSS and silently drops all modern CSS rules, colours, and table
        styles) with QWebEngineView.page().printToPdf(), which runs a full
        Chromium renderer and therefore honours every CSS rule in the HTML.

        The method is asynchronous — printToPdf accepts a callback that is
        invoked once the PDF bytes are ready, at which point we write the file
        and show the confirmation dialog.
        """
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Full Report PDF",
            f"libtracker_full_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            "PDF Files (*.pdf)",
        )
        if not path:
            return

        try:
            # Qt requires AA_ShareOpenGLContexts to be set before QApplication
            # is created.  Calling it here — immediately before the first
            # QtWebEngineWidgets import — works on many Qt 6.x builds even when
            # QApplication already exists, because the attribute is only checked
            # the first time WebEngine initialises its GL context.
            from PyQt6.QtCore import Qt
            from PyQt6.QtWidgets import QApplication as _QApp
            _QApp.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
        except Exception:
            pass

        try:
            from PyQt6.QtWebEngineWidgets import QWebEngineView
            from PyQt6.QtCore import QMarginsF
            from PyQt6.QtGui import QPageLayout, QPageSize
        except Exception as import_err:
            # Catches both ImportError (not installed) and errors caused by a
            # PyQt6 / PyQt6-WebEngine version mismatch (which also surface as
            # ImportError or RuntimeError at import time).
            detail = str(import_err)
            # Always print the real error so it's visible in the terminal
            print(f"[LibTracker] WebEngine import failed: {detail}")
            import traceback; traceback.print_exc()
            _init_order = ("must be imported" in detail or
                           "QCoreApplication" in detail or
                           "AA_ShareOpenGLContexts" in detail)
            if "No module" in detail or "cannot import" in detail.lower():
                reason = ("PyQt6-WebEngine is not installed.\n\n"
                          "Install it with:\n  pip install PyQt6-WebEngine")
            elif _init_order:
                reason = (
                    "PyQt6-WebEngine requires Qt.AA_ShareOpenGLContexts to be\n"
                    "set BEFORE QApplication is created.\n\n"
                    "Add these lines to main.py, BEFORE app = QApplication(...):\n\n"
                    "    from PyQt6.QtCore import Qt\n"
                    "    from PyQt6.QtWidgets import QApplication\n"
                    "    QApplication.setAttribute(\n"
                    "        Qt.ApplicationAttribute.AA_ShareOpenGLContexts)\n"
                )
            else:
                reason = (f"PyQt6-WebEngine failed to load:\n{detail}\n\n"
                          "This is usually a version mismatch. Try:\n"
                          "  pip install --upgrade PyQt6 PyQt6-WebEngine")
            QMessageBox.warning(
                self,
                "PyQt6-WebEngine unavailable",
                f"{reason}\n\nExporting with basic styling now…",
            )
            self._export_pdf_fallback(path)
            return

        try:
            html = self._generate_report_html()

            # Keep the view alive for the duration of the async print call by
            # storing it on self.  It is cleaned up in the callback.
            self._pdf_export_view = QWebEngineView()
            self._pdf_export_path = path

            def _on_load_finished(ok):
                if not ok:
                    QMessageBox.critical(self, "Export failed",
                                         "WebEngine failed to load the report HTML.")
                    self._pdf_export_view = None
                    return

                page_layout = QPageLayout(
                    QPageSize(QPageSize.PageSizeId.A4),
                    QPageLayout.Orientation.Portrait,
                    QMarginsF(12, 15, 12, 15),   # left, top, right, bottom  (mm)
                )

                def _on_pdf_ready(pdf_bytes):
                    try:
                        with open(self._pdf_export_path, "wb") as fh:
                            fh.write(pdf_bytes)
                        QMessageBox.information(
                            self,
                            "Exported",
                            f"Full report saved to:\n{self._pdf_export_path}",
                        )
                    except Exception as write_err:
                        QMessageBox.critical(self, "Write failed", str(write_err))
                    finally:
                        # Release the hidden view now that we are done.
                        self._pdf_export_view = None

                self._pdf_export_view.page().printToPdf(
                    _on_pdf_ready, page_layout
                )

            self._pdf_export_view.loadFinished.connect(_on_load_finished)
            self._pdf_export_view.setHtml(html)
            # The view must not be shown, but it must be given a reasonable size
            # so charts render at a sensible resolution.
            self._pdf_export_view.resize(1200, 900)

        except Exception as e:
            QMessageBox.critical(self, "Export failed", str(e))

    def _export_pdf_fallback(self, path: str):
        """Fallback PDF export via QTextDocument when PyQt6-WebEngine is absent.
        Styling will be degraded (no background colours, no nth-child), but the
        data will all be present and readable with correct column widths.
        """
        try:
            html = self._generate_report_html()
            from PyQt6.QtGui import QTextDocument, QPageSize, QPageLayout
            from PyQt6.QtCore import QMarginsF, QSizeF
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(path)
            # Explicit A4 + 15 mm margins so the usable width matches the HTML
            printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            printer.setPageMargins(
                QMarginsF(15, 15, 15, 15), QPageLayout.Unit.Millimeter
            )
            document = QTextDocument()
            document.setHtml(html)
            # Tell QTextDocument exactly how wide to flow text so width="X%"
            # attributes on <th> resolve against the real printable area.
            usable = printer.pageLayout().paintRect(QPageLayout.Unit.Point)
            document.setPageSize(QSizeF(usable.width(), usable.height()))
            document.print(printer)
            QMessageBox.information(
                self,
                "Exported (basic styling)",
                f"Report saved to:\n{path}\n\n"
                "Note: fix main.py (see the warning above) to enable\n"
                "fully styled WebEngine export.",
            )
        except Exception as e:
            QMessageBox.critical(self, "Export failed", str(e))