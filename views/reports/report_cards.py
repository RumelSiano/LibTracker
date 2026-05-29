"""Themed statistic cards for Reports page — matches dashboard ModernMetricCard style."""

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy, QGraphicsDropShadowEffect
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor

from config.ui_theme import TEXT, TEXT_MUTED, APP_FONT_FAMILY


class StatCard(QFrame):
    """Modern metric card with drop shadow, matching dashboard card design.

    Usage:  card = StatCard("Book Titles", 12, "📚", "#0D9488")
            card.update_data(15)
    """

    def __init__(self, title, value, icon="■", color="#0D9488"):
        super().__init__()
        self.color = color
        self.icon_char = icon
        self.value_label = None
        self._init_ui(title, value)

    def _init_ui(self, title, value):
        self.setFixedHeight(120)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setStyleSheet(
            """
            QFrame {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            """
        )

        # ── Drop shadow ──
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 14, 20, 14)
        layout.setSpacing(6)

        # ── Header row: uppercase title + colored icon box ──
        header = QHBoxLayout()

        title_lbl = QLabel(title.upper())
        title_lbl.setFont(QFont(APP_FONT_FAMILY, 10, QFont.Weight.Bold))
        title_lbl.setStyleSheet(f"color: {TEXT_MUTED}; border: none;")
        header.addWidget(title_lbl)
        header.addStretch()

        # Icon in tinted rounded box
        icon_box = QFrame()
        icon_box.setFixedSize(32, 32)
        icon_box.setStyleSheet(
            f"background-color: {self.color}20; border-radius: 8px; border: none;"
        )
        icon_box_lay = QHBoxLayout(icon_box)
        icon_box_lay.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel(self.icon_char)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setFont(QFont(APP_FONT_FAMILY, 14, QFont.Weight.Bold))
        icon_lbl.setStyleSheet(f"color: {self.color}; border: none;")
        icon_box_lay.addWidget(icon_lbl)
        header.addWidget(icon_box)

        layout.addLayout(header)

        # ── Value ──
        self.value_label = QLabel(str(value))
        self.value_label.setFont(QFont(APP_FONT_FAMILY, 26, QFont.Weight.Bold))
        self.value_label.setStyleSheet(f"color: {TEXT}; border: none;")
        layout.addWidget(self.value_label)

        layout.addStretch()

    def update_data(self, new_value, new_title=None):
        """Update the displayed value."""
        self.value_label.setText(str(new_value) if new_value is not None else "0")
