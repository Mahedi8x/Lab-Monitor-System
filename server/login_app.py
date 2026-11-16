"""
==============================================================
  File: server/login_app.py
  Purpose: HSTU Admin Login + Registration Window
  Entry Point: python server/login_app.py
==============================================================
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from auth import login_admin, register_admin
from config import VERSION


def _make_icon(name, color_hex="#64748B", size=16):
    """Draw crisp geometric monochrome vector icons using QPainter."""
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    pen = QPen(QColor(color_hex))
    pen.setWidthF(1.6)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)

    u = float(size) / 20.0
    if name == "user":
        p.drawEllipse(QRectF(7 * u, 3 * u, 6 * u, 6 * u))
        path = QPainterPath()
        path.moveTo(4 * u, 17 * u)
        path.cubicTo(4 * u, 12.8 * u, 16 * u, 12.8 * u, 16 * u, 17 * u)
        p.drawPath(path)
    elif name == "lock":
        p.drawRoundedRect(QRectF(4.5 * u, 9 * u, 11 * u, 8 * u), 1.6 * u, 1.6 * u)
        path = QPainterPath()
        path.moveTo(7 * u, 9 * u)
        path.lineTo(7 * u, 6.5 * u)
        path.cubicTo(7 * u, 3.8 * u, 13 * u, 3.8 * u, 13 * u, 6.5 * u)
        path.lineTo(13 * u, 9 * u)
        p.drawPath(path)
    elif name == "id":
        p.drawRoundedRect(QRectF(2.5 * u, 4 * u, 15 * u, 12 * u), 1.8 * u, 1.8 * u)
        p.drawLine(QPointF(6 * u, 8.5 * u), QPointF(14 * u, 8.5 * u))
        p.drawLine(QPointF(6 * u, 12 * u), QPointF(11.5 * u, 12 * u))
    elif name == "eye":
        path = QPainterPath()
        path.moveTo(2.5 * u, 10 * u)
        path.cubicTo(6 * u, 4.8 * u, 14 * u, 4.8 * u, 17.5 * u, 10 * u)
        path.cubicTo(14 * u, 15.2 * u, 6 * u, 15.2 * u, 2.5 * u, 10 * u)
        p.drawPath(path)
        p.drawEllipse(QRectF(8 * u, 8 * u, 4 * u, 4 * u))
    elif name == "eye_off":
        path = QPainterPath()
        path.moveTo(2.5 * u, 10 * u)
        path.cubicTo(6 * u, 4.8 * u, 14 * u, 4.8 * u, 17.5 * u, 10 * u)
        path.cubicTo(14 * u, 15.2 * u, 6 * u, 15.2 * u, 2.5 * u, 10 * u)
        p.drawPath(path)
        p.drawLine(QPointF(3.5 * u, 16.5 * u), QPointF(16.5 * u, 3.5 * u))

    p.end()
    return QIcon(pm)


# ══════════════════════════════════════════════════════════
#  HELPER WIDGETS
# ══════════════════════════════════════════════════════════

class ModernInput(QFrame):
    """Clean bordered input field with vector icon and optional password toggle."""

    def __init__(self, placeholder, icon_name="", password=False):
        super().__init__()
        self.setFixedHeight(44)
        self.setObjectName("ModernInput")
        self.setStyleSheet(
            """
            QFrame#ModernInput {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
            }
            QFrame#ModernInput:hover {
                border: 1px solid #059669;
            }
            """
        )
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 0, 10, 0)
        lay.setSpacing(10)

        if icon_name:
            ico = QLabel()
            ico.setStyleSheet("background:transparent; border:none;")
            ico.setPixmap(_make_icon(icon_name, "#64748B", 16).pixmap(16, 16))
            lay.addWidget(ico)

        self.field = QLineEdit()
        self.field.setPlaceholderText(placeholder)
        if password:
            self.field.setEchoMode(QLineEdit.EchoMode.Password)
        self.field.setStyleSheet(
            """
            QLineEdit {
                background: transparent;
                border: none;
                color: #0F172A;
                font-size: 13px;
                font-family: 'Segoe UI';
            }
            """
        )
        lay.addWidget(self.field)

        if password:
            self._hidden = True
            self.toggle_btn = QPushButton()
            self.toggle_btn.setFixedSize(28, 28)
            self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self.toggle_btn.setIcon(_make_icon("eye", "#64748B", 16))
            self.toggle_btn.setIconSize(QSize(16, 16))
            self.toggle_btn.setStyleSheet(
                "QPushButton{background:transparent;border:none;border-radius:6px;}"
                "QPushButton:hover{background:#F1F5F9;}"
            )
            self.toggle_btn.clicked.connect(self._toggle_visibility)
            lay.addWidget(self.toggle_btn)

    def _toggle_visibility(self):
        self._hidden = not self._hidden
        self.field.setEchoMode(
            QLineEdit.EchoMode.Password if self._hidden else QLineEdit.EchoMode.Normal
        )
        self.toggle_btn.setIcon(_make_icon("eye" if self._hidden else "eye_off", "#64748B", 16))

    def text(self):
        return self.field.text()

    def clear(self):
        self.field.clear()

    def setFocus(self):
        self.field.setFocus()

    def returnPressed_connect(self, fn):
        self.field.returnPressed.connect(fn)


class AcademicFrame(QFrame):
    """Deep slate-emerald branding panel with rounded left corners."""

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setClipRect(self.rect())
        r = QRectF(0, 0, self.width() + 20, self.height())
        path = QPainterPath()
        path.addRoundedRect(r, 14, 14)
        grad = QLinearGradient(0, 0, self.width(), self.height())
        grad.setColorAt(0.0, QColor("#0B231D"))
        grad.setColorAt(1.0, QColor("#0F3128"))
        p.fillPath(path, grad)


class LightFrame(QFrame):
    """Pure white card panel with rounded right corners."""

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setClipRect(self.rect())
        r = QRectF(-20, 0, self.width() + 20, self.height())
        path = QPainterPath()
        path.addRoundedRect(r, 14, 14)
        p.fillPath(path, QColor("#FFFFFF"))


class ActionButton(QPushButton):
    """Primary action button."""

    def __init__(self, text):
        super().__init__(text)
        self.setFixedHeight(44)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(
            """
            QPushButton {
                background-color: #059669;
                color: #FFFFFF;
                border: none;
                border-radius: 8px;
                font-size: 13px;
                font-weight: 600;
                font-family: 'Segoe UI';
            }
            QPushButton:hover {
                background-color: #047857;
            }
            QPushButton:pressed {
                background-color: #065F46;
            }
            QPushButton:disabled {
                background-color: #94A3B8;
            }
            """
        )


class StatusLabel(QLabel):
    """Inline error/success banner under form."""

    def show_error(self, msg):
        self.setText(msg)
        self.setWordWrap(True)
        self.setStyleSheet(
            "color:#B91C1C; font-size:12px; font-weight:500; font-family:'Segoe UI';"
            "background:#FEF2F2; border:1px solid #FECACA; border-radius:6px; padding:8px 12px;"
        )
        self.show()

    def show_success(self, msg):
        self.setText(msg)
        self.setWordWrap(True)
        self.setStyleSheet(
            "color:#047857; font-size:12px; font-weight:500; font-family:'Segoe UI';"
            "background:#ECFDF5; border:1px solid #A7F3D0; border-radius:6px; padding:8px 12px;"
        )
        self.show()


def _field_label(text):
    lbl = QLabel(text)
    lbl.setStyleSheet("color:#334155; font-size:12px; font-weight:600; background:transparent; border:none;")
    return lbl


# ══════════════════════════════════════════════════════════
#  LOGIN PANEL
# ══════════════════════════════════════════════════════════

class LoginPanel(QWidget):
    switch_to_register = pyqtSignal()
    login_success = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(self)
        lay.setSpacing(10)
        lay.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Admin Sign In")
        title.setFont(QFont("Segoe UI", 19, QFont.Weight.Bold))
        title.setStyleSheet("color:#0F172A;")

        subtitle = QLabel("Sign in to access the HSTU Lab Monitor dashboard.")
        subtitle.setStyleSheet("color:#64748B; font-size:12px;")

        lay.addWidget(title)
        lay.addWidget(subtitle)
        lay.addSpacing(10)

        self.inp_user = ModernInput("Enter admin username", "user")
        self.inp_pass = ModernInput("Enter password", "lock", password=True)

        lay.addWidget(_field_label("Username"))
        lay.addWidget(self.inp_user)
        lay.addSpacing(4)
        lay.addWidget(_field_label("Password"))
        lay.addWidget(self.inp_pass)
        lay.addSpacing(2)

        self.status = StatusLabel()
        self.status.hide()
        lay.addWidget(self.status)

        self.btn_login = ActionButton("Sign In")
        self.btn_login.clicked.connect(self._do_login)
        self.inp_pass.returnPressed_connect(self._do_login)
        self.inp_user.returnPressed_connect(self._do_login)
        lay.addSpacing(4)
        lay.addWidget(self.btn_login)
        lay.addSpacing(6)

        bottom = QHBoxLayout()
        lbl = QLabel("Need a new admin account?")
        lbl.setStyleSheet("color:#64748B; font-size:12px;")

        btn_reg = QPushButton("Create account")
        btn_reg.setStyleSheet(
            "QPushButton{background:transparent;border:none;"
            "color:#059669;font-size:12px;font-weight:600;padding:0 4px;}"
            "QPushButton:hover{color:#047857;text-decoration:underline;}"
        )
        btn_reg.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_reg.clicked.connect(self.switch_to_register)

        bottom.addWidget(lbl)
        bottom.addWidget(btn_reg)
        bottom.addStretch()
        lay.addLayout(bottom)
        lay.addStretch()

    def _do_login(self):
        self.status.hide()
        self.btn_login.setText("Signing in...")
        self.btn_login.setEnabled(False)
        QTimer.singleShot(80, self._perform_login)

    def _perform_login(self):
        ok, msg, admin = login_admin(self.inp_user.text(), self.inp_pass.text())
        self.btn_login.setText("Sign In")
        self.btn_login.setEnabled(True)
        if ok:
            self.status.show_success(msg)
            QTimer.singleShot(350, lambda: self.login_success.emit(admin))
        else:
            self.status.show_error(msg)
            self.inp_pass.clear()


# ══════════════════════════════════════════════════════════
#  REGISTER PANEL
# ══════════════════════════════════════════════════════════

class RegisterPanel(QWidget):
    switch_to_login = pyqtSignal()
    register_success = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(self)
        lay.setSpacing(8)
        lay.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Create Admin Account")
        title.setFont(QFont("Segoe UI", 19, QFont.Weight.Bold))
        title.setStyleSheet("color:#0F172A;")

        subtitle = QLabel("Register a new administrator for HSTU CSE Lab Monitor.")
        subtitle.setStyleSheet("color:#64748B; font-size:12px;")

        lay.addWidget(title)
        lay.addWidget(subtitle)
        lay.addSpacing(6)

        self.inp_name = ModernInput("Full Name (e.g. Asrad Sir)", "id")
        self.inp_user = ModernInput("Username (min 3 chars)", "user")
        self.inp_pass = ModernInput("Password (min 4 chars)", "lock", password=True)
        self.inp_confirm = ModernInput("Confirm Password", "lock", password=True)
        self.inp_confirm.returnPressed_connect(self._do_register)

        lay.addWidget(self.inp_name)
        lay.addWidget(self.inp_user)
        lay.addWidget(self.inp_pass)
        lay.addWidget(self.inp_confirm)

        self.status = StatusLabel()
        self.status.hide()
        lay.addWidget(self.status)

        self.btn_reg = ActionButton("Create Account")
        self.btn_reg.clicked.connect(self._do_register)
        lay.addSpacing(4)
        lay.addWidget(self.btn_reg)

        bottom = QHBoxLayout()
        lbl = QLabel("Already have an account?")
        lbl.setStyleSheet("color:#64748B; font-size:12px;")

        btn_log = QPushButton("Sign In")
        btn_log.setStyleSheet(
            "QPushButton{background:transparent;border:none;"
            "color:#059669;font-size:12px;font-weight:600;padding:0 4px;}"
            "QPushButton:hover{color:#047857;text-decoration:underline;}"
        )
        btn_log.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_log.clicked.connect(self.switch_to_login)

        bottom.addWidget(lbl)
        bottom.addWidget(btn_log)
        bottom.addStretch()
        lay.addLayout(bottom)
        lay.addStretch()

    def _do_register(self):
        self.status.hide()
        p1 = self.inp_pass.text()
        p2 = self.inp_confirm.text()
        if p1 != p2:
            self.status.show_error("Passwords do not match.")
            return

        self.btn_reg.setText("Creating account...")
        self.btn_reg.setEnabled(False)
        QTimer.singleShot(80, self._perform_register)

    def _perform_register(self):
        ok, msg = register_admin(
            self.inp_name.text(),
            self.inp_user.text(),
            self.inp_pass.text(),
        )
        self.btn_reg.setText("Create Account")
        self.btn_reg.setEnabled(True)
        if ok:
            self.status.show_success(msg)
            for f in (self.inp_name, self.inp_user, self.inp_pass, self.inp_confirm):
                f.clear()
            QTimer.singleShot(1100, self.register_success.emit)
        else:
            self.status.show_error(msg)


# ══════════════════════════════════════════════════════════
#  MAIN LOGIN WINDOW
# ══════════════════════════════════════════════════════════

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"HSTU Lab Monitor — Admin Sign In")
        self.setFixedSize(860, 520)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self._logo_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "assets",
            "hstu_lab_logo.png",
        )
        if os.path.exists(self._logo_path):
            self.setWindowIcon(QIcon(self._logo_path))

        self._drag_pos = None
        self._build_ui()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # LEFT: Academic HSTU Branding Panel
        left = AcademicFrame()
        left.setFixedWidth(330)
        left_lay = QVBoxLayout(left)
        left_lay.setContentsMargins(34, 34, 34, 32)
        left_lay.setSpacing(0)

        if os.path.exists(self._logo_path):
            badge = QLabel()
            badge.setFixedSize(68, 68)
            badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            badge.setStyleSheet("background:transparent; border:none;")
            pm = QPixmap(self._logo_path).scaled(
                68, 68, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            badge.setPixmap(pm)
        else:
            badge = QLabel("H")
            badge.setFixedSize(44, 44)
            badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            badge.setStyleSheet(
                "background-color:#10B981; color:#FFFFFF; border-radius:10px; font-size:20px; font-weight:800;"
            )
        left_lay.addWidget(badge)
        left_lay.addSpacing(18)

        app_name = QLabel("HSTU Lab Monitor")
        app_name.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        app_name.setStyleSheet("color:#FFFFFF; background:transparent;")

        tagline = QLabel(
            "Hajee Mohammad Danesh Science\nand Technology University\n\nDepartment of CSE"
        )
        tagline.setStyleSheet("color:#A7F3D0; font-size:12px; background:transparent;")
        tagline.setWordWrap(True)

        left_lay.addWidget(app_name)
        left_lay.addSpacing(8)
        left_lay.addWidget(tagline)
        left_lay.addStretch()

        for feat in (
            "Real-time Workstation Telemetry",
            "Browser and Website Access Control",
            "USB Storage Security Alerts",
            "Broadcast Messaging and Audit Logs",
        ):
            row = QHBoxLayout()
            row.setSpacing(8)
            dot = QLabel("●")
            dot.setStyleSheet("color:#10B981; font-size:8px; background:transparent;")
            dot.setFixedWidth(12)
            lbl = QLabel(feat)
            lbl.setStyleSheet("color:#E2E8F0; font-size:12px; font-weight:500; background:transparent;")
            row.addWidget(dot)
            row.addWidget(lbl)
            row.addStretch()
            left_lay.addLayout(row)
            left_lay.addSpacing(8)

        left_lay.addSpacing(18)
        ver = QLabel(f"Version {VERSION}")
        ver.setStyleSheet("color:#64748B; font-size:11px; font-weight:600; background:transparent;")
        left_lay.addWidget(ver)

        # RIGHT: Form Panel
        right = LightFrame()
        right_lay = QVBoxLayout(right)
        right_lay.setContentsMargins(46, 28, 46, 36)

        top_bar = QHBoxLayout()
        top_bar.addStretch()
        btn_close = QPushButton("×")
        btn_close.setFixedSize(30, 30)
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.setStyleSheet(
            """
            QPushButton {
                background: #F1F5F9;
                color: #64748B;
                border: none;
                border-radius: 15px;
                font-size: 16px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #FEE2E2;
                color: #DC2626;
            }
            """
        )
        btn_close.clicked.connect(self.close)
        top_bar.addWidget(btn_close)
        right_lay.addLayout(top_bar)
        right_lay.addSpacing(6)

        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background: transparent;")
        self.login_panel = LoginPanel()
        self.reg_panel = RegisterPanel()
        self.stack.addWidget(self.login_panel)
        self.stack.addWidget(self.reg_panel)

        self.login_panel.switch_to_register.connect(lambda: self.stack.setCurrentIndex(1))
        self.reg_panel.switch_to_login.connect(lambda: self.stack.setCurrentIndex(0))
        self.reg_panel.register_success.connect(self._on_register_success)
        self.login_panel.login_success.connect(self._on_login_success)

        right_lay.addWidget(self.stack)

        root.addWidget(left)
        root.addWidget(right)

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self._drag_pos and e.buttons() == Qt.MouseButton.LeftButton:
            self.move(e.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, e):
        self._drag_pos = None

    def _on_register_success(self):
        self.stack.setCurrentIndex(0)
        self.login_panel.status.show_success("Admin account created. Please sign in.")

    def _on_login_success(self, admin_info):
        from server_app import ServerWindow

        self.dashboard = ServerWindow(admin_info=admin_info)
        self.dashboard.show()
        self.close()


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))

    win = LoginWindow()
    screen = app.primaryScreen().geometry()
    win.move(
        (screen.width() - win.width()) // 2,
        (screen.height() - win.height()) // 2,
    )
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
