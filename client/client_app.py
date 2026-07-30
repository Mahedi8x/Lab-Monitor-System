"""
==============================================================
  CENTRALIZED COMPUTER LAB MONITORING SYSTEM — STUDENT CLIENT
  File: client/client_app.py (Main Application Entry Point)
==============================================================
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import (
    QApplication,
    QGroupBox,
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
from config import CLIENT_TITLE, SERVER_IP


class ClientSignals(QObject):
    """PyQt Signal bridge for thread-safe UI updates on client."""
    event = pyqtSignal(str, dict)


class ClientUI(QWidget):
    """Student Agent Graphical User Interface."""

    def __init__(self, client_engine):
        super().__init__()
        self.client = client_engine
        self._build_ui()

    def _build_ui(self):
        self.setWindowTitle(CLIENT_TITLE)
        self.setMinimumSize(540, 580)
        self.setStyleSheet(
            """
            QWidget {
                background-color: #0D1B2A;
                color: #ECF0F1;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QGroupBox {
                background-color: #1B263B;
                border: 1px solid #2C3E50;
                border-radius: 8px;
                margin-top: 10px;
                padding: 14px;
                font-weight: bold;
                color: #00B4D8;
            }
            QLineEdit, QTextEdit {
                background-color: #0D1B2A;
                color: #ECF0F1;
                border: 1px solid #2C3E50;
                border-radius: 6px;
                padding: 8px;
            }
            QPushButton {
                background-color: #00B4D8;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0096C7;
            }
            QPushButton#DisconnectBtn {
                background-color: #E74C3C;
            }
            QPushButton#DisconnectBtn:hover {
                background-color: #C0392B;
            }
            QProgressBar {
                border: 1px solid #2C3E50;
                border-radius: 6px;
                text-align: center;
                background-color: #0D1B2A;
                color: white;
            }
            QProgressBar::chunk {
                background-color: #00B4D8;
                border-radius: 5px;
            }
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title_label = QLabel(f"💻 Student Agent ({self.client.pc_name})")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #00B4D8;")
        layout.addWidget(title_label)

        # Connection Box
        conn_box = QGroupBox("Server Connection")
        conn_layout = QHBoxLayout(conn_box)

        self.ip_input = QLineEdit(SERVER_IP)
        self.ip_input.setPlaceholderText("Server IP Address")

        self.btn_connect = QPushButton("Connect")
        self.btn_connect.clicked.connect(self._toggle_connection)

        conn_layout.addWidget(QLabel("Server IP:"))
        conn_layout.addWidget(self.ip_input)
        conn_layout.addWidget(self.btn_connect)
        layout.addWidget(conn_box)

        self.status_label = QLabel("Status: Disconnected 🔴")
        self.status_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #E74C3C;")
        layout.addWidget(self.status_label)

        # Metrics Box
        metrics_box = QGroupBox("System Health Monitor")
        m_layout = QVBoxLayout(metrics_box)

        m_layout.addWidget(QLabel("CPU Usage:"))
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setRange(0, 100)
        m_layout.addWidget(self.cpu_bar)

        m_layout.addWidget(QLabel("RAM Usage:"))
        self.ram_bar = QProgressBar()
        self.ram_bar.setRange(0, 100)
        m_layout.addWidget(self.ram_bar)

        layout.addWidget(metrics_box)

        # Communication Box
        msg_box = QGroupBox("Communication & Security Log")
        msg_layout = QVBoxLayout(msg_box)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        msg_layout.addWidget(self.log_text)

        send_row = QHBoxLayout()
        self.msg_input = QLineEdit()
        self.msg_input.setPlaceholderText("Send message to Lab Admin...")
        self.msg_input.returnPressed.connect(self._send_msg)

        send_btn = QPushButton("Send")
        send_btn.clicked.connect(self._send_msg)
        send_row.addWidget(self.msg_input)
        send_row.addWidget(send_btn)

        msg_layout.addLayout(send_row)
        layout.addWidget(msg_box)

    def _toggle_connection(self):
        if self.client.running:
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
            self.log(f"Me ➔ Server: {text}")

    def log(self, text):
        self.log_text.append(text)

    def set_connected_state(self, is_connected):
        if is_connected:
            self.status_label.setText("Status: Connected to Server 🟢")
            self.status_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #2ECC71;")
            self.btn_connect.setText("Disconnect")
            self.btn_connect.setObjectName("DisconnectBtn")
            self.btn_connect.setStyle(self.btn_connect.style())
        else:
            self.status_label.setText("Status: Disconnected 🔴")
            self.status_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #E74C3C;")
            self.btn_connect.setText("Connect")
            self.btn_connect.setObjectName("")
            self.btn_connect.setStyle(self.btn_connect.style())

    def update_metrics(self, cpu, ram):
        self.cpu_bar.setValue(int(cpu))
        self.ram_bar.setValue(int(ram))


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
            self.ui.status_label.setText(f"Status: Connecting to {data.get('server')}... 🟡")
            self.ui.status_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #F39C12;")
            self.ui.log(f"Connecting to {data.get('server')}:{data.get('port')}...")

        elif event == "connected":
            self.ui.set_connected_state(True)
            self.ui.log("🟢 Connected to Admin Server.")

        elif event == "disconnected":
            self.ui.set_connected_state(False)
            self.ui.log("🔴 Disconnected from Server.")

        elif event == "status_sent":
            self.ui.update_metrics(data.get("cpu", 0), data.get("ram", 0))

        elif event == "msg_in":
            sender = data.get("from", "SERVER")
            msg = data.get("message", "")
            self.ui.log(f"📢 [{sender}]: {msg}")

        elif event == "website_blocked":
            dom = data.get("domain", "")
            self.ui.log(f"🚫 [SECURITY] Website access blocked by Admin: {dom}")

        elif event == "website_unblocked":
            dom = data.get("domain", "")
            self.ui.log(f"✅ [SECURITY] Website access unblocked by Admin: {dom}")

        elif event == "website_sync":
            count = data.get("count", 0)
            self.ui.log(f"🌐 [SECURITY] Synced {count} blocked website rules from server.")

        elif event == "tab_closed":
            dom = data.get("domain", "")
            title = data.get("title", "")
            self.ui.log(f"🛑 [SECURITY ENFORCED] Closed blocked browser tab ('{title}') for domain: {dom}")

        elif event == "full_browser_blocked":
            self.ui.log("🚫 [SYSTEM LOCK] ALL BROWSERS BLOCKED! Chrome/Edge/Firefox will display 'No Internet Access'.")

        elif event == "full_browser_unblocked":
            self.ui.log("✅ [SYSTEM UNLOCK] ALL BROWSERS UNBLOCKED! Normal internet access restored.")


        elif event == "shutdown_requested":
            delay = data.get("delay", 5)
            self.ui.log(f"⚠️ [SYSTEM] Remote shutdown command received! Shutting down in {delay} seconds...")

        elif event == "error":
            self.ui.log(f"❌ Error: {data.get('msg')}")


    def show(self):
        self.ui.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    client_app = ClientApp()
    client_app.show()
    sys.exit(app.exec())
