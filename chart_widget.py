"""
Chart widget for LibTracker using PyQt6 Qt Charts.
Supports pie, bar, and line charts with a clean modern look.
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPen, QFont
from PyQt6.QtCharts import (
    QChart, QChartView, QPieSeries, QPieSlice,
    QBarSeries, QBarSet, QBarCategoryAxis,
    QLineSeries, QValueAxis, QCategoryAxis,
)

try:
    from config.ui_theme import (
        PRIMARY, ACCENT_NAVY, ACCENT_TEAL, ACCENT_AMBER, ACCENT_ROSE, TEXT_MUTED,
    )
    CHART_BAR_COLOR = PRIMARY
    CHART_LINE_COLOR = ACCENT_TEAL
    CHART_PIE_COLORS = [
        PRIMARY, ACCENT_NAVY, ACCENT_AMBER, ACCENT_ROSE,
        "#64748B", "#94A3B8", "#0EA5E9", "#8B5CF6",
    ]
except ImportError:
    CHART_BAR_COLOR = "#0D9488"
    CHART_LINE_COLOR = "#0D9488"
    CHART_PIE_COLORS = [
        "#0D9488", "#1E3A5F", "#D97706", "#E11D48",
        "#64748B", "#94A3B8", "#0EA5E9", "#8B5CF6",
    ]


class ChartWidget(QWidget):
    """A widget that displays pie, bar, or line charts using Qt Charts."""

    def __init__(self, title, chart_type, data=None):
        super().__init__()
        self.title = title
        self.chart_type = chart_type.lower()
        self.data = data or {}
        self._chart_view = None
        self._init_ui()

    # ── UI setup ──────────────────────────────────────────────

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._chart_view = QChartView()
        self._chart_view.setRenderHint(self._chart_view.renderHints())
        self._chart_view.setMinimumHeight(180)
        layout.addWidget(self._chart_view)

        self._draw_chart()

    # ── Public API ────────────────────────────────────────────

    def update_data(self, new_data):
        """Replace chart data and redraw."""
        self.data = new_data
        self._draw_chart()

    # ── Dispatch ──────────────────────────────────────────────

    def _draw_chart(self):
        chart = QChart()
        chart.setBackgroundBrush(QColor("#FFFFFF"))
        chart.setPlotAreaBackgroundBrush(QColor("#FFFFFF"))
        chart.setPlotAreaBackgroundVisible(True)
        chart.legend().setVisible(True)
        chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)
        chart.setAnimationOptions(QChart.AnimationOption.SeriesAnimations)

        # Title
        if self.title:
            chart.setTitle(self.title)
            chart.setTitleFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            chart.setTitleBrush(QColor("#334155"))

        # Empty / no-data guard
        if not self.data or sum(self.data.values()) == 0:
            self._chart_view.setChart(chart)
            return

        if self.chart_type == "pie":
            self._draw_pie(chart)
        elif self.chart_type == "bar":
            self._draw_bar(chart)
        elif self.chart_type == "line":
            self._draw_line(chart)

        self._chart_view.setChart(chart)

    # ── Pie chart ─────────────────────────────────────────────

    def _draw_pie(self, chart):
        labels = list(self.data.keys())
        values = list(self.data.values())
        total = sum(values)

        series = QPieSeries()
        series.setHoleSize(0)  # Full pie (set >0 for donut)

        for i, (label, value) in enumerate(zip(labels, values)):
            pct = value / total * 100
            color = CHART_PIE_COLORS[i % len(CHART_PIE_COLORS)]

            slice_ = series.append(f"{label} ({pct:.1f}%)", value)
            slice_.setColor(QColor(color))
            slice_.setLabelVisible(True)
            slice_.setLabelColor(QColor("#334155"))
            slice_.setLabelFont(QFont("Segoe UI", 9))
            slice_.setBorderColor(QColor("#FFFFFF"))
            slice_.setBorderWidth(2)

        chart.addSeries(series)

    # ── Bar chart ─────────────────────────────────────────────

    def _draw_bar(self, chart):
        labels = list(self.data.keys())
        values = list(self.data.values())

        bar_set = QBarSet("")
        bar_set.setColor(QColor(CHART_BAR_COLOR))
        for v in values:
            bar_set.append(v)

        series = QBarSeries()
        series.append(bar_set)
        chart.addSeries(series)

        # Category axis (x)
        axis_x = QBarCategoryAxis()
        axis_x.append(labels)
        axis_x.setLabelsColor(QColor("#64748B"))
        axis_x.setLabelsFont(QFont("Segoe UI", 9))
        axis_x.setGridLineVisible(False)
        chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        # Value axis (y)
        axis_y = QValueAxis()
        axis_y.setLabelsColor(QColor("#64748B"))
        axis_y.setLabelsFont(QFont("Segoe UI", 9))
        axis_y.setGridLineColor(QColor("#E2E8F0"))
        axis_y.setLabelFormat("%d")
        max_val = max(values) if values else 1
        axis_y.setRange(0, max_val * 1.15)
        chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)

    # ── Line chart ────────────────────────────────────────────

    def _draw_line(self, chart):
        labels = list(self.data.keys())
        values = list(self.data.values())
        x = list(range(len(labels)))

        series = QLineSeries()
        series.setPen(QPen(QColor(CHART_LINE_COLOR), 3))
        series.setPointsVisible(True)
        series.setPointLabelsVisible(False)
        for xi, yi in zip(x, values):
            series.append(xi, yi)

        chart.addSeries(series)

        # Category axis (x)
        axis_x = QCategoryAxis()
        axis_x.setLabelsColor(QColor("#64748B"))
        axis_x.setLabelsFont(QFont("Segoe UI", 9))
        axis_x.setGridLineVisible(False)
        axis_x.setRange(-0.5, len(labels) - 0.5)
        for i, label in enumerate(labels):
            axis_x.append(label, i)
        chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        # Value axis (y)
        axis_y = QValueAxis()
        axis_y.setLabelsColor(QColor("#64748B"))
        axis_y.setLabelsFont(QFont("Segoe UI", 9))
        axis_y.setGridLineColor(QColor("#E2E8F0"))
        axis_y.setLabelFormat("%d")
        max_val = max(values) if values else 1
        axis_y.setRange(0, max_val * 1.15)
        chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)