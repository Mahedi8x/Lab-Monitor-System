"""
==============================================================
  File: server/login_app.py
  Purpose: HSTU Academic Login + Registration Window for Admin
  THIS IS THE ENTRY POINT — run this instead of server_app.py

  python server/login_app.py
==============================================================
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QRect, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QIcon, QLinearGradient, QPainter, QPalette
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from auth import admin_count, login_admin, register_admin
from config import VERSION


# ══════════════════════════════════════════════════════════
#  HELPER WIDGETS
# ══════════════════════════════════════════════════════════

class ModernInput(QFrame):
    """A styled input field with a floating icon label on the left."""
    def __init__(self, placeholder, icon="", password=False):
        super().__init__()
        self.setFixedHeight(50)
        self.setStyleSheet("""
            QFrame {
                background: #FFFFFF;
                border: 1.5px solid #CBD5E1;
                border-radius: 10px;
            }
            QFrame:hover {
                border: 1.5px solid #059669;
            }
        """)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 0, 14, 0)
        lay.setSpacing(10)

        if icon:
            ico = QLabel(icon)
            ico.setStyleSheet("color:#64748B; font-size:16px; background:transparent; border:none;")
            lay.addWidget(ico)

        self.field = QLineEdit()
        self.field.setPlaceholderText(placeholder)
        if password:
            self.field.setEchoMode(QLineEdit.EchoMode.Password)
        self.field.setStyleSheet("""
            QLineEdit {
                background: transparent;
                border: none;
                color: #0F172A;
                font-size: 13px;
                font-family: 'Segoe UI';
            }
            QLineEdit::placeholder { color: #94A3B8; }
        """)
        lay.addWidget(self.field)

        if password:
            self.toggle_btn = QPushButton("👁")
            self.toggle_btn.setFixedSize(28, 28)
            self.toggle_btn.setStyleSheet(
                "QPushButton{background:transparent;border:none;"
                "color:#64748B;font-size:14px;}"
                "QPushButton:hover{color:#059669;}"
            )
            self.toggle_btn.clicked.connect(self._toggle_visibility)
            lay.addWidget(self.toggle_btn)
            self._hidden = True

    def _toggle_visibility(self):
        self._hidden = not self._hidden
        self.field.setEchoMode(
            QLineEdit.EchoMode.Password if self._hidden else QLineEdit.EchoMode.Normal
        )
        self.toggle_btn.setText("👁" if self._hidden else "🙈")

    def text(self):
        return self.field.text()

    def clear(self):
        self.field.clear()

    def setFocus(self):
        self.field.setFocus()

    def returnPressed_connect(self, fn):
        self.field.returnPressed.connect(fn)


class AcademicFrame(QFrame):
    """HSTU Academic Green background panel."""
    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        grad = QLinearGradient(0, 0, self.width(), self.height())
        grad.setColorAt(0.0, QColor("#064E3B"))
        grad.setColorAt(0.5, QColor("#047857"))
        grad.setColorAt(1.0, QColor("#065F46"))
        p.fillRect(self.rect(), grad)


class LightFrame(QFrame):
    """Pure white card panel."""
    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#FFFFFF"))


class ActionButton(QPushButton):
    """Primary action button in HSTU Green."""
    def __init__(self, text):
        super().__init__(text)
        self.setFixedHeight(48)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background: #059669;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
                font-family: 'Segoe UI';
            }
            QPushButton:hover {
                background: #047857;
            }
            QPushButton:pressed {
                background: #064E3B;
            }
        """)


class StatusLabel(QLabel):
    """Inline error/success message under the form."""
    def show_error(self, msg):
        self.setText(f"⚠  {msg}")
        self.setStyleSheet(
            "color:#DC2626; font-size:12px; font-family:'Segoe UI';"
            "background:#FEE2E2; border:1px solid #FECACA; border-radius:6px; padding:8px 12px;"
        )
        self.show()

    def show_success(self, msg):
        self.setText(f"✓  {msg}")
        self.setStyleSheet(
            "color:#059669; font-size:12px; font-family:'Segoe UI';"
            "background:#ECFDF5; border:1px solid #A7F3D0; border-radius:6px; padding:8px 12px;"
        )
        self.show()


# ══════════════════════════════════════════════════════════
#  LOGIN PANEL
# ══════════════════════════════════════════════════════════
class LoginPanel(QWidget):
    switch_to_register = pyqtSignal()
    login_success = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setSpacing(14)
        lay.setContentsMargins(0, 0, 0, 0)

        # Title
        title = QLabel("Admin Portal Sign In")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        title.setStyleSheet("color:#0F172A;")

        subtitle = QLabel("Hajee Mohammad Danesh Science and Technology University")
        subtitle.setStyleSheet("color:#64748B; font-size:12px; font-weight:600;")

        lay.addWidget(title)
        lay.addWidget(subtitle)
        lay.addSpacing(10)

        # Fields
        self.inp_user = ModernInput("Admin Username", "👤")
        self.inp_pass = ModernInput("Password", "🔒", password=True)
        lay.addWidget(self.inp_user)
        lay.addWidget(self.inp_pass)

        # Status
        self.status = StatusLabel()
        self.status.hide()
        lay.addWidget(self.status)

        # Login button
        self.btn_login = ActionButton("Sign In to Dashboard")
        self.btn_login.clicked.connect(self._do_login)
        self.inp_pass.returnPressed_connect(self._do_login)
        self.inp_user.returnPressed_connect(self._do_login)
        lay.addWidget(self.btn_login)
        lay.addSpacing(6)

        # Switch to register
        bottom = QHBoxLayout()
        lbl = QLabel("Don't have an admin account?")
        lbl.setStyleSheet("color:#64748B; font-size:12px;")

        btn_reg = QPushButton("Register Admin Account")
        btn_reg.setStyleSheet(
            "QPushButton{background:transparent;border:none;"
            "color:#059669;font-size:12px;font-weight:bold;}"
            "QPushButton:hover{color:#047857;}"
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
        self.btn_login.setText("Signing in…")
        self.btn_login.setEnabled(False)
        QTimer.singleShot(80, self._perform_login)

    def _perform_login(self):
        ok, msg, admin = login_admin(self.inp_user.text(), self.inp_pass.text())
        self.btn_login.setText("Sign In to Dashboard")
        self.btn_login.setEnabled(True)
        if ok:
            self.status.show_success(msg)
            QTimer.singleShot(400, lambda: self.login_success.emit(admin))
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
        lay = QVBoxLayout(self)
        lay.setSpacing(12)
        lay.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Create Admin Account")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        title.setStyleSheet("color:#0F172A;")

        subtitle = QLabel("HSTU Computer Science & Engineering Lab Management")
        subtitle.setStyleSheet("color:#64748B; font-size:12px;")

        lay.addWidget(title)
        lay.addWidget(subtitle)
        lay.addSpacing(6)

        self.inp_name = ModernInput("Full Name (e.g. Prof. Dr. Admin)", "📛")
        self.inp_user = ModernInput("Username", "👤")
        self.inp_pass = ModernInput("Password (min 6 chars)", "🔒", password=True)
        self.inp_confirm = ModernInput("Confirm Password", "🔑", password=True)

        lay.addWidget(self.inp_name)
        lay.addWidget(self.inp_user)
        lay.addWidget(self.inp_pass)
        lay.addWidget(self.inp_confirm)

        self.status = StatusLabel()
        self.status.hide()
        lay.addWidget(self.status)

        self.btn_reg = ActionButton("Create Admin Account")
        self.btn_reg.clicked.connect(self._do_register)
        lay.addWidget(self.btn_reg)

        bottom = QHBoxLayout()
        lbl = QLabel("Already registered?")
        lbl.setStyleSheet("color:#64748B; font-size:12px;")

        btn_log = QPushButton("Sign In here")
        btn_log.setStyleSheet(
            "QPushButton{background:transparent;border:none;"
            "color:#059669;font-size:12px;font-weight:bold;}"
            "QPushButton:hover{color:#047857;}"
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
            self.status.show_error("Passwords do not match!")
            return

        self.btn_reg.setText("Creating account…")
        self.btn_reg.setEnabled(False)
        QTimer.singleShot(80, self._perform_register)

    def _perform_register(self):
        ok, msg = register_admin(
            self.inp_user.text(),
            self.inp_pass.text(),
            self.inp_name.text(),
        )
        self.btn_reg.setText("Create Admin Account")
        self.btn_reg.setEnabled(True)
        if ok:
            self.status.show_success(msg)
            for f in (self.inp_name, self.inp_user, self.inp_pass, self.inp_confirm):
                f.clear()
            QTimer.singleShot(1200, self.register_success.emit)
        else:
            self.status.show_error(msg)


# ══════════════════════════════════════════════════════════
#  MAIN LOGIN WINDOW
# ══════════════════════════════════════════════════════════
class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"HSTU Lab Monitor — Admin Login v{VERSION}")
        self.setFixedSize(860, 540)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self._drag_pos = None
        self._build_ui()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # LEFT: Academic HSTU Branding Panel
        left = AcademicFrame()
        left.setFixedWidth(340)
        left_lay = QVBoxLayout(left)
        left_lay.setContentsMargins(36, 44, 36, 36)
        left_lay.setSpacing(0)

        logo_circle = QFrame()
        logo_circle.setFixedSize(72, 72)
        logo_circle.setStyleSheet("""
            QFrame {
                background: #FFFFFF;
                border-radius: 36px;
            }
        """)
        logo_lay = QVBoxLayout(logo_circle)
        logo_icon = QLabel("🏛️")
        logo_icon.setFont(QFont("Segoe UI", 28))
        logo_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_icon.setStyleSheet("background:transparent; color:#059669;")
        logo_lay.addWidget(logo_icon)

        left_lay.addWidget(logo_circle)
        left_lay.addSpacing(20)

        app_name = QLabel("HSTU LAB MONITOR")
        app_name.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        app_name.setStyleSheet("color:#FFFFFF;")

        tagline = QLabel("Hajee Mohammad Danesh Science\nand Technology University\n\nCSE Department Lab System")
        tagline.setStyleSheet("color:#D1FAE5; font-size:12px; line-height:1.5;")
        tagline.setWordWrap(True)

        left_lay.addWidget(app_name)
        left_lay.addSpacing(8)
        left_lay.addWidget(tagline)
        left_lay.addStretch()

        for feat in (
            "Real-time Computer Monitoring",
            "Full Browser & AI Web Restriction",
            "Pendrive & USB Security Alerts",
            "Broadcast Messages & Log Audit",
        ):
            row = QHBoxLayout()
            dot = QLabel("●")
            dot.setStyleSheet("color:#34D399; font-size:9px;")
            dot.setFixedWidth(16)
            lbl = QLabel(feat)
            lbl.setStyleSheet("color:#ECFDF5; font-size:11px; font-weight:500;")
            row.addWidget(dot)
            row.addWidget(lbl)
            row.addStretch()
            fl = QFrame()
            fl.setLayout(row)
            fl.setStyleSheet("background:transparent;")
            left_lay.addWidget(fl)
            left_lay.addSpacing(4)

        left_lay.addSpacing(20)
        ver = QLabel(f"HSTU Academic Edition v{VERSION}")
        ver.setStyleSheet("color:#A7F3D0; font-size:10px; font-weight:600;")
        left_lay.addWidget(ver)

        # RIGHT: Form Panel
        right = LightFrame()
        right_lay = QVBoxLayout(right)
        right_lay.setContentsMargins(48, 36, 48, 36)

        top_bar = QHBoxLayout()
        top_bar.addStretch()
        btn_close = QPushButton("✕")
        btn_close.setFixedSize(32, 32)
        btn_close.setStyleSheet("""
            QPushButton {
                background: #F1F5F9;
                color: #64748B;
                border: none; border-radius: 16px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover { background: #EF4444; color: white; }
        """)
        btn_close.clicked.connect(self.close)
        top_bar.addWidget(btn_close)
        right_lay.addLayout(top_bar)

        self.stack = QStackedWidget()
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
        self.login_panel.status.show_success("Admin account created! Please sign in.")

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
