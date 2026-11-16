"""
==============================================================
  CENTRALIZED COMPUTER LAB MONITORING SYSTEM — ADMIN SERVER
  File: server/server_app.py
  Hajee Mohammad Danesh Science and Technology University (HSTU)
==============================================================
"""

import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtCore import QObject, QPointF, QRectF, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from config import DEFAULT_BLOCKED_SITES, SERVER_IP, SERVER_PORT, SERVER_TITLE, VERSION
from server_backend import BrowserBlockerBackend, DatabaseManager, LabServer


# ══════════════════════════════════════════════════════════════
# MODERN CLEAN DESIGN SYSTEM (QSS)
# ══════════════════════════════════════════════════════════════

APP_STYLE = """
QMainWindow, QDialog {
    background-color: #F8FAFC;
    color: #0F172A;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    font-size: 13px;
}

QWidget#CentralCanvas {
    background-color: #F8FAFC;
}

QWidget#PageCanvas {
    background-color: #F8FAFC;
}

QLabel {
    background-color: transparent;
    border: none;
    color: #0F172A;
}

/* ── Top Header Bar ─────────────────────────────────────── */
QFrame#TopBar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
    min-height: 58px;
    max-height: 58px;
}

QLabel#TopBarSection {
    font-size: 15px;
    font-weight: 700;
    color: #0F172A;
}

QLabel#VersionBadge {
    font-size: 11px;
    font-weight: 600;
    color: #475569;
    background-color: #F1F5F9;
    border: 1px solid #E2E8F0;
    border-radius: 5px;
    padding: 2px 8px;
}

QLabel#ClockBadge {
    font-size: 12px;
    font-weight: 500;
    color: #475569;
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 4px 10px;
}

QLabel#OnlinePill {
    font-size: 12px;
    font-weight: 600;
    color: #047857;
    background-color: #ECFDF5;
    border: 1px solid #A7F3D0;
    border-radius: 14px;
    padding: 4px 12px;
}

QFrame#AdminPill {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
}

/* ── Left Sidebar ───────────────────────────────────────── */
QFrame#Sidebar {
    background-color: #0B231D;
    border-right: 1px solid #143A30;
}

QFrame#SidebarBrand {
    background-color: transparent;
    border-bottom: 1px solid #163E34;
}

QLabel#BrandMark {
    background-color: #10B981;
    color: #FFFFFF;
    border-radius: 8px;
    font-size: 15px;
    font-weight: 800;
}

QLabel#SidebarLogo {
    font-size: 14px;
    font-weight: 700;
    color: #FFFFFF;
}

QLabel#SidebarSublogo {
    font-size: 11px;
    font-weight: 500;
    color: #94A3B8;
}

QPushButton#NavBtn {
    color: #CBD5E1;
    background-color: transparent;
    border: none;
    border-radius: 8px;
    padding: 0 14px;
    font-size: 13px;
    font-weight: 500;
    text-align: left;
}

QPushButton#NavBtn:hover {
    background-color: rgba(255, 255, 255, 0.08);
    color: #FFFFFF;
}

QPushButton#NavBtn:checked {
    background-color: #059669;
    color: #FFFFFF;
    font-weight: 600;
}

QPushButton#LogoutBtn {
    background-color: rgba(239, 68, 68, 0.12);
    color: #FCA5A5;
    border: 1px solid rgba(239, 68, 68, 0.30);
    border-radius: 8px;
    padding: 0 14px;
    font-size: 13px;
    font-weight: 600;
    text-align: left;
}

QPushButton#LogoutBtn:hover {
    background-color: #DC2626;
    border-color: #DC2626;
    color: #FFFFFF;
}

/* ── Page Typography & Cards ────────────────────────────── */
QLabel#PageTitle {
    font-size: 21px;
    font-weight: 700;
    color: #0F172A;
}

QLabel#PageSubtitle {
    font-size: 13px;
    font-weight: 400;
    color: #64748B;
}

QLabel#SectionTitle {
    font-size: 14px;
    font-weight: 600;
    color: #0F172A;
}

QFrame#Card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
}

QFrame#SubCard {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
}

QFrame#Divider {
    background-color: #F1F5F9;
    min-height: 1px;
    max-height: 1px;
    border: none;
}

/* ── Modern Tables ──────────────────────────────────────── */
QTableWidget {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    gridline-color: transparent;
    selection-background-color: #F1F5F9;
    selection-color: #0F172A;
    outline: 0;
}

QTableWidget::item {
    border-bottom: 1px solid #F1F5F9;
    padding: 0px 12px;
}

QTableWidget::item:selected {
    background-color: #F8FAFC;
    color: #0F172A;
}

QHeaderView::section {
    background-color: #F8FAFC;
    color: #64748B;
    padding: 10px 12px;
    border: none;
    border-bottom: 1px solid #E2E8F0;
    font-weight: 600;
    font-size: 11px;
    text-transform: uppercase;
}

/* ── Inputs & ComboBox ──────────────────────────────────── */
QLineEdit {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 0 12px;
    font-size: 13px;
}

QLineEdit:focus {
    border: 1.5px solid #059669;
}

QComboBox {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 0 12px;
    font-size: 13px;
    font-weight: 500;
}

QComboBox:hover, QComboBox:focus {
    border: 1.5px solid #059669;
}

QComboBox::drop-down {
    border: none;
    width: 28px;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    selection-background-color: #ECFDF5;
    selection-color: #047857;
    padding: 4px;
    outline: 0;
}

/* ── Buttons ────────────────────────────────────────────── */
QPushButton#PrimaryBtn {
    background-color: #059669;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 0 16px;
    font-weight: 600;
    font-size: 13px;
}

QPushButton#PrimaryBtn:hover {
    background-color: #047857;
}

QPushButton#PrimaryBtn:disabled {
    background-color: #E2E8F0;
    color: #94A3B8;
}

QPushButton#SuccessBtn {
    background-color: #059669;
    color: #FFFFFF;
    border: none;
    border-radius: 7px;
    padding: 0 14px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#SuccessBtn:hover {
    background-color: #047857;
}

QPushButton#DangerBtn {
    background-color: #DC2626;
    color: #FFFFFF;
    border: none;
    border-radius: 7px;
    padding: 0 14px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#DangerBtn:hover {
    background-color: #B91C1C;
}

QPushButton#DangerBtn:disabled {
    background-color: #F1F5F9;
    color: #94A3B8;
    border: 1px solid #E2E8F0;
}

QPushButton#SecondaryBtn {
    background-color: #FFFFFF;
    color: #334155;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 0 14px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#SecondaryBtn:hover {
    border-color: #059669;
    color: #047857;
    background-color: #F0FDF4;
}

QPushButton#DangerOutlineBtn {
    background-color: #FFFFFF;
    color: #DC2626;
    border: 1px solid #FECACA;
    border-radius: 8px;
    padding: 0 14px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#DangerOutlineBtn:hover {
    background-color: #FEF2F2;
    border-color: #EF4444;
}

/* ── Slim Scrollbar & StatusBar ─────────────────────────── */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background: #CBD5E1;
    border-radius: 4px;
    min-height: 24px;
}

QScrollBar::handle:vertical:hover {
    background: #94A3B8;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QStatusBar {
    background-color: #FFFFFF;
    color: #64748B;
    border-top: 1px solid #E2E8F0;
    font-size: 12px;
    padding: 2px 12px;
}
"""


# ══════════════════════════════════════════════════════════════
# CRISP VECTOR ICON PAINTER
# ══════════════════════════════════════════════════════════════

def make_vector_icon(name, color_hex="#FFFFFF", size=18):
    """Draw crisp geometric monochrome vector icons using QPainter."""
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    pen = QPen(QColor(color_hex))
    pen.setWidthF(1.7)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)

    s = float(size)
    u = s / 20.0

    if name == "dashboard":
        p.drawRoundedRect(QRectF(2.5 * u, 2.5 * u, 6 * u, 6 * u), 1.5 * u, 1.5 * u)
        p.drawRoundedRect(QRectF(11.5 * u, 2.5 * u, 6 * u, 6 * u), 1.5 * u, 1.5 * u)
        p.drawRoundedRect(QRectF(2.5 * u, 11.5 * u, 6 * u, 6 * u), 1.5 * u, 1.5 * u)
        p.drawRoundedRect(QRectF(11.5 * u, 11.5 * u, 6 * u, 6 * u), 1.5 * u, 1.5 * u)
    elif name == "desktop":
        p.drawRoundedRect(QRectF(2 * u, 3 * u, 16 * u, 11 * u), 1.8 * u, 1.8 * u)
        p.drawLine(QPointF(10 * u, 14 * u), QPointF(10 * u, 17 * u))
        p.drawLine(QPointF(6.5 * u, 17 * u), QPointF(13.5 * u, 17 * u))
    elif name == "globe":
        p.drawEllipse(QRectF(2.5 * u, 2.5 * u, 15 * u, 15 * u))
        p.drawEllipse(QRectF(6.5 * u, 2.5 * u, 7 * u, 15 * u))
        p.drawLine(QPointF(2.5 * u, 10 * u), QPointF(17.5 * u, 10 * u))
    elif name == "shield":
        path = QPainterPath()
        path.moveTo(10 * u, 2.5 * u)
        path.lineTo(16.5 * u, 5 * u)
        path.lineTo(16.5 * u, 10 * u)
        path.cubicTo(16.5 * u, 14 * u, 13.5 * u, 16.5 * u, 10 * u, 17.8 * u)
        path.cubicTo(6.5 * u, 16.5 * u, 3.5 * u, 14 * u, 3.5 * u, 10 * u)
        path.lineTo(3.5 * u, 5 * u)
        path.closeSubpath()
        p.drawPath(path)
    elif name == "message":
        path = QPainterPath()
        path.moveTo(3 * u, 4 * u)
        path.lineTo(17 * u, 4 * u)
        path.lineTo(17 * u, 14 * u)
        path.lineTo(8 * u, 14 * u)
        path.lineTo(4.5 * u, 17 * u)
        path.lineTo(4.5 * u, 14 * u)
        path.lineTo(3 * u, 14 * u)
        path.closeSubpath()
        p.drawPath(path)
    elif name == "logs":
        p.drawRoundedRect(QRectF(3.5 * u, 2.5 * u, 13 * u, 15 * u), 1.5 * u, 1.5 * u)
        p.drawLine(QPointF(6.5 * u, 7 * u), QPointF(13.5 * u, 7 * u))
        p.drawLine(QPointF(6.5 * u, 10.5 * u), QPointF(13.5 * u, 10.5 * u))
        p.drawLine(QPointF(6.5 * u, 14 * u), QPointF(11 * u, 14 * u))
    elif name == "settings":
        p.drawEllipse(QRectF(7 * u, 7 * u, 6 * u, 6 * u))
        for dx, dy in ((0, -6), (0, 6), (-6, 0), (6, 0), (-4.2, -4.2), (4.2, 4.2), (-4.2, 4.2), (4.2, -4.2)):
            p.drawLine(QPointF((10 + dx * 0.72) * u, (10 + dy * 0.72) * u), QPointF((10 + dx) * u, (10 + dy) * u))
    elif name == "logout":
        p.drawLine(QPointF(10 * u, 3 * u), QPointF(4 * u, 3 * u))
        p.drawLine(QPointF(4 * u, 3 * u), QPointF(4 * u, 17 * u))
        p.drawLine(QPointF(4 * u, 17 * u), QPointF(10 * u, 17 * u))
        p.drawLine(QPointF(9 * u, 10 * u), QPointF(17 * u, 10 * u))
        p.drawLine(QPointF(14 * u, 7 * u), QPointF(17 * u, 10 * u))
        p.drawLine(QPointF(14 * u, 13 * u), QPointF(17 * u, 10 * u))
    elif name == "user":
        p.drawEllipse(QRectF(7 * u, 3 * u, 6 * u, 6 * u))
        path = QPainterPath()
        path.moveTo(4 * u, 17 * u)
        path.cubicTo(4 * u, 13 * u, 16 * u, 13 * u, 16 * u, 17 * u)
        p.drawPath(path)
    elif name == "activity":
        path = QPainterPath()
        path.moveTo(2.5 * u, 10.5 * u)
        path.lineTo(6 * u, 10.5 * u)
        path.lineTo(8.5 * u, 4.5 * u)
        path.lineTo(11.5 * u, 15.5 * u)
        path.lineTo(14 * u, 10.5 * u)
        path.lineTo(17.5 * u, 10.5 * u)
        p.drawPath(path)
    elif name == "offline":
        p.drawEllipse(QRectF(3 * u, 3 * u, 14 * u, 14 * u))
        p.drawLine(QPointF(6.5 * u, 10 * u), QPointF(13.5 * u, 10 * u))
    elif name == "lock":
        p.drawRoundedRect(QRectF(4 * u, 9 * u, 12 * u, 8 * u), 1.8 * u, 1.8 * u)
        path = QPainterPath()
        path.moveTo(6.5 * u, 9 * u)
        path.lineTo(6.5 * u, 6.5 * u)
        path.cubicTo(6.5 * u, 3.5 * u, 13.5 * u, 3.5 * u, 13.5 * u, 6.5 * u)
        path.lineTo(13.5 * u, 9 * u)
        p.drawPath(path)

    p.end()
    return QIcon(pm)


class CleanComboBox(QComboBox):
    """QComboBox with crisp painted downward chevron arrow."""

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor("#64748B"))
        pen.setWidthF(1.7)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        cx = self.width() - 16
        cy = self.height() / 2.0
        p.drawLine(QPointF(cx - 4, cy - 2), QPointF(cx, cy + 2.5))
        p.drawLine(QPointF(cx, cy + 2.5), QPointF(cx + 4, cy - 2))
        p.end()


def _configure_table(table):
    """Apply uniform clean modern styling and behavior to any QTableWidget."""
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(44)
    table.setShowGrid(False)
    table.setAlternatingRowColors(False)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    table.horizontalHeader().setHighlightSections(False)
    table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)


def _wrap_cell_button(btn):
    """Wrap a table cell action button inside a centered padded container."""
    container = QWidget()
    container.setObjectName("CellWrap")
    container.setStyleSheet("QWidget#CellWrap { background: transparent; border: none; }")
    lay = QHBoxLayout(container)
    lay.setContentsMargins(6, 4, 6, 4)
    lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
    btn.setFixedHeight(30)
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    lay.addWidget(btn)
    return container


# ══════════════════════════════════════════════════════════════
# HELPER COMPONENTS & STAT CARDS
# ══════════════════════════════════════════════════════════════

class StatCard(QFrame):
    """Clean Modern Metric Card Widget."""

    def __init__(self, title, value, color="#059669", icon_name="desktop", bg_accent="#ECFDF5"):
        super().__init__()
        self.setObjectName("Card")
        self.setMinimumHeight(88)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(12)

        info_lay = QVBoxLayout()
        info_lay.setSpacing(4)

        title_label = QLabel(title.upper())
        title_label.setStyleSheet("font-size:11px; font-weight:600; color:#64748B; letter-spacing:0.4px;")

        self.value_label = QLabel(str(value))
        self.value_label.setStyleSheet(f"font-size:24px; font-weight:700; color:{color};")

        info_lay.addWidget(title_label)
        info_lay.addWidget(self.value_label)

        icon_box = QFrame()
        icon_box.setFixedSize(40, 40)
        icon_box.setStyleSheet(
            f"QFrame {{ background-color: {bg_accent}; border-radius: 10px; border: none; }}"
        )
        icon_lay = QVBoxLayout(icon_box)
        icon_lay.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel()
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setPixmap(make_vector_icon(icon_name, color, 20).pixmap(20, 20))
        icon_lay.addWidget(icon_lbl)

        layout.addLayout(info_lay)
        layout.addStretch()
        layout.addWidget(icon_box, alignment=Qt.AlignmentFlag.AlignVCenter)

    def update_value(self, value):
        self.value_label.setText(str(value))


class TopBarWidget(QFrame):
    """Clean Modern Header Bar."""

    def __init__(self, admin_name="Admin"):
        super().__init__()
        self.setObjectName("TopBar")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 0)
        layout.setSpacing(10)

        self.lbl_section = QLabel("Dashboard")
        self.lbl_section.setObjectName("TopBarSection")

        lbl_ver = QLabel(f"v{VERSION}")
        lbl_ver.setObjectName("VersionBadge")
        lbl_ver.setFixedHeight(22)

        layout.addWidget(self.lbl_section, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(lbl_ver, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addStretch()

        self.lbl_status = QLabel("● 0 Online")
        self.lbl_status.setObjectName("OnlinePill")
        self.lbl_status.setFixedHeight(28)

        self.lbl_clock = QLabel()
        self.lbl_clock.setObjectName("ClockBadge")
        self.lbl_clock.setFixedHeight(28)

        admin_pill = QFrame()
        admin_pill.setObjectName("AdminPill")
        admin_pill.setFixedHeight(28)
        admin_lay = QHBoxLayout(admin_pill)
        admin_lay.setContentsMargins(10, 0, 10, 0)
        admin_lay.setSpacing(6)
        user_ico = QLabel()
        user_ico.setPixmap(make_vector_icon("user", "#475569", 14).pixmap(14, 14))
        lbl_admin = QLabel(admin_name)
        lbl_admin.setStyleSheet("font-size:12px; font-weight:600; color:#0F172A;")
        admin_lay.addWidget(user_ico)
        admin_lay.addWidget(lbl_admin)

        layout.addWidget(self.lbl_status, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.lbl_clock, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(admin_pill, alignment=Qt.AlignmentFlag.AlignVCenter)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_clock)
        self.timer.start(1000)
        self._update_clock()

    def _update_clock(self):
        now_str = datetime.now().strftime("%I:%M %p  |  %d %b %Y")
        self.lbl_clock.setText(now_str)

    def update_connected_count(self, count):
        self.lbl_status.setText(f"● {count} Online")

    def set_section_title(self, text):
        self.lbl_section.setText(text)


# ══════════════════════════════════════════════════════════════
# PAGE WIDGETS
# ══════════════════════════════════════════════════════════════

class DashboardPage(QWidget):
    """Overview Dashboard Page."""

    def __init__(self, admin_info=None):
        super().__init__()
        self.setObjectName("PageCanvas")
        self.admin_info = admin_info or {"full_name": "Admin"}
        self._last_pc_names = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        header = QVBoxLayout()
        header.setSpacing(3)
        title = QLabel(f"Welcome back, {self.admin_info.get('full_name', 'Admin')}")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Real-time overview of lab workstations, network policies, and security alerts.")
        subtitle.setObjectName("PageSubtitle")
        header.addWidget(title)
        header.addWidget(subtitle)
        layout.addLayout(header)

        grid = QGridLayout()
        grid.setSpacing(14)
        self.stat_total = StatCard("Total Registered PCs", "0", "#0284C7", "desktop", "#E0F2FE")
        self.stat_online = StatCard("Online Computers", "0", "#059669", "activity", "#ECFDF5")
        self.stat_offline = StatCard("Offline Computers", "0", "#64748B", "offline", "#F1F5F9")
        self.stat_blocker = StatCard("Blocked Websites", "0", "#DC2626", "globe", "#FEF2F2")
        self.stat_usb = StatCard("USB Detection Events", "0", "#D97706", "shield", "#FEF3C7")
        self.stat_session = StatCard("Server Status", "Active", "#059669", "lock", "#ECFDF5")

        grid.addWidget(self.stat_total, 0, 0)
        grid.addWidget(self.stat_online, 0, 1)
        grid.addWidget(self.stat_offline, 0, 2)
        grid.addWidget(self.stat_blocker, 1, 0)
        grid.addWidget(self.stat_usb, 1, 1)
        grid.addWidget(self.stat_session, 1, 2)
        layout.addLayout(grid)

        table_card = QFrame()
        table_card.setObjectName("Card")
        card_lay = QVBoxLayout(table_card)
        card_lay.setContentsMargins(16, 14, 16, 16)
        card_lay.setSpacing(10)

        table_label = QLabel("Workstation Status Overview")
        table_label.setObjectName("SectionTitle")
        card_lay.addWidget(table_label)

        self.dash_table = QTableWidget(0, 5)
        self.dash_table.setHorizontalHeaderLabels(["Computer Name", "IP Address", "Status", "CPU Usage", "RAM Usage"])
        self.dash_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        _configure_table(self.dash_table)
        card_lay.addWidget(self.dash_table)
        layout.addWidget(table_card)

    def update_data(self, client_rows, connected_set, blocked_sites_count=0, usb_count=0):
        total = len(client_rows)
        online = 0
        pc_names = tuple((r.get("pc_name") or "Unknown") for r in client_rows)

        if pc_names != self._last_pc_names or self.dash_table.rowCount() != total:
            self._last_pc_names = pc_names
            self.dash_table.setRowCount(total)
            for r_idx in range(total):
                for c_idx in range(5):
                    self.dash_table.setItem(r_idx, c_idx, QTableWidgetItem(""))

        for r_idx, row_data in enumerate(client_rows):
            name = row_data.get("pc_name") or "Unknown"
            is_online = name in connected_set
            if is_online:
                online += 1

            cpu_val = float(row_data.get("cpu_usage") or 0.0)
            ram_val = float(row_data.get("ram_usage") or 0.0)
            status_str = "● Online" if is_online else "● Offline"

            values = [
                name,
                row_data.get("ip") or "-",
                status_str,
                f"{cpu_val:.1f}%",
                f"{ram_val:.1f}%",
            ]
            for c_idx, val in enumerate(values):
                item = self.dash_table.item(r_idx, c_idx)
                if item is None:
                    item = QTableWidgetItem(val)
                    self.dash_table.setItem(r_idx, c_idx, item)
                elif item.text() != val:
                    item.setText(val)

            name_item = self.dash_table.item(r_idx, 0)
            if name_item:
                name_item.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
            status_item = self.dash_table.item(r_idx, 2)
            if status_item:
                status_item.setForeground(QColor("#059669") if is_online else QColor("#64748B"))
                status_item.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))

        self.stat_total.update_value(str(total))
        self.stat_online.update_value(str(online))
        self.stat_offline.update_value(str(max(total - online, 0)))
        self.stat_blocker.update_value(str(blocked_sites_count))
        self.stat_usb.update_value(str(usb_count))


class BrowserBlockerPage(QWidget):
    """Browser and Website Access Control Page."""

    def __init__(self, blocker_backend, db_manager):
        super().__init__()
        self.setObjectName("PageCanvas")
        self.blocker_backend = blocker_backend
        self.db = db_manager
        self.known_domains = list(DEFAULT_BLOCKED_SITES)
        for r in self.db.get_all_browser_rules():
            dom = (r.get("domain") or "").lower().strip()
            if dom and dom != "__full_browser__" and dom not in self.known_domains:
                self.known_domains.append(dom)
        self._is_full_browser_locked = False
        self._last_connected_tuple = None
        self._last_table_state = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        header = QVBoxLayout()
        header.setSpacing(3)
        title = QLabel("Browser and Website Control")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Control web browser access and enforce domain-level restrictions across lab PCs.")
        subtitle.setObjectName("PageSubtitle")
        header.addWidget(title)
        header.addWidget(subtitle)
        layout.addLayout(header)

        # Active Connected Computers Card
        active_card = QFrame()
        active_card.setObjectName("Card")
        active_layout = QVBoxLayout(active_card)
        active_layout.setContentsMargins(16, 10, 16, 10)
        active_layout.setSpacing(6)

        active_lbl = QLabel("Active Connected Computers")
        active_lbl.setObjectName("SectionTitle")
        active_layout.addWidget(active_lbl)

        self.active_pc_table = QTableWidget(0, 3)
        self.active_pc_table.setHorizontalHeaderLabels(["Computer Name", "IP Address", "Status"])
        self.active_pc_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        _configure_table(self.active_pc_table)
        self.active_pc_table.verticalHeader().setDefaultSectionSize(34)
        self.active_pc_table.setFixedHeight(84)
        active_layout.addWidget(self.active_pc_table)
        layout.addWidget(active_card)

        # Policy Control Card
        controls_card = QFrame()
        controls_card.setObjectName("Card")
        group_layout = QVBoxLayout(controls_card)
        group_layout.setContentsMargins(16, 12, 16, 12)
        group_layout.setSpacing(10)

        # Row 1: Target Selector and Quick Actions
        top_bar = QHBoxLayout()
        top_bar.setSpacing(10)
        pc_label = QLabel("Target Workstation:")
        pc_label.setStyleSheet("font-weight:600; color:#334155; font-size:13px;")

        self.pc_selector = CleanComboBox()
        self.pc_selector.setMinimumWidth(240)
        self.pc_selector.setFixedHeight(38)
        self.pc_selector.addItem("ALL Connected PCs", "ALL")
        self.pc_selector.currentIndexChanged.connect(lambda _: self.refresh_table(force=True))

        self.btn_block_all = QPushButton("Block All Sites")
        self.btn_block_all.setObjectName("DangerOutlineBtn")
        self.btn_block_all.setFixedHeight(38)
        self.btn_block_all.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_block_all.clicked.connect(self._on_block_all_clicked)

        self.btn_unblock_all = QPushButton("Unblock All Sites")
        self.btn_unblock_all.setObjectName("SecondaryBtn")
        self.btn_unblock_all.setFixedHeight(38)
        self.btn_unblock_all.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_unblock_all.clicked.connect(self._on_unblock_all_clicked)

        top_bar.addWidget(pc_label)
        top_bar.addWidget(self.pc_selector)
        top_bar.addStretch()
        top_bar.addWidget(self.btn_block_all)
        top_bar.addWidget(self.btn_unblock_all)
        group_layout.addLayout(top_bar)

        # Row 2: Full Browser Lock Banner
        browser_card = QFrame()
        browser_card.setObjectName("SubCard")
        card_lay = QHBoxLayout(browser_card)
        card_lay.setContentsMargins(14, 10, 14, 10)
        card_lay.setSpacing(12)

        status_col = QVBoxLayout()
        status_col.setSpacing(2)
        self.lbl_browser_status = QLabel("Web Browsers: Unblocked (ALL)")
        self.lbl_browser_status.setStyleSheet("font-weight:600; font-size:13px; color:#059669;")
        helper_lbl = QLabel("Controls web browsers only (Chrome, Edge, Opera, Firefox, Brave).")
        helper_lbl.setStyleSheet("font-size:11px; color:#64748B;")
        status_col.addWidget(self.lbl_browser_status)
        status_col.addWidget(helper_lbl)

        self.btn_toggle_browser = QPushButton("Block All Browsers")
        self.btn_toggle_browser.setObjectName("DangerBtn")
        self.btn_toggle_browser.setFixedHeight(36)
        self.btn_toggle_browser.setMinimumWidth(190)
        self.btn_toggle_browser.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_toggle_browser.clicked.connect(self._on_toggle_full_browser_clicked)

        card_lay.addLayout(status_col)
        card_lay.addStretch()
        card_lay.addWidget(self.btn_toggle_browser)
        group_layout.addWidget(browser_card)

        # Row 3: Add Specific Website
        custom_row = QHBoxLayout()
        custom_row.setSpacing(10)
        self.custom_input = QLineEdit()
        self.custom_input.setFixedHeight(38)
        self.custom_input.setPlaceholderText("Enter domain to block (e.g. chatgpt.com, gemini.google.com, youtube.com)")
        self.custom_input.returnPressed.connect(self._on_add_custom_domain)

        add_btn = QPushButton("Add and Block Site")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.setFixedHeight(38)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(self._on_add_custom_domain)

        custom_row.addWidget(self.custom_input)
        custom_row.addWidget(add_btn)
        group_layout.addLayout(custom_row)
        layout.addWidget(controls_card)

        # Website Access Control Table Card
        sites_card = QFrame()
        sites_card.setObjectName("Card")
        sites_lay = QVBoxLayout(sites_card)
        sites_lay.setContentsMargins(16, 14, 16, 14)
        sites_lay.setSpacing(10)

        table_label = QLabel("Website Access Control List")
        table_label.setObjectName("SectionTitle")
        sites_lay.addWidget(table_label)

        self.sites_table = QTableWidget(0, 4)
        self.sites_table.setHorizontalHeaderLabels(["Domain", "Target PC", "Status", "Action"])
        _configure_table(self.sites_table)
        self.sites_table.verticalHeader().setDefaultSectionSize(44)
        self.sites_table.setMinimumHeight(250)
        self.sites_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.sites_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.sites_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.sites_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.sites_table.setColumnWidth(3, 130)
        sites_lay.addWidget(self.sites_table)
        layout.addWidget(sites_card, stretch=1)

    def update_pc_list(self, connected_names):
        connected_tuple = tuple(sorted(connected_names))
        if connected_tuple != self._last_connected_tuple:
            self._last_connected_tuple = connected_tuple
            self.active_pc_table.setRowCount(0)
            all_clients = self.db.all_clients()
            connected_set = set(connected_names)

            for row_data in all_clients:
                name = row_data.get("pc_name") or "Unknown"
                if name in connected_set:
                    r_idx = self.active_pc_table.rowCount()
                    self.active_pc_table.insertRow(r_idx)
                    item_name = QTableWidgetItem(name)
                    item_name.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
                    item_ip = QTableWidgetItem(row_data.get("ip") or "-")
                    item_status = QTableWidgetItem("● Online")
                    item_status.setForeground(QColor("#059669"))
                    item_status.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))

                    self.active_pc_table.setItem(r_idx, 0, item_name)
                    self.active_pc_table.setItem(r_idx, 1, item_ip)
                    self.active_pc_table.setItem(r_idx, 2, item_status)

            if self.active_pc_table.rowCount() == 0:
                self.active_pc_table.insertRow(0)
                item_none = QTableWidgetItem("No active client computers connected")
                item_none.setForeground(QColor("#64748B"))
                self.active_pc_table.setItem(0, 0, item_none)

            if not self.pc_selector.view().isVisible():
                current_data = self.pc_selector.currentData()
                self.pc_selector.blockSignals(True)
                self.pc_selector.clear()
                self.pc_selector.addItem("ALL Connected PCs", "ALL")

                for name in sorted(connected_names):
                    self.pc_selector.addItem(name, name)

                idx = self.pc_selector.findData(current_data)
                if idx >= 0:
                    self.pc_selector.setCurrentIndex(idx)
                else:
                    self.pc_selector.setCurrentIndex(0)
                self.pc_selector.blockSignals(False)

        self.refresh_table(force=False)

    def refresh_table(self, force=False):
        target_pc = self.pc_selector.currentData() or "ALL"
        blocked_map = self.db.get_blocked_domains(target_pc)
        is_full_locked = bool(
            blocked_map.get("__full_browser__", False) or blocked_map.get("__FULL_BROWSER__", False)
        )
        self._is_full_browser_locked = is_full_locked

        if is_full_locked:
            self.lbl_browser_status.setText(f"Web Browsers: Blocked ({target_pc})")
            self.lbl_browser_status.setStyleSheet("font-weight:600; font-size:13px; color:#DC2626;")
            self.btn_toggle_browser.setText("Unblock All Browsers")
            self.btn_toggle_browser.setObjectName("SuccessBtn")
        else:
            self.lbl_browser_status.setText(f"Web Browsers: Unblocked ({target_pc})")
            self.lbl_browser_status.setStyleSheet("font-weight:600; font-size:13px; color:#059669;")
            self.btn_toggle_browser.setText("Block All Browsers")
            self.btn_toggle_browser.setObjectName("DangerBtn")

        self.btn_toggle_browser.style().unpolish(self.btn_toggle_browser)
        self.btn_toggle_browser.style().polish(self.btn_toggle_browser)

        all_domains = sorted(
            [
                d
                for d in set(self.known_domains + list(blocked_map.keys()))
                if d and d.lower().strip() != "__full_browser__"
            ]
        )

        new_state = (target_pc, is_full_locked, tuple((d, bool(blocked_map.get(d, False))) for d in all_domains))
        if not force and new_state == self._last_table_state:
            return
        self._last_table_state = new_state

        self.sites_table.setRowCount(0)

        for dom in all_domains:
            is_blocked = bool(blocked_map.get(dom, False))
            row_idx = self.sites_table.rowCount()
            self.sites_table.insertRow(row_idx)

            status_str = "● Blocked" if is_blocked else "● Allowed"
            target_str = "ALL PCs" if target_pc == "ALL" else target_pc

            item_dom = QTableWidgetItem(dom)
            item_dom.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
            item_pc = QTableWidgetItem(target_str)
            item_pc.setForeground(QColor("#475569"))
            item_status = QTableWidgetItem(status_str)
            item_status.setForeground(QColor("#DC2626") if is_blocked else QColor("#059669"))
            item_status.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))

            self.sites_table.setItem(row_idx, 0, item_dom)
            self.sites_table.setItem(row_idx, 1, item_pc)
            self.sites_table.setItem(row_idx, 2, item_status)

            btn_text = "Unblock" if is_blocked else "Block"
            btn = QPushButton(btn_text)
            btn.setObjectName("SuccessBtn" if is_blocked else "DangerBtn")
            btn.setFixedWidth(96)
            btn.clicked.connect(lambda checked=False, d=dom, b=is_blocked: self._toggle_domain(d, not b))
            self.sites_table.setCellWidget(row_idx, 3, _wrap_cell_button(btn))

    def _toggle_domain(self, domain, new_blocked_state):
        target_pc = self.pc_selector.currentData() or "ALL"
        self.blocker_backend.set_domain_block_state(target_pc, domain, new_blocked_state)
        self.refresh_table(force=True)

    def _on_toggle_full_browser_clicked(self):
        target_pc = self.pc_selector.currentData() or "ALL"
        if not self._is_full_browser_locked:
            reply = QMessageBox.question(
                self,
                "Confirm Full Browser Block",
                f"Block all web browsers (Chrome, Edge, Opera, Firefox, Brave) on {target_pc}?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.blocker_backend.set_full_browser_block(target_pc, is_blocked=True)
                self.refresh_table(force=True)
        else:
            self.blocker_backend.set_full_browser_block(target_pc, is_blocked=False)
            self.refresh_table(force=True)

    def _on_block_all_clicked(self):
        target_pc = self.pc_selector.currentData() or "ALL"
        reply = QMessageBox.question(
            self,
            "Confirm Block All",
            f"Block all listed websites for {target_pc}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.blocker_backend.block_all_domains(target_pc, self.known_domains)
            self.refresh_table(force=True)

    def _on_unblock_all_clicked(self):
        target_pc = self.pc_selector.currentData() or "ALL"
        self.blocker_backend.unblock_all_domains(target_pc, self.known_domains)
        self.refresh_table(force=True)

    def _on_add_custom_domain(self):
        dom = self.custom_input.text().strip().lower()
        if not dom:
            return
        if "://" in dom:
            dom = dom.split("://", 1)[1]
        dom = dom.split("/", 1)[0]
        if dom.startswith("www."):
            dom = dom[4:]
        if not dom or dom == "__full_browser__":
            return

        if dom not in self.known_domains:
            self.known_domains.append(dom)

        target_pc = self.pc_selector.currentData() or "ALL"
        self.blocker_backend.set_domain_block_state(target_pc, dom, is_blocked=True)
        self.custom_input.clear()
        QMessageBox.information(self, "Website Blocked", f"'{dom}' has been added and blocked.")
        self.refresh_table(force=True)


class PowerPage(QWidget):
    """Remote PC Management Page."""

    def __init__(self, shutdown_callback, refresh_callback):
        super().__init__()
        self.setObjectName("PageCanvas")
        self.shutdown_cb = shutdown_callback
        self.refresh_cb = refresh_callback
        self._last_structure = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        header = QVBoxLayout()
        header.setSpacing(3)
        title = QLabel("PC Management")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Monitor connected lab workstations and manage remote shutdown commands.")
        subtitle.setObjectName("PageSubtitle")
        header.addWidget(title)
        header.addWidget(subtitle)
        layout.addLayout(header)

        card = QFrame()
        card.setObjectName("Card")
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(16, 14, 16, 16)
        card_lay.setSpacing(10)

        sec_lbl = QLabel("Registered Workstations")
        sec_lbl.setObjectName("SectionTitle")
        card_lay.addWidget(sec_lbl)

        self.power_table = QTableWidget(0, 6)
        self.power_table.setHorizontalHeaderLabels(
            ["Computer Name", "IP Address", "Status", "CPU Usage", "RAM Usage", "Power Action"]
        )
        _configure_table(self.power_table)
        self.power_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.power_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.power_table.setColumnWidth(5, 160)
        card_lay.addWidget(self.power_table)
        layout.addWidget(card)

    def update_data(self, client_rows, connected_set):
        structure = tuple(
            ((r.get("pc_name") or "Unknown"), (r.get("pc_name") or "Unknown") in connected_set)
            for r in client_rows
        )
        rebuild = structure != self._last_structure or self.power_table.rowCount() != len(client_rows)
        if rebuild:
            self._last_structure = structure
            self.power_table.setRowCount(0)

        for row_idx, row_data in enumerate(client_rows):
            name = row_data.get("pc_name") or "Unknown"
            is_online = name in connected_set
            cpu_val = float(row_data.get("cpu_usage") or 0.0)
            ram_val = float(row_data.get("ram_usage") or 0.0)
            status_str = "● Online" if is_online else "● Offline"

            if rebuild:
                self.power_table.insertRow(row_idx)
                items = [
                    QTableWidgetItem(name),
                    QTableWidgetItem(row_data.get("ip") or "-"),
                    QTableWidgetItem(status_str),
                    QTableWidgetItem(f"{cpu_val:.1f}%"),
                    QTableWidgetItem(f"{ram_val:.1f}%"),
                ]
                items[0].setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
                items[2].setForeground(QColor("#059669") if is_online else QColor("#64748B"))
                items[2].setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
                for col_idx, item in enumerate(items):
                    self.power_table.setItem(row_idx, col_idx, item)

                btn = QPushButton("Shut Down")
                btn.setObjectName("DangerBtn")
                btn.setFixedWidth(120)
                btn.setEnabled(is_online)
                btn.clicked.connect(lambda checked=False, pc=name: self.shutdown_cb(pc))
                self.power_table.setCellWidget(row_idx, 5, _wrap_cell_button(btn))
            else:
                values = [
                    name,
                    row_data.get("ip") or "-",
                    status_str,
                    f"{cpu_val:.1f}%",
                    f"{ram_val:.1f}%",
                ]
                for col_idx, val in enumerate(values):
                    item = self.power_table.item(row_idx, col_idx)
                    if item and item.text() != val:
                        item.setText(val)


class PendrivePage(QWidget):
    """USB Security Control Page."""

    def __init__(self, db_manager):
        super().__init__()
        self.setObjectName("PageCanvas")
        self.db = db_manager
        self._last_sig = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        header = QVBoxLayout()
        header.setSpacing(3)
        title = QLabel("USB Security Control")
        title.setObjectName("PageTitle")
        sub = QLabel("Real-time audit trail of removable USB drives connected to lab workstations.")
        sub.setObjectName("PageSubtitle")
        header.addWidget(title)
        header.addWidget(sub)
        layout.addLayout(header)

        card = QFrame()
        card.setObjectName("Card")
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(16, 14, 16, 16)
        card_lay.setSpacing(12)

        top_bar = QHBoxLayout()
        self.lbl_count = QLabel("Total USB Detections: 0")
        self.lbl_count.setStyleSheet("font-weight:600; font-size:13px; color:#047857;")

        btn_refresh = QPushButton("Refresh Logs")
        btn_refresh.setObjectName("SecondaryBtn")
        btn_refresh.setFixedHeight(34)
        btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_refresh.clicked.connect(lambda: self.refresh_logs(force=True))

        top_bar.addWidget(self.lbl_count)
        top_bar.addStretch()
        top_bar.addWidget(btn_refresh)
        card_lay.addLayout(top_bar)

        self.usb_table = QTableWidget(0, 3)
        self.usb_table.setHorizontalHeaderLabels(["Timestamp", "Computer Name", "Event Details"])
        _configure_table(self.usb_table)
        self.usb_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        card_lay.addWidget(self.usb_table)
        layout.addWidget(card)

    def refresh_logs(self, rows=None, force=False):
        if rows is None:
            rows = self.db.all_usb_logs(limit=200)
        sig = (len(rows), rows[0].get("id") if rows else None)
        if not force and sig == self._last_sig:
            return
        self._last_sig = sig

        self.lbl_count.setText(f"Total USB Detections: {len(rows)}")
        self.usb_table.setRowCount(0)
        for data in rows:
            row_idx = self.usb_table.rowCount()
            self.usb_table.insertRow(row_idx)

            time_str = str(data.get("time") or "")
            pc_str = str(data.get("pc_name") or "Unknown")
            action_str = str(data.get("action") or "")

            item_time = QTableWidgetItem(time_str)
            item_time.setForeground(QColor("#64748B"))
            item_pc = QTableWidgetItem(pc_str)
            item_pc.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
            item_action = QTableWidgetItem(action_str)
            item_action.setForeground(QColor("#B45309"))

            self.usb_table.setItem(row_idx, 0, item_time)
            self.usb_table.setItem(row_idx, 1, item_pc)
            self.usb_table.setItem(row_idx, 2, item_action)


class MessagesPage(QWidget):
    """Messages and Broadcast Announcements Page."""

    def __init__(self, broadcast_callback):
        super().__init__()
        self.setObjectName("PageCanvas")
        self.broadcast_cb = broadcast_callback
        self._last_sig = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        header = QVBoxLayout()
        header.setSpacing(3)
        title = QLabel("Messages and Announcements")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Broadcast announcements to connected student workstations and review message history.")
        subtitle.setObjectName("PageSubtitle")
        header.addWidget(title)
        header.addWidget(subtitle)
        layout.addLayout(header)

        send_card = QFrame()
        send_card.setObjectName("Card")
        send_vbox = QVBoxLayout(send_card)
        send_vbox.setContentsMargins(16, 14, 16, 14)
        send_vbox.setSpacing(10)

        sec_lbl = QLabel("Broadcast to All Connected PCs")
        sec_lbl.setObjectName("SectionTitle")
        send_vbox.addWidget(sec_lbl)

        send_row = QHBoxLayout()
        send_row.setSpacing(10)
        self.broadcast_input = QLineEdit()
        self.broadcast_input.setFixedHeight(38)
        self.broadcast_input.setPlaceholderText("Type an announcement message to send to all student PCs...")
        self.broadcast_input.returnPressed.connect(self._handle_send)

        send_btn = QPushButton("Send Broadcast")
        send_btn.setObjectName("PrimaryBtn")
        send_btn.setFixedHeight(38)
        send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        send_btn.clicked.connect(self._handle_send)
        send_row.addWidget(self.broadcast_input)
        send_row.addWidget(send_btn)
        send_vbox.addLayout(send_row)
        layout.addWidget(send_card)

        hist_card = QFrame()
        hist_card.setObjectName("Card")
        hist_lay = QVBoxLayout(hist_card)
        hist_lay.setContentsMargins(16, 14, 16, 16)
        hist_lay.setSpacing(10)

        hist_lbl = QLabel("Message History")
        hist_lbl.setObjectName("SectionTitle")
        hist_lay.addWidget(hist_lbl)

        self.messages_table = QTableWidget(0, 4)
        self.messages_table.setHorizontalHeaderLabels(["Timestamp", "Sender", "Receiver", "Message"])
        _configure_table(self.messages_table)
        self.messages_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        hist_lay.addWidget(self.messages_table)
        layout.addWidget(hist_card)

    def _handle_send(self):
        text = self.broadcast_input.text().strip()
        if text:
            self.broadcast_cb(text)
            self.broadcast_input.clear()

    def update_messages(self, message_rows):
        sig = (len(message_rows), message_rows[0].get("id") if message_rows else None)
        if sig == self._last_sig:
            return
        self._last_sig = sig

        self.messages_table.setRowCount(0)
        for data in message_rows:
            row_idx = self.messages_table.rowCount()
            self.messages_table.insertRow(row_idx)
            items = [
                QTableWidgetItem(str(data.get("time") or "")),
                QTableWidgetItem(data.get("sender") or ""),
                QTableWidgetItem(data.get("receiver") or ""),
                QTableWidgetItem(data.get("message") or ""),
            ]
            items[0].setForeground(QColor("#64748B"))
            items[1].setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
            for col_idx, item in enumerate(items):
                self.messages_table.setItem(row_idx, col_idx, item)


class LogsPage(QWidget):
    """Activity Audit Logs Page."""

    def __init__(self):
        super().__init__()
        self.setObjectName("PageCanvas")
        self._last_sig = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        header = QVBoxLayout()
        header.setSpacing(3)
        title = QLabel("Activity Logs")
        title.setObjectName("PageTitle")
        subtitle = QLabel("System audit trail of connections, security policies, and administrative actions.")
        subtitle.setObjectName("PageSubtitle")
        header.addWidget(title)
        header.addWidget(subtitle)
        layout.addLayout(header)

        card = QFrame()
        card.setObjectName("Card")
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(16, 14, 16, 16)
        card_lay.setSpacing(10)

        sec_lbl = QLabel("System Audit Trail")
        sec_lbl.setObjectName("SectionTitle")
        card_lay.addWidget(sec_lbl)

        self.logs_table = QTableWidget(0, 3)
        self.logs_table.setHorizontalHeaderLabels(["Timestamp", "Computer Name", "Action"])
        _configure_table(self.logs_table)
        self.logs_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        card_lay.addWidget(self.logs_table)
        layout.addWidget(card)

    def update_logs(self, log_rows):
        sig = (len(log_rows), log_rows[0].get("id") if log_rows else None)
        if sig == self._last_sig:
            return
        self._last_sig = sig

        self.logs_table.setRowCount(0)
        for data in log_rows:
            row_idx = self.logs_table.rowCount()
            self.logs_table.insertRow(row_idx)
            items = [
                QTableWidgetItem(str(data.get("time") or "")),
                QTableWidgetItem(data.get("pc_name") or ""),
                QTableWidgetItem(data.get("action") or ""),
            ]
            items[0].setForeground(QColor("#64748B"))
            items[1].setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
            for col_idx, item in enumerate(items):
                self.logs_table.setItem(row_idx, col_idx, item)


class SettingsPage(QWidget):
    """System Settings and Information Page."""

    def __init__(self):
        super().__init__()
        self.setObjectName("PageCanvas")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        header = QVBoxLayout()
        header.setSpacing(3)
        title = QLabel("Settings")
        title.setObjectName("PageTitle")
        subtitle = QLabel("System environment and server configuration details.")
        subtitle.setObjectName("PageSubtitle")
        header.addWidget(title)
        header.addWidget(subtitle)
        layout.addLayout(header)

        box = QFrame()
        box.setObjectName("Card")
        box_lay = QVBoxLayout(box)
        box_lay.setContentsMargins(20, 16, 20, 16)
        box_lay.setSpacing(0)

        sec_lbl = QLabel("Academic System Information")
        sec_lbl.setObjectName("SectionTitle")
        box_lay.addWidget(sec_lbl)
        box_lay.addSpacing(12)

        info_items = [
            ("Institution", "Hajee Mohammad Danesh Science and Technology University (HSTU)"),
            ("Department", "Computer Science and Engineering (CSE)"),
            ("Software Version", f"{VERSION}"),
            ("Server IP Address", f"{SERVER_IP}"),
            ("Server Port", f"{SERVER_PORT}"),
            ("Database", "lab_monitor (MySQL)"),
        ]

        for idx, (label_str, val_str) in enumerate(info_items):
            if idx > 0:
                div = QFrame()
                div.setObjectName("Divider")
                box_lay.addWidget(div)

            row_w = QWidget()
            row_w.setStyleSheet("background: transparent;")
            row_lay = QHBoxLayout(row_w)
            row_lay.setContentsMargins(0, 11, 0, 11)
            lbl = QLabel(label_str)
            lbl.setStyleSheet("font-weight:600; color:#475569; min-width:180px;")
            val = QLabel(val_str)
            val.setStyleSheet("color:#0F172A; font-weight:500;")
            row_lay.addWidget(lbl)
            row_lay.addWidget(val)
            row_lay.addStretch()
            box_lay.addWidget(row_w)

        layout.addWidget(box)
        layout.addStretch()


# ══════════════════════════════════════════════════════════════
# MAIN SERVER WINDOW
# ══════════════════════════════════════════════════════════════

class ServerSignals(QObject):
    event = pyqtSignal(str, dict)


class ServerWindow(QMainWindow):
    """Main Admin Server GUI Window."""

    NAV_ITEMS = (
        ("Dashboard", "dashboard"),
        ("PC Management", "desktop"),
        ("Browser Control", "globe"),
        ("USB Control", "shield"),
        ("Messages", "message"),
        ("Activity Logs", "logs"),
        ("Settings", "settings"),
    )

    def __init__(self, admin_info=None):
        super().__init__()
        self.admin_info = admin_info or {"full_name": "Admin"}

        self.db = DatabaseManager()
        self.server = LabServer(db_manager=self.db)
        self.browser_blocker = BrowserBlockerBackend(db_manager=self.db, network_server=self.server)

        self.signals = ServerSignals()
        self.signals.event.connect(self._on_server_event)
        self.server.set_callback(lambda ev, data: self.signals.event.emit(ev, data or {}))

        self.setWindowTitle(f"HSTU {SERVER_TITLE}")
        self.setMinimumSize(1200, 760)
        self.setStyleSheet(APP_STYLE)
        self._logo_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "assets",
            "hstu_lab_logo.png",
        )
        if os.path.exists(self._logo_path):
            self.setWindowIcon(QIcon(self._logo_path))
        self._build_ui()

        self.server.start()

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self._refresh_all)
        self.refresh_timer.start(2000)
        self._refresh_all()

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("CentralCanvas")
        self.setCentralWidget(central)

        root_hbox = QHBoxLayout(central)
        root_hbox.setContentsMargins(0, 0, 0, 0)
        root_hbox.setSpacing(0)

        # Left Sidebar
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(236)
        self.sidebar.setObjectName("Sidebar")

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(14, 16, 14, 16)
        sidebar_layout.setSpacing(6)

        brand_box = QFrame()
        brand_box.setObjectName("SidebarBrand")
        brand_lay = QHBoxLayout(brand_box)
        brand_lay.setContentsMargins(4, 2, 4, 16)
        brand_lay.setSpacing(10)

        if os.path.exists(self._logo_path):
            brand_mark = QLabel()
            brand_mark.setFixedSize(40, 40)
            brand_mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
            brand_mark.setStyleSheet("background:transparent; border:none;")
            pm = QPixmap(self._logo_path).scaled(
                40, 40, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            brand_mark.setPixmap(pm)
        else:
            brand_mark = QLabel("H")
            brand_mark.setObjectName("BrandMark")
            brand_mark.setFixedSize(34, 34)
            brand_mark.setAlignment(Qt.AlignmentFlag.AlignCenter)

        brand_text = QVBoxLayout()
        brand_text.setSpacing(1)
        logo = QLabel("HSTU Lab Monitor")
        logo.setObjectName("SidebarLogo")
        sublogo = QLabel("Admin Console")
        sublogo.setObjectName("SidebarSublogo")
        brand_text.addWidget(logo)
        brand_text.addWidget(sublogo)

        brand_lay.addWidget(brand_mark)
        brand_lay.addLayout(brand_text)
        brand_lay.addStretch()
        sidebar_layout.addWidget(brand_box)
        sidebar_layout.addSpacing(10)

        self.menu_buttons = []
        for idx, (label, icon_name) in enumerate(self.NAV_ITEMS):
            btn = self._create_menu_btn(label, icon_name)
            btn.clicked.connect(lambda checked=False, i=idx: self._show_page(i))
            sidebar_layout.addWidget(btn)
            self.menu_buttons.append(btn)

        sidebar_layout.addStretch()

        logout_btn = QPushButton("Exit Dashboard")
        logout_btn.setObjectName("LogoutBtn")
        logout_btn.setIcon(make_vector_icon("logout", "#FCA5A5", 16))
        logout_btn.setIconSize(QSize(16, 16))
        logout_btn.setFixedHeight(40)
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.clicked.connect(self.close)
        sidebar_layout.addWidget(logout_btn)

        # Right Main Column (TopBar + Pages Stack)
        right_col = QWidget()
        right_col.setObjectName("CentralCanvas")
        right_vbox = QVBoxLayout(right_col)
        right_vbox.setContentsMargins(0, 0, 0, 0)
        right_vbox.setSpacing(0)

        self.topbar = TopBarWidget(admin_name=self.admin_info.get("full_name", "Admin"))
        right_vbox.addWidget(self.topbar)

        self.pages = QStackedWidget()
        self.page_dash = DashboardPage(admin_info=self.admin_info)
        self.page_power = PowerPage(shutdown_callback=self._handle_shutdown, refresh_callback=self._refresh_all)
        self.page_blocker = BrowserBlockerPage(blocker_backend=self.browser_blocker, db_manager=self.db)
        self.page_pendrive = PendrivePage(db_manager=self.db)
        self.page_messages = MessagesPage(broadcast_callback=self._send_broadcast)
        self.page_logs = LogsPage()
        self.page_settings = SettingsPage()

        self.pages.addWidget(self.page_dash)
        self.pages.addWidget(self.page_power)
        self.pages.addWidget(self.page_blocker)
        self.pages.addWidget(self.page_pendrive)
        self.pages.addWidget(self.page_messages)
        self.pages.addWidget(self.page_logs)
        self.pages.addWidget(self.page_settings)

        right_vbox.addWidget(self.pages)

        root_hbox.addWidget(self.sidebar)
        root_hbox.addWidget(right_col)
        self._show_page(0)

    def _create_menu_btn(self, text, icon_name):
        btn = QPushButton(f"  {text}")
        btn.setObjectName("NavBtn")
        btn.setIcon(make_vector_icon(icon_name, "#E2E8F0", 17))
        btn.setIconSize(QSize(17, 17))
        btn.setCheckable(True)
        btn.setFixedHeight(40)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        return btn

    def _show_page(self, index):
        self.pages.setCurrentIndex(index)
        for i, btn in enumerate(self.menu_buttons):
            btn.setChecked(i == index)
        self.topbar.set_section_title(self.NAV_ITEMS[index][0])
        self._refresh_all()

    def _refresh_all(self):
        rows = self.db.all_clients()
        connected = set(self.server.connected_names())

        blocked_map = self.db.get_blocked_domains("ALL")
        blocked_count = len([d for d, b in blocked_map.items() if b and d.lower().strip() != "__full_browser__"])
        usb_rows = self.db.all_usb_logs(limit=200)

        self.topbar.update_connected_count(len(connected))
        self.page_dash.update_data(rows, connected, blocked_sites_count=blocked_count, usb_count=len(usb_rows))
        self.page_power.update_data(rows, connected)
        self.page_blocker.update_pc_list(list(connected))
        self.page_pendrive.refresh_logs(rows=usb_rows)

        current_idx = self.pages.currentIndex()
        if current_idx == 4:
            self.page_messages.update_messages(self.db.all_messages(limit=100))
        elif current_idx == 5:
            self.page_logs.update_logs(self.db.all_logs(limit=200))

    def _send_broadcast(self, text):
        self.server.send_all(text)
        self._refresh_all()

    def _handle_shutdown(self, pc_name):
        reply = QMessageBox.question(
            self,
            "Confirm Remote Shutdown",
            f"Are you sure you want to shut down '{pc_name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        if self.server.send_shutdown(pc_name):
            QMessageBox.information(self, "Shutdown Sent", f"Shutdown command sent to '{pc_name}'.")
        else:
            QMessageBox.warning(self, "Client Offline", f"Computer '{pc_name}' is not currently connected.")
        self._refresh_all()

    def _on_server_event(self, event, data):
        if event == "started":
            self.statusBar().showMessage(f"Server listening on port {data.get('port')}")
        elif event == "error":
            msg = data.get("msg", "Unknown error")
            self.statusBar().showMessage(f"Server Error: {msg}")
            QMessageBox.warning(self, "Server Error", msg)
        elif event == "connected":
            pc_name = data.get("pc_name", "PC")
            self.statusBar().showMessage(f"{pc_name} connected")
            self.browser_blocker.sync_client_blocklist(pc_name)
            self._refresh_all()
        elif event == "disconnected":
            self.statusBar().showMessage(f"{data.get('pc_name', 'PC')} disconnected")
            self._refresh_all()
        elif event == "usb_detected":
            pc_name = data.get("pc_name", "PC")
            drive = data.get("drive", "Drive")
            self.statusBar().showMessage(f"USB Alert: Drive {drive} inserted on {pc_name}", 10000)
            self._refresh_all()
            QMessageBox.warning(
                self,
                "USB Device Detected",
                f"A removable USB drive was detected.\n\n"
                f"Computer: {pc_name}\n"
                f"Drive: {drive}\n\n"
                f"This event has been recorded in the security audit log.",
            )
        elif event in {"status", "msg_in", "msg_sent"}:
            self._refresh_all()

    def closeEvent(self, event):
        self.refresh_timer.stop()
        self.server.stop()
        event.accept()


if __name__ == "__main__":
    from login_app import main as login_main

    login_main()
