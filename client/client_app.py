"""
==============================================================
  CENTRALIZED COMPUTER LAB MONITORING SYSTEM — STUDENT CLIENT
  File: client/client_app.py (Main Application Entry Point)
==============================================================
"""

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


CLIENT_STYLE = """
QWidget#ClientRoot {
    background-color: #F8FAFC;
    color: #0F172A;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    font-size: 13px;
}

QLabel {
    background-color: transparent;
    border: none;
    color: #0F172A;
}

QFrame#HeaderBar {
    background-color: #0B231D;
    border-radius: 10px;
}

QFrame#Card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
}

QLabel#SectionTitle {
    font-size: 13px;
    font-weight: 600;
    color: #0F172A;
}

QLineEdit {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 0 12px;
    font-size: 13px;
    min-height: 36px;
}

QLineEdit:focus {
    border: 1.5px solid #059669;
}

QTextEdit {
    background-color: #F8FAFC;
    color: #1E293B;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 8px 10px;
    font-family: 'Consolas', 'Segoe UI', monospace;
    font-size: 12px;
}

QPushButton {
    background-color: #059669;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 0 18px;
    font-weight: 600;
    font-size: 13px;
    min-height: 36px;
}

QPushButton:hover {
    background-color: #047857;
}

QPushButton#DisconnectBtn {
    background-color: #DC2626;
}

QPushButton#DisconnectBtn:hover {
    background-color: #B91C1C;
}

QProgressBar {
    border: none;
    border-radius: 5px;
    background-color: #E2E8F0;
    height: 10px;
    text-align: center;
    color: transparent;
}

QProgressBar::chunk {
    background-color: #059669;
    border-radius: 5px;
}

QScrollBar:vertical {
    background: transparent;
    width: 7px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background: #CBD5E1;
    border-radius: 3px;
    min-height: 20px;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""


class ClientSignals(QObject):
    """PyQt Signal bridge for thread-safe UI updates on client."""

    event = pyqtSignal(str, dict)


class ClientUI(QWidget):
    """Student Agent Graphical User Interface."""

    def __init__(self, client_engine):
        super().__init__()
        self.client = client_engine
        self.setObjectName("ClientRoot")
        self._build_ui()

    def _build_ui(self):
        self.setWindowTitle(f"HSTU {CLIENT_TITLE}")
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
            mark = QLabel("H")
            mark.setFixedSize(36, 36)
            mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
            mark.setStyleSheet(
                "background-color:#10B981; color:#FFFFFF; border-radius:8px; font-size:16px; font-weight:800;"
            )

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_label = QLabel("Student Workstation Agent")
        title_label.setStyleSheet("font-size:15px; font-weight:700; color:#FFFFFF;")
        pc_label = QLabel(f"Workstation: {self.client.pc_name}")
        pc_label.setStyleSheet("font-size:12px; font-weight:500; color:#A7F3D0;")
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
        ip_lbl.setStyleSheet("color:#475569; font-weight:600; font-size:12px;")

        self.ip_input = QLineEdit(SERVER_IP)
        self.ip_input.setPlaceholderText("Enter server IP address")

        self.btn_connect = QPushButton("Connect")
        self.btn_connect.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_connect.setMinimumWidth(110)
        self.btn_connect.clicked.connect(self._toggle_connection)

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
        cpu_lbl.setStyleSheet("color:#475569; font-size:12px; font-weight:500;")
        self.lbl_cpu_val = QLabel("0%")
        self.lbl_cpu_val.setStyleSheet("color:#0F172A; font-size:12px; font-weight:700;")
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
        ram_lbl.setStyleSheet("color:#475569; font-size:12px; font-weight:500;")
        self.lbl_ram_val = QLabel("0%")
        self.lbl_ram_val.setStyleSheet("color:#0F172A; font-size:12px; font-weight:700;")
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

    def set_connected_state(self, is_connected):
        if is_connected:
            self.status_label.setText("● Connected")
            self.status_label.setStyleSheet(
                "font-size:12px; font-weight:600; color:#6EE7B7;"
                "background:rgba(16,185,129,0.18); border:1px solid rgba(16,185,129,0.45);"
                "border-radius:14px; padding:0 12px;"
            )
            self.btn_connect.setText("Disconnect")
            self.btn_connect.setObjectName("DisconnectBtn")
            self.btn_connect.setStyle(self.btn_connect.style())
        else:
            self.status_label.setText("● Disconnected")
            self.status_label.setStyleSheet(
                "font-size:12px; font-weight:600; color:#FCA5A5;"
                "background:rgba(239,68,68,0.16); border:1px solid rgba(239,68,68,0.35);"
                "border-radius:14px; padding:0 12px;"
            )
            self.btn_connect.setText("Connect")
            self.btn_connect.setObjectName("")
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
    """Main Client Agent Application Container."""

    def __init__(self):
        self.client_engine = LabClient()
        self.ui = ClientUI(self.client_engine)

        self.signals = ClientSignals()
        self.signals.event.connect(self._on_client_event)
        self.client_engine.set_callback(lambda ev, data: self.signals.event.emit(ev, data or {}))
        self.client_engine.web_blocker.set_callback(lambda ev, data: self.signals.event.emit(ev, data or {}))

    def _on_client_event(self, event, data):
        if event == "connecting":
            self.ui.status_label.setText("● Connecting...")
            self.ui.status_label.setStyleSheet(
                "font-size:12px; font-weight:600; color:#FCD34D;"
                "background:rgba(245,158,11,0.18); border:1px solid rgba(245,158,11,0.40);"
                "border-radius:14px; padding:0 12px;"
            )
            self.ui.btn_connect.setText("Cancel")
            self.ui.btn_connect.setObjectName("DisconnectBtn")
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
