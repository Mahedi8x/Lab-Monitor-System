# LabGuard — Admin Server Dashboard

import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtCore import QBuffer, QByteArray, QIODevice, QObject, QPointF, QRectF, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QIcon, QImage, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFileDialog,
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

from auth import get_admin_profile, update_admin_avatar, update_admin_profile
from config import APP_NAME, DEFAULT_BLOCKED_SITES, SERVER_IP, SERVER_PORT, SERVER_TITLE, VERSION, resource_path
from server_backend import BrowserBlockerBackend, DatabaseManager, LabServer
from theme import THEME, apply_button_override, render_qss


# ══════════════════════════════════════════════════════════════
# MODERN CLEAN DESIGN SYSTEM (QSS — powered by theme.py)
# ══════════════════════════════════════════════════════════════

APP_STYLE = render_qss("""
QMainWindow, QDialog {
    background-color: @app_bg;
    color: @text_primary;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    font-size: 13px;
}

QWidget#CentralCanvas {
    background-color: @app_bg;
}

QWidget#PageCanvas {
    background-color: @app_bg;
}

QLabel {
    background-color: transparent;
    border: none;
    color: @text_primary;
}

/* ── Top Header Bar ─────────────────────────────────────── */
QFrame#TopBar {
    background-color: @topbar_bg;
    border-bottom: 1px solid @border;
    min-height: 58px;
    max-height: 58px;
}

QLabel#TopBarSection {
    font-size: 15px;
    font-weight: 700;
    color: @text_primary;
}

QLabel#VersionBadge {
    font-size: 11px;
    font-weight: 600;
    color: @text_label;
    background-color: @divider;
    border: 1px solid @border;
    border-radius: 5px;
    padding: 2px 8px;
}

QLabel#ClockBadge {
    font-size: 12px;
    font-weight: 500;
    color: @text_label;
    background-color: @app_bg;
    border: 1px solid @border;
    border-radius: 6px;
    padding: 4px 10px;
}

QLabel#OnlinePill {
    font-size: 12px;
    font-weight: 600;
    color: @accent_dark;
    background-color: @accent_light_bg;
    border: 1px solid @accent_light_border;
    border-radius: 14px;
    padding: 4px 12px;
}

QPushButton#AdminPill {
    background-color: @app_bg;
    color: @text_primary;
    border: 1px solid @border;
    border-radius: 6px;
    padding: 0 10px;
    font-size: 12px;
    font-weight: 600;
}

QPushButton#AdminPill:hover {
    background-color: @accent_hover_tint;
    border-color: @accent;
    color: @accent_dark;
}

/* ── Left Sidebar ───────────────────────────────────────── */
QFrame#Sidebar {
    background-color: @sidebar_bg;
    border-right: 1px solid @sidebar_border;
}

QFrame#SidebarBrand {
    background-color: transparent;
    border-bottom: 1px solid @sidebar_divider;
}

QLabel#BrandMark {
    background-color: @brand_fallback_bg;
    color: @text_white;
    border-radius: 8px;
    font-size: 15px;
    font-weight: 800;
}

QLabel#SidebarLogo {
    font-size: 14px;
    font-weight: 700;
    color: @text_white;
}

QLabel#SidebarSublogo {
    font-size: 11px;
    font-weight: 500;
    color: @sidebar_subtext;
}

QPushButton#NavBtn {
    color: @sidebar_text;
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
    color: @text_white;
}

QPushButton#NavBtn:checked {
    background-color: @sidebar_active_bg;
    color: @sidebar_active_text;
    font-weight: 600;
}

QPushButton#LogoutBtn {
    background-color: rgba(239, 68, 68, 0.12);
    color: @btn_logout_text;
    border: 1px solid rgba(239, 68, 68, 0.30);
    border-radius: 8px;
    padding: 0 14px;
    font-size: 13px;
    font-weight: 600;
    text-align: left;
}

QPushButton#LogoutBtn:hover {
    background-color: @btn_logout_hover_bg;
    border-color: @btn_logout_hover_bg;
    color: @text_white;
}

/* ── Page Typography & Cards ────────────────────────────── */
QLabel#PageTitle {
    font-size: 21px;
    font-weight: 700;
    color: @text_primary;
}

QLabel#SectionTitle {
    font-size: 14px;
    font-weight: 600;
    color: @text_primary;
}

QFrame#Card {
    background-color: @card_bg;
    border: 1px solid @border;
    border-radius: 10px;
}

QFrame#SubCard {
    background-color: @subcard_bg;
    border: 1px solid @border;
    border-radius: 8px;
}

QFrame#Divider {
    background-color: @divider;
    min-height: 1px;
    max-height: 1px;
    border: none;
}

QFrame#VDivider {
    background-color: @border;
    min-width: 1px;
    max-width: 1px;
    border: none;
}

/* ── Modern Tables ──────────────────────────────────────── */
QTableWidget {
    background-color: @card_bg;
    color: @text_primary;
    border: 1px solid @border;
    border-radius: 8px;
    gridline-color: transparent;
    selection-background-color: @divider;
    selection-color: @text_primary;
    outline: 0;
}

QTableWidget::item {
    border-bottom: 1px solid @divider;
    padding: 0px 12px;
}

QTableWidget::item:selected {
    background-color: @app_bg;
    color: @text_primary;
}

QHeaderView::section {
    background-color: @app_bg;
    color: @text_muted;
    padding: 10px 12px;
    border: none;
    border-bottom: 1px solid @border;
    font-weight: 600;
    font-size: 11px;
    text-transform: uppercase;
}

/* ── Inputs & ComboBox ──────────────────────────────────── */
QLineEdit {
    background-color: @card_bg;
    color: @text_primary;
    border: 1px solid @input_border;
    border-radius: 8px;
    padding: 0 12px;
    font-size: 13px;
}

QLineEdit:focus {
    border: 1.5px solid @accent;
}

QComboBox {
    background-color: @card_bg;
    color: @text_primary;
    border: 1px solid @input_border;
    border-radius: 8px;
    padding: 0 12px;
    font-size: 13px;
    font-weight: 500;
}

QComboBox:hover, QComboBox:focus {
    border: 1.5px solid @accent;
}

QComboBox::drop-down {
    border: none;
    width: 28px;
}

QComboBox QAbstractItemView {
    background-color: @card_bg;
    color: @text_primary;
    border: 1px solid @input_border;
    border-radius: 8px;
    selection-background-color: @accent_light_bg;
    selection-color: @accent_dark;
    padding: 4px;
    outline: 0;
}

/* ── Buttons ────────────────────────────────────────────── */
QPushButton#PrimaryBtn {
    background-color: @btn_primary_bg;
    color: @btn_primary_text;
    border: none;
    border-radius: 8px;
    padding: 0 16px;
    font-weight: 600;
    font-size: 13px;
}

QPushButton#PrimaryBtn:hover {
    background-color: @btn_primary_hover;
}

QPushButton#PrimaryBtn:disabled {
    background-color: @btn_disabled_bg;
    color: @btn_disabled_text;
}

QPushButton#SuccessBtn {
    background-color: @btn_success_bg;
    color: @btn_success_text;
    border: none;
    border-radius: 7px;
    padding: 0 14px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#SuccessBtn:hover {
    background-color: @btn_success_hover;
}

QPushButton#DangerBtn {
    background-color: @btn_danger_bg;
    color: @btn_danger_text;
    border: none;
    border-radius: 7px;
    padding: 0 14px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#DangerBtn:hover {
    background-color: @btn_danger_hover;
}

QPushButton#DangerBtn:disabled {
    background-color: @divider;
    color: @btn_disabled_text;
    border: 1px solid @border;
}

QPushButton#SecondaryBtn {
    background-color: @btn_secondary_bg;
    color: @btn_secondary_text;
    border: 1px solid @btn_secondary_border;
    border-radius: 8px;
    padding: 0 14px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#SecondaryBtn:hover {
    border-color: @accent;
    color: @accent_dark;
    background-color: @btn_secondary_hover_bg;
}

QPushButton#DangerOutlineBtn {
    background-color: @btn_danger_outline_bg;
    color: @btn_danger_outline_text;
    border: 1px solid @btn_danger_outline_border;
    border-radius: 8px;
    padding: 0 14px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#DangerOutlineBtn:hover {
    background-color: @btn_danger_outline_hover_bg;
    border-color: @btn_danger_outline_hover_border;
}

QPushButton#DangerOutlineBtn:disabled {
    background-color: @app_bg;
    color: @btn_disabled_text;
    border-color: @border;
}

/* ── Slim Scrollbar & StatusBar ─────────────────────────── */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background: @input_border;
    border-radius: 4px;
    min-height: 24px;
}

QScrollBar::handle:vertical:hover {
    background: @btn_disabled_text;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QStatusBar {
    background-color: @card_bg;
    color: @text_muted;
    border-top: 1px solid @border;
    font-size: 12px;
    padding: 2px 12px;
}
""")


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
    elif name == "power":
        p.drawLine(QPointF(10 * u, 2.8 * u), QPointF(10 * u, 9.5 * u))
        p.drawArc(QRectF(3.5 * u, 4.2 * u, 13 * u, 13 * u), 130 * 16, 280 * 16)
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
    elif name == "info":
        p.drawEllipse(QRectF(2.8 * u, 2.8 * u, 14.4 * u, 14.4 * u))
        p.drawLine(QPointF(10 * u, 9.2 * u), QPointF(10 * u, 14.2 * u))
        p.drawPoint(QPointF(10 * u, 6.4 * u))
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
# HELPER COMPONENTS, AVATAR & METRIC STRIP
# ══════════════════════════════════════════════════════════════

def make_circular_avatar(avatar_bytes, size=96, fallback_name="Admin"):
    """Render a crisp circular QPixmap from image bytes, or clean initial monogram fallback."""
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

    inset = 1.5 if size >= 48 else 0.5
    circle_rect = QRectF(inset, inset, size - 2 * inset, size - 2 * inset)
    clip = QPainterPath()
    clip.addEllipse(circle_rect)

    src_img = QImage()
    has_img = bool(avatar_bytes) and src_img.loadFromData(avatar_bytes)
    if has_img and not src_img.isNull():
        side = min(src_img.width(), src_img.height())
        cropped = src_img.copy(
            (src_img.width() - side) // 2,
            (src_img.height() - side) // 2,
            side,
            side,
        )
        scaled = cropped.scaled(
            size, size, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation
        )
        p.save()
        p.setClipPath(clip)
        p.drawImage(0, 0, scaled)
        p.restore()
        pen = QPen(QColor("#CBD5E1"))
        pen.setWidthF(1.5 if size >= 48 else 1.0)
        p.setPen(pen)
        p.drawEllipse(circle_rect)
    else:
        p.fillPath(clip, QColor("#ECFDF5"))
        pen = QPen(QColor("#A7F3D0"))
        pen.setWidthF(1.5 if size >= 48 else 1.0)
        p.setPen(pen)
        p.drawEllipse(circle_rect)

        parts = [w for w in (fallback_name or "A").strip().split() if w]
        initials = (parts[0][0] + parts[-1][0]).upper() if len(parts) >= 2 else (parts[0][0].upper() if parts else "A")
        font = QFont("Segoe UI", max(int(size * 0.34), 8), QFont.Weight.Bold)
        p.setFont(font)
        p.setPen(QColor("#059669"))
        p.drawText(circle_rect, Qt.AlignmentFlag.AlignCenter, initials)

    p.end()
    return pm


def image_file_to_png_bytes(file_path, size=256):
    """Load an image file, center-crop to square, resize to 256x256, and encode as PNG bytes."""
    img = QImage(file_path)
    if img.isNull():
        return None
    side = min(img.width(), img.height())
    cropped = img.copy(
        (img.width() - side) // 2,
        (img.height() - side) // 2,
        side,
        side,
    )
    scaled = cropped.scaled(
        size, size, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation
    )
    ba = QByteArray()
    buf = QBuffer(ba)
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    ok = scaled.save(buf, "PNG")
    buf.close()
    return bytes(ba.data()) if ok else None


class MetricCell(QWidget):
    """Single compact metric column inside the single-row Dashboard summary strip."""

    def __init__(self, title, value, color="#059669", icon_name=None, bg_accent=None, status_dot=False):
        super().__init__()
        self.setStyleSheet("background: transparent; border: none;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(5)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("font-size:12px; font-weight:500; color:#64748B;")

        val_row = QHBoxLayout()
        val_row.setContentsMargins(0, 0, 0, 0)
        val_row.setSpacing(8)

        if status_dot:
            dot = QLabel("●")
            dot.setStyleSheet(f"font-size:12px; color:{color};")
            val_row.addWidget(dot, alignment=Qt.AlignmentFlag.AlignVCenter)

        self.value_label = QLabel(str(value))
        self.value_label.setStyleSheet(f"font-size:22px; font-weight:700; color:{color};")
        val_row.addWidget(self.value_label, alignment=Qt.AlignmentFlag.AlignVCenter)

        if icon_name and bg_accent:
            badge = QFrame()
            badge.setFixedSize(26, 26)
            badge.setStyleSheet(f"QFrame {{ background-color: {bg_accent}; border-radius: 6px; border: none; }}")
            b_lay = QVBoxLayout(badge)
            b_lay.setContentsMargins(0, 0, 0, 0)
            ico_lbl = QLabel()
            ico_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ico_lbl.setPixmap(make_vector_icon(icon_name, color, 15).pixmap(15, 15))
            b_lay.addWidget(ico_lbl)
            val_row.addWidget(badge, alignment=Qt.AlignmentFlag.AlignVCenter)

        val_row.addStretch()
        lay.addWidget(title_lbl)
        lay.addLayout(val_row)

    def update_value(self, value):
        self.value_label.setText(str(value))


class TopBarWidget(QFrame):
    """Clean Modern Header Bar."""

    profile_clicked = pyqtSignal()

    def __init__(self, admin_info=None):
        super().__init__()
        self.setObjectName("TopBar")
        admin_info = admin_info or {"full_name": "Admin"}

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

        self.btn_admin = QPushButton()
        self.btn_admin.setObjectName("AdminPill")
        self.btn_admin.setFixedHeight(30)
        self.btn_admin.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_admin.clicked.connect(self.profile_clicked.emit)
        self.update_admin(admin_info)

        layout.addWidget(self.lbl_status, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.lbl_clock, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.btn_admin, alignment=Qt.AlignmentFlag.AlignVCenter)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_clock)
        self.timer.start(1000)
        self._update_clock()

    def update_admin(self, admin_info):
        name = (admin_info or {}).get("full_name", "Admin")
        avatar = (admin_info or {}).get("avatar")
        self.btn_admin.setText(f"  {name}")
        if avatar:
            pm = make_circular_avatar(avatar, size=20, fallback_name=name)
            self.btn_admin.setIcon(QIcon(pm))
            self.btn_admin.setIconSize(QSize(20, 20))
        else:
            self.btn_admin.setIcon(make_vector_icon("user", "#475569", 14))
            self.btn_admin.setIconSize(QSize(14, 14))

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

        self.title_label = QLabel(f"Welcome back, {self.admin_info.get('full_name', 'Admin')}")
        self.title_label.setObjectName("PageTitle")
        layout.addWidget(self.title_label)

        # Single-row horizontal metrics bar (exact theme colors preserved)
        strip_card = QFrame()
        strip_card.setObjectName("Card")
        strip_lay = QHBoxLayout(strip_card)
        strip_lay.setContentsMargins(6, 4, 6, 4)
        strip_lay.setSpacing(0)

        self.stat_total = MetricCell("Total Registered PCs", "0", THEME["status_info"])
        self.stat_online = MetricCell(
            "Online Computers", "0", THEME["status_online"], icon_name="activity", bg_accent=THEME["accent_light_bg"]
        )
        self.stat_offline = MetricCell("Offline Computers", "0", THEME["status_offline"])
        self.stat_blocker = MetricCell("Blocked Websites", "0", THEME["status_danger"])
        self.stat_usb = MetricCell("USB Detection Events", "0", THEME["status_warning"])
        self.stat_session = MetricCell("Server Status", "Active", THEME["status_online"], status_dot=True)

        cells = (
            self.stat_total,
            self.stat_online,
            self.stat_offline,
            self.stat_blocker,
            self.stat_usb,
            self.stat_session,
        )
        for idx, cell in enumerate(cells):
            if idx > 0:
                vdiv = QFrame()
                vdiv.setObjectName("VDivider")
                vdiv.setFixedSize(1, 44)
                strip_lay.addWidget(vdiv, alignment=Qt.AlignmentFlag.AlignVCenter)
            strip_lay.addWidget(cell, stretch=1)

        layout.addWidget(strip_card)

        table_card = QFrame()
        table_card.setObjectName("Card")
        card_lay = QVBoxLayout(table_card)
        card_lay.setContentsMargins(16, 14, 16, 16)
        card_lay.setSpacing(10)

        table_label = QLabel("Student PC Status Overview")
        table_label.setObjectName("SectionTitle")
        card_lay.addWidget(table_label)

        self.dash_table = QTableWidget(0, 5)
        self.dash_table.setHorizontalHeaderLabels(["Computer Name", "IP Address", "Status", "CPU Usage", "RAM Usage"])
        self.dash_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        _configure_table(self.dash_table)
        card_lay.addWidget(self.dash_table)
        layout.addWidget(table_card)

    def update_admin_name(self, full_name):
        self.title_label.setText(f"Welcome back, {full_name or 'Admin'}")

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
                status_item.setForeground(
                    QColor(THEME["status_online"]) if is_online else QColor(THEME["status_offline"])
                )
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

        title = QLabel("Browser and Website Control")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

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
        pc_label = QLabel("Target Student PC:")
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
        apply_button_override(self.btn_block_all, "block_all_sites_btn", font_size=12)

        self.btn_unblock_all = QPushButton("Unblock All Sites")
        self.btn_unblock_all.setObjectName("SecondaryBtn")
        self.btn_unblock_all.setFixedHeight(38)
        self.btn_unblock_all.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_unblock_all.clicked.connect(self._on_unblock_all_clicked)
        apply_button_override(self.btn_unblock_all, "unblock_all_sites_btn", font_size=12)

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

        self.lbl_browser_status = QLabel("Web Browsers: Unblocked (ALL)")
        self.lbl_browser_status.setStyleSheet(f"font-weight:600; font-size:13px; color:{THEME['status_online']};")

        self.btn_toggle_browser = QPushButton("Block All Browsers")
        self.btn_toggle_browser.setObjectName("DangerBtn")
        self.btn_toggle_browser.setFixedHeight(36)
        self.btn_toggle_browser.setMinimumWidth(190)
        self.btn_toggle_browser.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_toggle_browser.clicked.connect(self._on_toggle_full_browser_clicked)
        apply_button_override(self.btn_toggle_browser, "block_all_browsers_btn", radius=7, font_size=12)

        card_lay.addWidget(self.lbl_browser_status)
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
        apply_button_override(add_btn, "add_site_btn")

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
            self.lbl_browser_status.setStyleSheet(f"font-weight:600; font-size:13px; color:{THEME['status_danger']};")
            self.btn_toggle_browser.setText("Unblock All Browsers")
            self.btn_toggle_browser.setObjectName("SuccessBtn")
            self.btn_toggle_browser.setStyleSheet("")
        else:
            self.lbl_browser_status.setText(f"Web Browsers: Unblocked ({target_pc})")
            self.lbl_browser_status.setStyleSheet(f"font-weight:600; font-size:13px; color:{THEME['status_online']};")
            self.btn_toggle_browser.setText("Block All Browsers")
            self.btn_toggle_browser.setObjectName("DangerBtn")
            apply_button_override(self.btn_toggle_browser, "block_all_browsers_btn", radius=7, font_size=12)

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
            item_pc.setForeground(QColor(THEME["text_label"]))
            item_status = QTableWidgetItem(status_str)
            item_status.setForeground(
                QColor(THEME["status_danger"]) if is_blocked else QColor(THEME["status_online"])
            )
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
    """Remote Power Control Page."""

    def __init__(self, shutdown_callback, shutdown_all_callback, refresh_callback):
        super().__init__()
        self.setObjectName("PageCanvas")
        self.shutdown_cb = shutdown_callback
        self.shutdown_all_cb = shutdown_all_callback
        self.refresh_cb = refresh_callback
        self._last_structure = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Power Control")
        title.setObjectName("PageTitle")
        header.addWidget(title)
        header.addStretch()

        self.btn_shutdown_all = QPushButton("Shut Down All")
        self.btn_shutdown_all.setObjectName("DangerBtn")
        self.btn_shutdown_all.setFixedHeight(36)
        self.btn_shutdown_all.setMinimumWidth(140)
        self.btn_shutdown_all.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_shutdown_all.setEnabled(False)
        self.btn_shutdown_all.clicked.connect(self.shutdown_all_cb)
        apply_button_override(self.btn_shutdown_all, "shutdown_all_btn", radius=7, font_size=12)
        header.addWidget(self.btn_shutdown_all)
        layout.addLayout(header)

        card = QFrame()
        card.setObjectName("Card")
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(16, 14, 16, 16)
        card_lay.setSpacing(10)

        sec_lbl = QLabel("Registered Student PCs")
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
        self.btn_shutdown_all.setEnabled(len(connected_set) > 0)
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
                items[2].setForeground(
                    QColor(THEME["status_online"]) if is_online else QColor(THEME["status_offline"])
                )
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

        title = QLabel("USB Security Control")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        card = QFrame()
        card.setObjectName("Card")
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(16, 14, 16, 16)
        card_lay.setSpacing(12)

        top_bar = QHBoxLayout()
        self.lbl_count = QLabel("Total USB Detections: 0")
        self.lbl_count.setStyleSheet(f"font-weight:600; font-size:13px; color:{THEME['accent_dark']};")

        btn_refresh = QPushButton("Refresh Logs")
        btn_refresh.setObjectName("SecondaryBtn")
        btn_refresh.setFixedHeight(34)
        btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_refresh.clicked.connect(lambda: self.refresh_logs(force=True))
        apply_button_override(btn_refresh, "refresh_usb_btn", font_size=12)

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
            item_time.setForeground(QColor(THEME["text_muted"]))
            item_pc = QTableWidgetItem(pc_str)
            item_pc.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
            item_action = QTableWidgetItem(action_str)
            item_action.setForeground(QColor(THEME["status_warning_dark"]))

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

        title = QLabel("Messages and Announcements")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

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
        apply_button_override(send_btn, "send_broadcast_btn")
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

        title = QLabel("Activity Logs")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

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


class ProfilePage(QWidget):
    """Admin Profile Management Page (photo upload and profile editing)."""

    profile_updated = pyqtSignal(dict)

    def __init__(self, admin_info):
        super().__init__()
        self.setObjectName("PageCanvas")
        self.admin_info = dict(admin_info or {})
        self._build_ui()
        self._populate()

    @staticmethod
    def _field_label(text):
        lbl = QLabel(text)
        lbl.setStyleSheet("color:#475569; font-size:12px; font-weight:600;")
        return lbl

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        title = QLabel("Admin Profile")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        content_row = QHBoxLayout()
        content_row.setSpacing(16)

        # Left Card: Profile Photo & Summary
        left_card = QFrame()
        left_card.setObjectName("Card")
        left_card.setFixedWidth(290)
        l_lay = QVBoxLayout(left_card)
        l_lay.setContentsMargins(22, 24, 22, 22)
        l_lay.setSpacing(10)

        self.avatar_lbl = QLabel()
        self.avatar_lbl.setFixedSize(116, 116)
        self.avatar_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        l_lay.addWidget(self.avatar_lbl, alignment=Qt.AlignmentFlag.AlignHCenter)
        l_lay.addSpacing(4)

        self.lbl_name = QLabel("Admin")
        self.lbl_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_name.setStyleSheet("font-size:16px; font-weight:700; color:#0F172A;")
        self.lbl_name.setWordWrap(True)

        self.lbl_handle = QLabel("@admin")
        self.lbl_handle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_handle.setStyleSheet("font-size:12px; font-weight:500; color:#64748B;")

        self.lbl_role = QLabel("")
        self.lbl_role.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_role.setStyleSheet("font-size:12px; font-weight:600; color:#059669;")
        self.lbl_role.setWordWrap(True)

        l_lay.addWidget(self.lbl_name)
        l_lay.addWidget(self.lbl_handle)
        l_lay.addWidget(self.lbl_role)
        l_lay.addSpacing(10)

        self.btn_upload = QPushButton("Upload Photo")
        self.btn_upload.setObjectName("PrimaryBtn")
        self.btn_upload.setFixedHeight(38)
        self.btn_upload.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_upload.clicked.connect(self._on_upload_photo)
        apply_button_override(self.btn_upload, "upload_photo_btn")

        self.btn_remove = QPushButton("Remove Photo")
        self.btn_remove.setObjectName("DangerOutlineBtn")
        self.btn_remove.setFixedHeight(36)
        self.btn_remove.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_remove.clicked.connect(self._on_remove_photo)
        apply_button_override(self.btn_remove, "remove_photo_btn", font_size=12)

        l_lay.addWidget(self.btn_upload)
        l_lay.addWidget(self.btn_remove)
        l_lay.addStretch()

        # Right Card: Editable Details & Password
        right_card = QFrame()
        right_card.setObjectName("Card")
        r_lay = QVBoxLayout(right_card)
        r_lay.setContentsMargins(22, 20, 22, 20)
        r_lay.setSpacing(14)

        sec_details = QLabel("Profile Details")
        sec_details.setObjectName("SectionTitle")
        r_lay.addWidget(sec_details)

        form_grid = QGridLayout()
        form_grid.setHorizontalSpacing(14)
        form_grid.setVerticalSpacing(10)

        self.inp_full_name = QLineEdit()
        self.inp_full_name.setFixedHeight(38)
        self.inp_full_name.setPlaceholderText("Full Name")

        self.inp_username = QLineEdit()
        self.inp_username.setFixedHeight(38)
        self.inp_username.setPlaceholderText("Username")

        self.inp_designation = QLineEdit()
        self.inp_designation.setFixedHeight(38)
        self.inp_designation.setPlaceholderText("e.g. Lab Instructor")

        self.inp_department = QLineEdit()
        self.inp_department.setFixedHeight(38)
        self.inp_department.setPlaceholderText("Department of CSE")

        self.inp_email = QLineEdit()
        self.inp_email.setFixedHeight(38)
        self.inp_email.setPlaceholderText("name@hstu.ac.bd")

        self.inp_phone = QLineEdit()
        self.inp_phone.setFixedHeight(38)
        self.inp_phone.setPlaceholderText("Phone Number")

        form_grid.addWidget(self._field_label("Full Name"), 0, 0)
        form_grid.addWidget(self._field_label("Username"), 0, 1)
        form_grid.addWidget(self.inp_full_name, 1, 0)
        form_grid.addWidget(self.inp_username, 1, 1)

        form_grid.addWidget(self._field_label("Designation"), 2, 0)
        form_grid.addWidget(self._field_label("Department"), 2, 1)
        form_grid.addWidget(self.inp_designation, 3, 0)
        form_grid.addWidget(self.inp_department, 3, 1)

        form_grid.addWidget(self._field_label("Email"), 4, 0)
        form_grid.addWidget(self._field_label("Phone"), 4, 1)
        form_grid.addWidget(self.inp_email, 5, 0)
        form_grid.addWidget(self.inp_phone, 5, 1)
        r_lay.addLayout(form_grid)

        div = QFrame()
        div.setObjectName("Divider")
        r_lay.addWidget(div)

        sec_pw = QLabel("Change Password")
        sec_pw.setObjectName("SectionTitle")
        r_lay.addWidget(sec_pw)

        pw_grid = QGridLayout()
        pw_grid.setHorizontalSpacing(14)
        pw_grid.setVerticalSpacing(8)

        self.inp_cur_pw = QLineEdit()
        self.inp_cur_pw.setFixedHeight(38)
        self.inp_cur_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.inp_cur_pw.setPlaceholderText("Current password")

        self.inp_new_pw = QLineEdit()
        self.inp_new_pw.setFixedHeight(38)
        self.inp_new_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.inp_new_pw.setPlaceholderText("New password")

        self.inp_confirm_pw = QLineEdit()
        self.inp_confirm_pw.setFixedHeight(38)
        self.inp_confirm_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.inp_confirm_pw.setPlaceholderText("Confirm new password")

        pw_grid.addWidget(self._field_label("Current Password"), 0, 0)
        pw_grid.addWidget(self._field_label("New Password"), 0, 1)
        pw_grid.addWidget(self._field_label("Confirm Password"), 0, 2)
        pw_grid.addWidget(self.inp_cur_pw, 1, 0)
        pw_grid.addWidget(self.inp_new_pw, 1, 1)
        pw_grid.addWidget(self.inp_confirm_pw, 1, 2)
        r_lay.addLayout(pw_grid)

        self.status_banner = QLabel()
        self.status_banner.setWordWrap(True)
        self.status_banner.hide()
        r_lay.addWidget(self.status_banner)

        action_row = QHBoxLayout()
        action_row.addStretch()
        self.btn_save = QPushButton("Save Changes")
        self.btn_save.setObjectName("PrimaryBtn")
        self.btn_save.setFixedHeight(38)
        self.btn_save.setMinimumWidth(140)
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.clicked.connect(self._on_save_profile)
        apply_button_override(self.btn_save, "save_profile_btn")
        action_row.addWidget(self.btn_save)
        r_lay.addLayout(action_row)
        r_lay.addStretch()

        content_row.addWidget(left_card)
        content_row.addWidget(right_card, stretch=1)
        layout.addLayout(content_row)
        layout.addStretch()

    def _show_status(self, ok, msg):
        self.status_banner.setText(msg)
        if ok:
            self.status_banner.setStyleSheet(
                f"color:{THEME['accent_dark']}; font-size:12px; font-weight:500;"
                f"background:{THEME['accent_light_bg']}; border:1px solid {THEME['accent_light_border']};"
                "border-radius:6px; padding:8px 12px;"
            )
        else:
            self.status_banner.setStyleSheet(
                f"color:{THEME['alert_error_text']}; font-size:12px; font-weight:500;"
                f"background:{THEME['alert_error_bg']}; border:1px solid {THEME['alert_error_border']};"
                "border-radius:6px; padding:8px 12px;"
            )
        self.status_banner.show()

    def _populate(self):
        name = self.admin_info.get("full_name") or "Admin"
        username = self.admin_info.get("username") or ""
        designation = self.admin_info.get("designation") or ""
        department = self.admin_info.get("department") or "Department of CSE"
        email = self.admin_info.get("email") or ""
        phone = self.admin_info.get("phone") or ""
        avatar = self.admin_info.get("avatar")

        self.avatar_lbl.setPixmap(make_circular_avatar(avatar, size=112, fallback_name=name))
        self.lbl_name.setText(name)
        self.lbl_handle.setText(f"@{username}" if username else "")
        self.lbl_role.setText(designation if designation else department)
        self.btn_remove.setEnabled(bool(avatar))

        self.inp_full_name.setText(name)
        self.inp_username.setText(username)
        self.inp_designation.setText(designation)
        self.inp_department.setText(department)
        self.inp_email.setText(email)
        self.inp_phone.setText(phone)

    def _on_upload_photo(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Profile Picture",
            "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)",
        )
        if not path:
            return
        png_bytes = image_file_to_png_bytes(path, size=256)
        if not png_bytes:
            self._show_status(False, "Could not read the selected image file.")
            return

        admin_id = self.admin_info.get("id")
        if admin_id:
            ok, msg = update_admin_avatar(admin_id, png_bytes)
            if not ok:
                self._show_status(False, msg)
                return
        self.admin_info["avatar"] = png_bytes
        self._populate()
        self._show_status(True, "Profile photo updated.")
        self.profile_updated.emit(dict(self.admin_info))

    def _on_remove_photo(self):
        admin_id = self.admin_info.get("id")
        if admin_id:
            ok, msg = update_admin_avatar(admin_id, None)
            if not ok:
                self._show_status(False, msg)
                return
        self.admin_info["avatar"] = None
        self._populate()
        self._show_status(True, "Profile photo removed.")
        self.profile_updated.emit(dict(self.admin_info))

    def _on_save_profile(self):
        self.status_banner.hide()
        new_pw = self.inp_new_pw.text()
        confirm_pw = self.inp_confirm_pw.text()
        if new_pw and new_pw != confirm_pw:
            self._show_status(False, "New password and confirmation do not match.")
            return

        admin_id = self.admin_info.get("id")
        if not admin_id:
            self._show_status(False, "Sign in with a registered admin account to save changes.")
            return

        ok, msg, updated = update_admin_profile(
            admin_id=admin_id,
            full_name=self.inp_full_name.text(),
            username=self.inp_username.text(),
            email=self.inp_email.text(),
            designation=self.inp_designation.text(),
            department=self.inp_department.text(),
            phone=self.inp_phone.text(),
            current_password=self.inp_cur_pw.text(),
            new_password=new_pw,
        )
        if ok:
            self.admin_info.update(updated)
            self.inp_cur_pw.clear()
            self.inp_new_pw.clear()
            self.inp_confirm_pw.clear()
            self._populate()
            self._show_status(True, msg)
            self.profile_updated.emit(dict(self.admin_info))
        else:
            self._show_status(False, msg)


class InfoPage(QWidget):
    """System Information Page."""

    def __init__(self):
        super().__init__()
        self.setObjectName("PageCanvas")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        title = QLabel("Info")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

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
            ("Software Name", f"{APP_NAME} — Real-Time Lab Supervision & Control"),
            ("Institution", "Hajee Mohammad Danesh Science and Technology University (HSTU)"),
            ("Department", "Computer Science and Engineering (CSE)"),
            ("Software Version", f"v{VERSION}"),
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
        ("Power Control", "power"),
        ("Browser Control", "globe"),
        ("USB Control", "shield"),
        ("Messages", "message"),
        ("Activity Logs", "logs"),
        ("Admin Profile", "user"),
        ("Info", "info"),
    )

    def __init__(self, admin_info=None):
        super().__init__()
        self.admin_info = dict(admin_info or {"full_name": "Admin"})

        self.db = DatabaseManager()
        if self.admin_info.get("id"):
            fresh = get_admin_profile(self.admin_info["id"])
            if fresh:
                self.admin_info.update(fresh)
        self.server = LabServer(db_manager=self.db)
        self.browser_blocker = BrowserBlockerBackend(db_manager=self.db, network_server=self.server)

        self.signals = ServerSignals()
        self.signals.event.connect(self._on_server_event)
        self.server.set_callback(lambda ev, data: self.signals.event.emit(ev, data or {}))

        self.setWindowTitle(SERVER_TITLE)
        self.setMinimumSize(1200, 760)
        self.setStyleSheet(APP_STYLE)
        self._logo_path = resource_path(os.path.join("assets", "hstu_lab_logo.png"))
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
            brand_mark = QLabel("L")
            brand_mark.setObjectName("BrandMark")
            brand_mark.setFixedSize(34, 34)
            brand_mark.setAlignment(Qt.AlignmentFlag.AlignCenter)

        brand_text = QVBoxLayout()
        brand_text.setSpacing(1)
        logo = QLabel(APP_NAME)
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
        logout_btn.setIcon(make_vector_icon("logout", THEME["btn_logout_text"], 16))
        logout_btn.setIconSize(QSize(16, 16))
        logout_btn.setFixedHeight(40)
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.clicked.connect(self.close)
        apply_button_override(logout_btn, "exit_dashboard_btn")
        sidebar_layout.addWidget(logout_btn)

        # Right Main Column (TopBar + Pages Stack)
        right_col = QWidget()
        right_col.setObjectName("CentralCanvas")
        right_vbox = QVBoxLayout(right_col)
        right_vbox.setContentsMargins(0, 0, 0, 0)
        right_vbox.setSpacing(0)

        self.topbar = TopBarWidget(admin_info=self.admin_info)
        self.topbar.profile_clicked.connect(lambda: self._show_page(6))
        right_vbox.addWidget(self.topbar)

        self.pages = QStackedWidget()
        self.page_dash = DashboardPage(admin_info=self.admin_info)
        self.page_power = PowerPage(
            shutdown_callback=self._handle_shutdown,
            shutdown_all_callback=self._handle_shutdown_all,
            refresh_callback=self._refresh_all,
        )
        self.page_blocker = BrowserBlockerPage(blocker_backend=self.browser_blocker, db_manager=self.db)
        self.page_pendrive = PendrivePage(db_manager=self.db)
        self.page_messages = MessagesPage(broadcast_callback=self._send_broadcast)
        self.page_logs = LogsPage()
        self.page_profile = ProfilePage(admin_info=self.admin_info)
        self.page_profile.profile_updated.connect(self._on_profile_updated)
        self.page_info = InfoPage()

        self.pages.addWidget(self.page_dash)
        self.pages.addWidget(self.page_power)
        self.pages.addWidget(self.page_blocker)
        self.pages.addWidget(self.page_pendrive)
        self.pages.addWidget(self.page_messages)
        self.pages.addWidget(self.page_logs)
        self.pages.addWidget(self.page_profile)
        self.pages.addWidget(self.page_info)

        right_vbox.addWidget(self.pages)

        root_hbox.addWidget(self.sidebar)
        root_hbox.addWidget(right_col)
        self._show_page(0)

    def _on_profile_updated(self, updated_info):
        self.admin_info.update(updated_info)
        self.topbar.update_admin(self.admin_info)
        self.page_dash.update_admin_name(self.admin_info.get("full_name", "Admin"))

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

    def _handle_shutdown_all(self):
        connected = self.server.connected_names()
        if not connected:
            QMessageBox.warning(self, "No Clients Online", "No lab computers are currently connected.")
            return

        reply = QMessageBox.question(
            self,
            "Confirm Shut Down All",
            f"Are you sure you want to shut down all {len(connected)} connected PC(s)?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        sent = self.server.send_shutdown_all()
        if sent:
            QMessageBox.information(self, "Shutdown Sent", f"Shutdown command sent to {len(sent)} connected PC(s).")
        else:
            QMessageBox.warning(self, "Shutdown Failed", "Unable to reach any connected computers.")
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
