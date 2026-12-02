# LabGuard — Student PC UI

import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtCore import QObject, Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from client_backend import LabClient
from config import CLIENT_TITLE, SERVER_IP, resource_path
from theme import THEME, apply_button_override, render_qss


CLIENT_STYLE = render_qss("""
QWidget#ClientRoot {
    background-color: @app_bg;
    color: @text_primary;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    font-size: 13px;
}

QLabel {
    background-color: transparent;
    border: none;
    color: @text_primary;
}

QFrame#HeaderBar {
    background-color: @client_header_bg;
    border-radius: 10px;
}

QFrame#Card {
    background-color: @card_bg;
    border: 1px solid @border;
    border-radius: 10px;
}

QLabel#SectionTitle {
    font-size: 13px;
    font-weight: 600;
    color: @text_primary;
}

QLineEdit {
    background-color: @card_bg;
    color: @text_primary;
    border: 1px solid @input_border;
    border-radius: 8px;
    padding: 0 12px;
    font-size: 13px;
    min-height: 36px;
}

QLineEdit:focus {
    border: 1.5px solid @accent;
}

QTextEdit {
    background-color: @app_bg;
    color: @text_primary;
    border: 1px solid @border;
    border-radius: 8px;
    padding: 8px 10px;
    font-family: 'Consolas', 'Segoe UI', monospace;
    font-size: 12px;
}

QPushButton {
    background-color: @btn_primary_bg;
    color: @btn_primary_text;
    border: none;
    border-radius: 8px;
    padding: 0 18px;
    font-weight: 600;
    font-size: 13px;
    min-height: 36px;
}

QPushButton:hover {
    background-color: @btn_primary_hover;
}

QPushButton#DisconnectBtn {
    background-color: @btn_danger_bg;
    color: @btn_danger_text;
}

QPushButton#DisconnectBtn:hover {
    background-color: @btn_danger_hover;
}

QProgressBar {
    border: none;
    border-radius: 5px;
    background-color: @progress_bg;
    height: 10px;
    text-align: center;
    color: transparent;
}

QProgressBar::chunk {
    background-color: @progress_fill;
    border-radius: 5px;
}

QScrollBar:vertical {
    background: transparent;
    width: 7px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background: @input_border;
    border-radius: 3px;
    min-height: 20px;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
""")


class ClientSignals(QObject):
    """PyQt Signal bridge for thread-safe UI updates on client."""

    event = pyqtSignal(str, dict)


class ClientUI(QWidget):
    """Student PC Graphical User Interface."""

    def __init__(self, client_engine):
        super().__init__()
        self.client = client_engine
        self.setObjectName("ClientRoot")
        self._build_ui()

    def _build_ui(self):
        self.setWindowTitle(CLIENT_TITLE)
        self.setMinimumSize(560, 600)
        self.setStyleSheet(CLIENT_STYLE)
        logo_path = resource_path(os.path.join("assets", "hstu_lab_logo.png"))
        if os.path.exists(logo_path):
            self.setWindowIcon(QIcon(logo_path))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        # Header Banner
        header = QFrame()
        header.setObjectName("HeaderBar")
        h_lay = QHBoxLayout(header)
        h_lay.setContentsMargins(18, 14, 18, 14)
        h_lay.setSpacing(12)

        if os.path.exists(logo_path):
            mark = QLabel()
            mark.setFixedSize(40, 40)
            mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
            mark.setStyleSheet("background:transparent; border:none;")
            pm = QPixmap(logo_path).scaled(
                40, 40, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            mark.setPixmap(pm)
        else:
            mark = QLabel("L")
            mark.setFixedSize(36, 36)
            mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
            mark.setStyleSheet(
                f"background-color:{THEME['brand_fallback_bg']}; color:{THEME['text_white']};"
                "border-radius:8px; font-size:16px; font-weight:800;"
            )

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_label = QLabel("Student PC")
        title_label.setStyleSheet(f"font-size:15px; font-weight:700; color:{THEME['text_white']};")
        pc_label = QLabel(f"PC: {self.client.pc_name}")
        pc_label.setStyleSheet(f"font-size:12px; font-weight:500; color:{THEME['client_header_subtitle']};")
        title_col.addWidget(title_label)
        title_col.addWidget(pc_label)

        self.status_label = QLabel("● Disconnected")
        self.status_label.setFixedHeight(28)
        self.status_label.setStyleSheet(
            "font-size:12px; font-weight:600; color:#FCA5A5;"
            "background:rgba(239,68,68,0.16); border:1px solid rgba(239,68,68,0.35);"
            "border-radius:14px; padding:0 12px;"
        )

        h_lay.addWidget(mark)
        h_lay.addLayout(title_col)
        h_lay.addStretch()
        h_lay.addWidget(self.status_label)
        layout.addWidget(header)

        # Connection Card
        conn_card = QFrame()
        conn_card.setObjectName("Card")
        conn_vbox = QVBoxLayout(conn_card)
        conn_vbox.setContentsMargins(16, 14, 16, 14)
        conn_vbox.setSpacing(10)

        conn_title = QLabel("Server Connection")
        conn_title.setObjectName("SectionTitle")
        conn_vbox.addWidget(conn_title)

        conn_row = QHBoxLayout()
        conn_row.setSpacing(10)
        ip_lbl = QLabel("Server IP:")
        ip_lbl.setStyleSheet(f"color:{THEME['text_label']}; font-weight:600; font-size:12px;")

        self.ip_input = QLineEdit(SERVER_IP)
        self.ip_input.setPlaceholderText("Enter server IP address")

        self.btn_connect = QPushButton("Connect")
        self.btn_connect.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_connect.setMinimumWidth(110)
        self.btn_connect.clicked.connect(self._toggle_connection)
        apply_button_override(self.btn_connect, "client_connect_btn")

        conn_row.addWidget(ip_lbl)
        conn_row.addWidget(self.ip_input)
        conn_row.addWidget(self.btn_connect)
        conn_vbox.addLayout(conn_row)
        layout.addWidget(conn_card)

        # System Telemetry Card
        metrics_card = QFrame()
        metrics_card.setObjectName("Card")
        m_layout = QVBoxLayout(metrics_card)
        m_layout.setContentsMargins(16, 14, 16, 14)
        m_layout.setSpacing(10)

        m_title = QLabel("System Telemetry")
        m_title.setObjectName("SectionTitle")
        m_layout.addWidget(m_title)

        cpu_row = QHBoxLayout()
        cpu_lbl = QLabel("CPU Utilization")
        cpu_lbl.setStyleSheet(f"color:{THEME['text_label']}; font-size:12px; font-weight:500;")
        self.lbl_cpu_val = QLabel("0%")
        self.lbl_cpu_val.setStyleSheet(f"color:{THEME['text_primary']}; font-size:12px; font-weight:700;")
        cpu_row.addWidget(cpu_lbl)
        cpu_row.addStretch()
        cpu_row.addWidget(self.lbl_cpu_val)
        m_layout.addLayout(cpu_row)

        self.cpu_bar = QProgressBar()
        self.cpu_bar.setRange(0, 100)
        self.cpu_bar.setTextVisible(False)
        m_layout.addWidget(self.cpu_bar)

        ram_row = QHBoxLayout()
        ram_lbl = QLabel("Memory (RAM) Utilization")
        ram_lbl.setStyleSheet(f"color:{THEME['text_label']}; font-size:12px; font-weight:500;")
        self.lbl_ram_val = QLabel("0%")
        self.lbl_ram_val.setStyleSheet(f"color:{THEME['text_primary']}; font-size:12px; font-weight:700;")
        ram_row.addWidget(ram_lbl)
        ram_row.addStretch()
        ram_row.addWidget(self.lbl_ram_val)
        m_layout.addLayout(ram_row)

        self.ram_bar = QProgressBar()
        self.ram_bar.setRange(0, 100)
        self.ram_bar.setTextVisible(False)
        m_layout.addWidget(self.ram_bar)

        layout.addWidget(metrics_card)

        # Communication & Activity Card
        msg_card = QFrame()
        msg_card.setObjectName("Card")
        msg_layout = QVBoxLayout(msg_card)
        msg_layout.setContentsMargins(16, 14, 16, 14)
        msg_layout.setSpacing(10)

        msg_title = QLabel("Activity Log and Admin Messaging")
        msg_title.setObjectName("SectionTitle")
        msg_layout.addWidget(msg_title)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        msg_layout.addWidget(self.log_text)

        send_row = QHBoxLayout()
        send_row.setSpacing(10)
        self.msg_input = QLineEdit()
        self.msg_input.setPlaceholderText("Send a message to Lab Admin...")
        self.msg_input.returnPressed.connect(self._send_msg)

        send_btn = QPushButton("Send")
        send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        send_btn.setMinimumWidth(90)
        send_btn.clicked.connect(self._send_msg)
        apply_button_override(send_btn, "client_send_btn")
        send_row.addWidget(self.msg_input)
        send_row.addWidget(send_btn)

        msg_layout.addLayout(send_row)
        layout.addWidget(msg_card)

    def _toggle_connection(self):
        if self.client.running or getattr(self.client, "_connecting", False):
            self.client.disconnect()
        else:
            ip = self.ip_input.text().strip()
            if ip:
                self.client.connect(server_ip=ip)

    def _send_msg(self):
        text = self.msg_input.text().strip()
        if text and self.client.running:
            self.client.send_message(text)
            self.msg_input.clear()
            self.log(f"[Sent] To Server: {text}")

    def log(self, text):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{ts}] {text}")

    def set_status_badge(self, text, color, bg, border):
        self.status_label.setText(text)
        self.status_label.setStyleSheet(
            f"font-size:12px; font-weight:600; color:{color};"
            f"background:{bg}; border:1px solid {border};"
            "border-radius:14px; padding:0 12px;"
        )

    def set_connected_state(self, is_connected):
        if is_connected:
            self.set_status_badge("● Connected", "#6EE7B7", "rgba(16,185,129,0.18)", "rgba(16,185,129,0.45)")
            self.btn_connect.setText("Disconnect")
            self.btn_connect.setObjectName("DisconnectBtn")
            apply_button_override(self.btn_connect, "client_disconnect_btn")
        else:
            self.set_status_badge("● Disconnected", "#FCA5A5", "rgba(239,68,68,0.16)", "rgba(239,68,68,0.35)")
            self.btn_connect.setText("Connect")
            self.btn_connect.setObjectName("")
            apply_button_override(self.btn_connect, "client_connect_btn")
        self.btn_connect.setStyle(self.btn_connect.style())

    def update_metrics(self, cpu, ram):
        cpu_i = int(cpu)
        ram_i = int(ram)
        self.cpu_bar.setValue(cpu_i)
        self.ram_bar.setValue(ram_i)
        self.lbl_cpu_val.setText(f"{cpu:.1f}%")
        self.lbl_ram_val.setText(f"{ram:.1f}%")

    def closeEvent(self, event):
        self.client.web_blocker.running = False
        self.client.disconnect()
        event.accept()


class ClientApp:
    """Main Student PC Application Container."""

    def __init__(self):
        self.client_engine = LabClient()
        self.ui = ClientUI(self.client_engine)

        self.signals = ClientSignals()
        self.signals.event.connect(self._on_client_event)
        self.client_engine.set_callback(lambda ev, data: self.signals.event.emit(ev, data or {}))
        self.client_engine.web_blocker.set_callback(lambda ev, data: self.signals.event.emit(ev, data or {}))

    def _on_client_event(self, event, data):
        if event == "connecting":
            self.ui.set_status_badge("● Connecting...", "#FCD34D", "rgba(245,158,11,0.18)", "rgba(245,158,11,0.40)")
            self.ui.btn_connect.setText("Cancel")
            self.ui.btn_connect.setObjectName("DisconnectBtn")
            apply_button_override(self.ui.btn_connect, "client_disconnect_btn")
            self.ui.btn_connect.setStyle(self.ui.btn_connect.style())
            self.ui.log(f"Connecting to {data.get('server')}:{data.get('port')}...")

        elif event == "connected":
            self.ui.set_connected_state(True)
            self.ui.log("Connected to Admin Server.")

        elif event == "disconnected":
            self.ui.set_connected_state(False)
            self.ui.log("Disconnected from Admin Server.")

        elif event == "status_sent":
            self.ui.update_metrics(data.get("cpu", 0), data.get("ram", 0))

        elif event == "msg_in":
            sender = data.get("from", "SERVER")
            msg = data.get("message", "")
            self.ui.log(f"[Announcement - {sender}] {msg}")

        elif event == "website_blocked":
            dom = data.get("domain", "")
            self.ui.log(f"[Security] Website blocked by Admin: {dom}")

        elif event == "website_unblocked":
            dom = data.get("domain", "")
            self.ui.log(f"[Security] Website unblocked by Admin: {dom}")

        elif event == "website_sync":
            count = data.get("count", 0)
            self.ui.log(f"[Security] Synced {count} website rules from server.")

        elif event == "tab_closed":
            dom = data.get("domain", "")
            title = data.get("title", "")
            self.ui.log(f"[Enforced] Closed restricted window '{title}' ({dom})")

        elif event == "full_browser_blocked":
            self.ui.log("[Browser Lock] All web browsers are blocked by Admin.")

        elif event == "full_browser_unblocked":
            self.ui.log("[Browser Unlock] Web browser access restored by Admin.")

        elif event == "usb_detected_local":
            drive = data.get("drive", "")
            self.ui.log(f"[Security] Removable USB drive detected: {drive}")

        elif event == "shutdown_requested":
            delay = data.get("delay", 5)
            self.ui.log(f"[System] Remote shutdown initiated ({delay}s delay)...")

        elif event == "error":
            if not self.client_engine.running:
                self.ui.set_connected_state(False)
            self.ui.log(f"[Error] {data.get('msg')}")

    def show(self):
        self.ui.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    _ico = resource_path(os.path.join("assets", "hstu_lab_logo.png"))
    if os.path.exists(_ico):
        app.setWindowIcon(QIcon(_ico))
    client_app = ClientApp()
    client_app.show()
    sys.exit(app.exec())
