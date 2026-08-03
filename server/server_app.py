"""
==============================================================
  CENTRALIZED COMPUTER LAB MONITORING SYSTEM — ADMIN SERVER
  File: server/server_app.py (HSTU Academic GUI Redesign)
  Hajee Mohammad Danesh Science and Technology University (HSTU)
==============================================================
"""

import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtCore import QObject, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFrame,
    QGraphicsDropShadowEffect,
    QGridLayout,
    QGroupBox,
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
# HSTU ACADEMIC DESIGN SYSTEM (HSTU GREEN & WHITE LIGHT THEME)
# ══════════════════════════════════════════════════════════════

HSTU_ACADEMIC_STYLE = """
QMainWindow, QDialog, QWidget {
    background-color: #F8FAFC;
    color: #0F172A;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    font-size: 13px;
}

#TopBar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
    min-height: 64px;
    max-height: 64px;
}

#Sidebar {
    background-color: #064E3B;
    border-right: 1px solid #047857;
}

#SidebarLogo {
    font-size: 16px;
    font-weight: 800;
    color: #FFFFFF;
    padding: 16px 12px 2px 14px;
    letter-spacing: 0.5px;
}

#SidebarSublogo {
    font-size: 11px;
    font-weight: 600;
    color: #A7F3D0;
    padding-left: 14px;
    padding-bottom: 12px;
}

QPushButton#NavBtn {
    color: #D1FAE5;
    background-color: transparent;
    border: none;
    border-radius: 8px;
    padding: 12px 16px;
    font-size: 13px;
    font-weight: 600;
    text-align: left;
}

QPushButton#NavBtn:hover {
    background-color: rgba(255, 255, 255, 0.12);
    color: #FFFFFF;
}

QPushButton#NavBtn:checked {
    background-color: #059669;
    color: #FFFFFF;
    font-weight: bold;
}

QPushButton#LogoutBtn {
    background-color: rgba(239, 68, 68, 0.15);
    color: #FCA5A5;
    border: 1px solid #EF4444;
    border-radius: 8px;
    padding: 10px;
    font-size: 13px;
    font-weight: bold;
}
QPushButton#LogoutBtn:hover {
    background-color: #EF4444;
    color: #FFFFFF;
}

/* Card Styling */
QGroupBox {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    margin-top: 14px;
    padding: 16px;
    font-weight: bold;
    font-size: 13px;
    color: #047857;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 6px;
}

QLabel#PageTitle {
    font-size: 22px;
    font-weight: 800;
    color: #0F172A;
}

QLabel#PageSubtitle {
    font-size: 13px;
    color: #64748B;
}

/* Modern Tables */
QTableWidget {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    gridline-color: #F1F5F9;
    selection-background-color: #ECFDF5;
    selection-color: #047857;
    outline: 0;
}

QHeaderView::section {
    background-color: #F8FAFC;
    color: #475569;
    padding: 12px;
    border: none;
    border-bottom: 2px solid #E2E8F0;
    font-weight: bold;
    font-size: 12px;
}

/* Inputs & Form Controls */
QLineEdit, QComboBox {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 9px 12px;
    font-size: 13px;
}

QLineEdit:focus, QComboBox:focus {
    border: 1.5px solid #059669;
}

/* Action Buttons */
QPushButton#PrimaryBtn {
    background-color: #059669;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 9px 18px;
    font-weight: bold;
    font-size: 13px;
}

QPushButton#PrimaryBtn:hover {
    background-color: #047857;
}

QPushButton#SuccessBtn {
    background-color: #10B981;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 9px 18px;
    font-weight: bold;
    font-size: 13px;
}

QPushButton#SuccessBtn:hover {
    background-color: #059669;
}

QPushButton#DangerBtn {
    background-color: #EF4444;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 9px 18px;
    font-weight: bold;
    font-size: 13px;
}

QPushButton#DangerBtn:hover {
    background-color: #DC2626;
}

QPushButton#SecondaryBtn {
    background-color: #FFFFFF;
    color: #334155;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 9px 18px;
    font-weight: bold;
    font-size: 13px;
}

QPushButton#SecondaryBtn:hover {
    border-color: #059669;
    color: #059669;
    background-color: #ECFDF5;
}
"""


# ══════════════════════════════════════════════════════════════
# HELPER COMPONENTS & STAT CARDS
# ══════════════════════════════════════════════════════════════

class StatCard(QFrame):
    """Academic High-Definition Stat Card Widget."""
    def __init__(self, title, value, color="#059669", icon="🖥️", bg_accent="#ECFDF5"):
        super().__init__()
        self.setObjectName("StatCard")
        self.setStyleSheet(f"""
            QFrame#StatCard {{
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                min-height: 90px;
            }}
            QFrame#StatCard:hover {{
                border: 1px solid {color};
            }}
        """)

        # Soft card shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(10)
        shadow.setColor(QColor(0, 0, 0, 10))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)

        info_lay = QVBoxLayout()
        info_lay.setSpacing(2)

        title_label = QLabel(title.upper())
        title_label.setStyleSheet("font-size:11px; font-weight:bold; color:#64748B; letter-spacing:0.5px;")

        self.value_label = QLabel(str(value))
        self.value_label.setStyleSheet(f"font-size:24px; font-weight:800; color:{color};")

        info_lay.addWidget(title_label)
        info_lay.addWidget(self.value_label)

        icon_frame = QFrame()
        icon_frame.setFixedSize(46, 46)
        icon_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_accent};
                border-radius: 23px;
                border: none;
            }}
        """)
        icon_lay = QVBoxLayout(icon_frame)
        icon_lay.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel(icon)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("font-size: 20px; background: transparent; border: none;")
        icon_lay.addWidget(icon_lbl)

        layout.addLayout(info_lay)
        layout.addStretch()
        layout.addWidget(icon_frame)

    def update_value(self, value):
        self.value_label.setText(str(value))


class TopBarWidget(QFrame):
    """Academic Header Navigation Bar."""
    def __init__(self, admin_name="Admin"):
        super().__init__()
        self.setObjectName("TopBar")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 10)

        # University Identity Header
        brand_lay = QVBoxLayout()
        brand_lay.setSpacing(0)

        univ_lbl = QLabel("🏛️ HAJEE MOHAMMAD DANESH SCIENCE AND TECHNOLOGY UNIVERSITY")
        univ_lbl.setObjectName("TopBarTitle")

        sys_lbl = QLabel("Central Computer Lab Monitoring & Security Management System")
        sys_lbl.setObjectName("TopBarSubtitle")

        brand_lay.addWidget(univ_lbl)
        brand_lay.addWidget(sys_lbl)
        layout.addLayout(brand_lay)

        layout.addStretch()

        # Right Widgets: Live Clock, Status Badge, Admin Profile
        self.lbl_clock = QLabel()
        self.lbl_clock.setStyleSheet("font-size: 12px; font-weight: 600; color: #475569; padding: 4px 10px; background: #F1F5F9; border-radius: 6px;")

        self.lbl_status = QLabel("🟢 0 PCs Online")
        self.lbl_status.setStyleSheet("font-size: 12px; font-weight: bold; color: #047857; padding: 4px 12px; background: #ECFDF5; border: 1px solid #A7F3D0; border-radius: 6px;")

        lbl_admin = QLabel(f"👤 {admin_name} (HSTU Admin)")
        lbl_admin.setStyleSheet("font-size: 12px; font-weight: bold; color: #0F172A; padding: 4px 10px; background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px;")

        layout.addWidget(self.lbl_clock)
        layout.addWidget(self.lbl_status)
        layout.addWidget(lbl_admin)

        # Timer for live clock
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_clock)
        self.timer.start(1000)
        self._update_clock()

    def _update_clock(self):
        now_str = datetime.now().strftime("%I:%M:%S %p | %b %d, %Y")
        self.lbl_clock.setText(f"🕒 {now_str}")

    def update_connected_count(self, count):
        self.lbl_status.setText(f"🟢 {count} PCs Online")


# ══════════════════════════════════════════════════════════════
# PAGE WIDGETS
# ══════════════════════════════════════════════════════════════

class DashboardPage(QWidget):
    """Overview Dashboard Page."""
    def __init__(self, admin_info=None):
        super().__init__()
        self.admin_info = admin_info or {"full_name": "Admin"}
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        title = QLabel(f"Welcome back, {self.admin_info.get('full_name', 'Admin')} 👋")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Real-time academic computer lab overview & security status (HSTU)")
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Summary Grid Cards
        grid = QGridLayout()
        grid.setSpacing(14)
        self.stat_total = StatCard("Total Registered PCs", "0", "#0284C7", "🖥️", "#E0F2FE")
        self.stat_online = StatCard("Online Computers", "0", "#059669", "🟢", "#ECFDF5")
        self.stat_offline = StatCard("Offline Computers", "0", "#64748B", "💻", "#F1F5F9")
        self.stat_blocker = StatCard("Blocked Sites", "0", "#DC2626", "🌐", "#FEE2E2")
        self.stat_usb = StatCard("USB Detection Events", "0", "#D97706", "🛡️", "#FEF3C7")
        self.stat_session = StatCard("Lab Session Status", "Active", "#059669", "⚡", "#ECFDF5")

        grid.addWidget(self.stat_total, 0, 0)
        grid.addWidget(self.stat_online, 0, 1)
        grid.addWidget(self.stat_offline, 0, 2)
        grid.addWidget(self.stat_blocker, 1, 0)
        grid.addWidget(self.stat_usb, 1, 1)
        grid.addWidget(self.stat_session, 1, 2)
        layout.addLayout(grid)

        table_label = QLabel("Connected Computers Status Overview")
        table_label.setStyleSheet("font-size:14px; font-weight:bold; color:#0F172A; margin-top:8px;")
        layout.addWidget(table_label)

        self.dash_table = QTableWidget(0, 5)
        self.dash_table.setHorizontalHeaderLabels(["Computer Name", "IP Address", "Status Badge", "CPU Usage", "RAM Usage"])
        self.dash_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.dash_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.dash_table)

    def update_data(self, client_rows, connected_set, blocked_sites_count=0, usb_count=0):
        total = len(client_rows)
        online = 0
        self.dash_table.setRowCount(0)

        for row_data in client_rows:
            name = row_data.get("pc_name") or "Unknown"
            is_online = name in connected_set
            if is_online:
                online += 1

            r_idx = self.dash_table.rowCount()
            self.dash_table.insertRow(r_idx)

            cpu_val = float(row_data.get("cpu_usage") or 0.0)
            ram_val = float(row_data.get("ram_usage") or 0.0)

            status_str = "🟢 Online" if is_online else "⚪ Offline"

            items = [
                QTableWidgetItem(f"💻 {name}"),
                QTableWidgetItem(row_data.get("ip") or ""),
                QTableWidgetItem(status_str),
                QTableWidgetItem(f"{cpu_val:.1f}%"),
                QTableWidgetItem(f"{ram_val:.1f}%"),
            ]
            items[2].setForeground(QColor("#059669") if is_online else QColor("#64748B"))
            for c_idx, item in enumerate(items):
                self.dash_table.setItem(r_idx, c_idx, item)

        self.stat_total.update_value(str(total))
        self.stat_online.update_value(str(online))
        self.stat_offline.update_value(str(max(total - online, 0)))
        self.stat_blocker.update_value(str(blocked_sites_count))
        self.stat_usb.update_value(str(usb_count))


class BrowserBlockerPage(QWidget):
    """Browser & AI Website Blocker Page."""
    def __init__(self, blocker_backend, db_manager):
        super().__init__()
        self.blocker_backend = blocker_backend
        self.db = db_manager
        self.known_domains = list(DEFAULT_BLOCKED_SITES)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(14)

        title = QLabel("🌐 Browser & AI Website Control")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Manage internet access & AI website security rules (ChatGPT, Gemini, Copilot, Claude, DeepSeek, YouTube) for HSTU PCs")
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Active PCs Table at Top
        active_group = QGroupBox("💻 Active Connected Computers")
        active_layout = QVBoxLayout(active_group)

        self.active_pc_table = QTableWidget(0, 3)
        self.active_pc_table.setHorizontalHeaderLabels(["Computer Name", "IP Address", "Connection Status"])
        self.active_pc_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.active_pc_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.active_pc_table.setFixedHeight(110)
        active_layout.addWidget(self.active_pc_table)
        layout.addWidget(active_group)

        # Controls & Target Selection
        controls_group = QGroupBox("⚙️ Website Blocking Controls")
        group_layout = QVBoxLayout(controls_group)

        top_bar = QHBoxLayout()
        pc_label = QLabel("Select Target PC:")
        pc_label.setStyleSheet("font-weight:bold; color:#0F172A;")
        self.pc_selector = QComboBox()
        self.pc_selector.setMinimumWidth(220)
        self.pc_selector.addItem("🌐 ALL Connected PCs", "ALL")
        self.pc_selector.currentIndexChanged.connect(self.refresh_table)

        top_bar.addWidget(pc_label)
        top_bar.addWidget(self.pc_selector)
        top_bar.addStretch()

        self.btn_block_all = QPushButton("🚫 BLOCK ALL SITES")
        self.btn_block_all.setObjectName("DangerBtn")
        self.btn_block_all.clicked.connect(self._on_block_all_clicked)

        self.btn_unblock_all = QPushButton("✅ UNBLOCK ALL SITES")
        self.btn_unblock_all.setObjectName("SuccessBtn")
        self.btn_unblock_all.clicked.connect(self._on_unblock_all_clicked)

        top_bar.addWidget(self.btn_block_all)
        top_bar.addWidget(self.btn_unblock_all)
        group_layout.addLayout(top_bar)

        # Full Browser Lock Button Row & Status Indicator
        self.lbl_browser_status = QLabel("🔓 FULL BROWSER STATUS: UNBLOCKED (Normal Internet Access Active)")
        self.lbl_browser_status.setStyleSheet("background:#ECFDF5; color:#059669; border:1.5px solid #A7F3D0; font-weight:bold; font-size:13px; padding:10px 14px; border-radius:8px;")
        group_layout.addWidget(self.lbl_browser_status)

        full_browser_row = QHBoxLayout()
        self.btn_lock_browser = QPushButton("🔒 BLOCK FULL BROWSER (Chrome, Edge - No Internet Access)")
        self.btn_lock_browser.setObjectName("DangerBtn")
        self.btn_lock_browser.setToolTip("Disables all web searching and browsing on Chrome & Edge with 'No Internet Access'")
        self.btn_lock_browser.clicked.connect(self._on_lock_full_browser_clicked)

        self.btn_unlock_browser = QPushButton("🔓 UNLOCK BROWSER (Restore Internet Access)")
        self.btn_unlock_browser.setObjectName("SuccessBtn")
        self.btn_unlock_browser.setToolTip("Restores normal browser internet access")
        self.btn_unlock_browser.clicked.connect(self._on_unlock_full_browser_clicked)

        full_browser_row.addWidget(self.btn_lock_browser)
        full_browser_row.addWidget(self.btn_unlock_browser)
        group_layout.addLayout(full_browser_row)

        # Custom Domain Input
        custom_row = QHBoxLayout()
        self.custom_input = QLineEdit()
        self.custom_input.setPlaceholderText("Type website URL to block (e.g. chatgpt.com, gemini.google.com, roblox.com)")
        self.custom_input.returnPressed.connect(self._on_add_custom_domain)

        add_btn = QPushButton("➕ Add Specific Website")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.clicked.connect(self._on_add_custom_domain)

        custom_row.addWidget(self.custom_input)
        custom_row.addWidget(add_btn)
        group_layout.addLayout(custom_row)

        layout.addWidget(controls_group)

        # Website Control Table
        table_label = QLabel("Website Access Control List (ChatGPT, Gemini, Copilot, Claude, DeepSeek, YouTube)")
        table_label.setStyleSheet("font-size:14px; font-weight:bold; color:#0F172A; margin-top:4px;")
        layout.addWidget(table_label)

        self.sites_table = QTableWidget(0, 4)
        self.sites_table.setHorizontalHeaderLabels(["Domain / Website", "Target PC", "Current Status", "Action Toggle"])
        self.sites_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.sites_table.setMinimumHeight(280)
        self.sites_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.sites_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.sites_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.sites_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.sites_table)


    def update_pc_list(self, connected_names):
        self.active_pc_table.setRowCount(0)
        all_clients = self.db.all_clients()
        connected_set = set(connected_names)

        for row_data in all_clients:
            name = row_data.get("pc_name") or "Unknown"
            if name in connected_set:
                r_idx = self.active_pc_table.rowCount()
                self.active_pc_table.insertRow(r_idx)
                item_name = QTableWidgetItem(f"💻 {name}")
                item_ip = QTableWidgetItem(row_data.get("ip") or "")
                item_status = QTableWidgetItem("🟢 Online & Active")
                item_status.setForeground(QColor("#059669"))

                self.active_pc_table.setItem(r_idx, 0, item_name)
                self.active_pc_table.setItem(r_idx, 1, item_ip)
                self.active_pc_table.setItem(r_idx, 2, item_status)

        if self.active_pc_table.rowCount() == 0:
            self.active_pc_table.insertRow(0)
            item_none = QTableWidgetItem("No active client PCs connected right now")
            item_none.setForeground(QColor("#64748B"))
            self.active_pc_table.setItem(0, 0, item_none)

        current_data = self.pc_selector.currentData()
        self.pc_selector.blockSignals(True)
        self.pc_selector.clear()
        self.pc_selector.addItem("🌐 ALL Connected PCs", "ALL")

        for name in connected_names:
            self.pc_selector.addItem(f"💻 {name}", name)

        idx = self.pc_selector.findData(current_data)
        if idx >= 0:
            self.pc_selector.setCurrentIndex(idx)
        else:
            self.pc_selector.setCurrentIndex(0)
        self.pc_selector.blockSignals(False)

        self.refresh_table()

    def refresh_table(self):
        target_pc = self.pc_selector.currentData() or "ALL"
        blocked_map = self.db.get_blocked_domains(target_pc)
        is_full_locked = blocked_map.get("__FULL_BROWSER__", False)

        if is_full_locked:
            self.lbl_browser_status.setText(f"🔒 FULL BROWSER STATUS [{target_pc}]: BLOCKED (No Internet Access on Chrome, Edge & Firefox)")
            self.lbl_browser_status.setStyleSheet("background:#FEE2E2; color:#DC2626; border:1.5px solid #FECACA; font-weight:bold; font-size:13px; padding:10px 14px; border-radius:8px;")
            self.btn_lock_browser.setStyleSheet("background:#DC2626; color:white; font-weight:bold; border-radius:8px; padding:9px 18px;")
            self.btn_unlock_browser.setStyleSheet("background:#FFFFFF; color:#059669; border:1px solid #CBD5E1; font-weight:bold; border-radius:8px; padding:9px 18px;")
        else:
            self.lbl_browser_status.setText(f"🔓 FULL BROWSER STATUS [{target_pc}]: UNBLOCKED (Normal Internet Access Active)")
            self.lbl_browser_status.setStyleSheet("background:#ECFDF5; color:#059669; border:1.5px solid #A7F3D0; font-weight:bold; font-size:13px; padding:10px 14px; border-radius:8px;")
            self.btn_lock_browser.setStyleSheet("background:#EF4444; color:white; font-weight:bold; border-radius:8px; padding:9px 18px;")
            self.btn_unlock_browser.setStyleSheet("background:#10B981; color:white; font-weight:bold; border-radius:8px; padding:9px 18px;")

        all_domains = sorted([d for d in set(self.known_domains + list(blocked_map.keys())) if d != "__FULL_BROWSER__"])
        self.sites_table.setRowCount(0)

        for dom in all_domains:
            is_blocked = blocked_map.get(dom, False)
            row_idx = self.sites_table.rowCount()
            self.sites_table.insertRow(row_idx)

            status_str = "🚫 BLOCKED" if is_blocked else "✅ ALLOWED"
            target_str = "ALL PCs" if target_pc == "ALL" else target_pc

            item_dom = QTableWidgetItem(dom)
            item_pc = QTableWidgetItem(target_str)
            item_status = QTableWidgetItem(status_str)
            item_status.setForeground(QColor("#DC2626") if is_blocked else QColor("#059669"))

            self.sites_table.setItem(row_idx, 0, item_dom)
            self.sites_table.setItem(row_idx, 1, item_pc)
            self.sites_table.setItem(row_idx, 2, item_status)

            btn_text = "Unblock Site" if is_blocked else "Block Site"
            btn = QPushButton(btn_text)
            btn.setObjectName("SuccessBtn" if is_blocked else "DangerBtn")
            btn.clicked.connect(lambda checked=False, d=dom, b=is_blocked: self._toggle_domain(d, not b))
            self.sites_table.setCellWidget(row_idx, 3, btn)


    def _toggle_domain(self, domain, new_blocked_state):
        target_pc = self.pc_selector.currentData() or "ALL"
        self.blocker_backend.set_domain_block_state(target_pc, domain, new_blocked_state)
        self.refresh_table()

    def _on_lock_full_browser_clicked(self):
        target_pc = self.pc_selector.currentData() or "ALL"
        reply = QMessageBox.question(
            self,
            "Confirm Full Browser Block",
            f"Are you sure you want to BLOCK ALL BROWSER SEARCHING & INTERNET ACCESS for {target_pc}?\n\n(Chrome, Edge, and Firefox will display 'No Internet Access' on every search/site)",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.blocker_backend.set_full_browser_block(target_pc, is_blocked=True)
            QMessageBox.information(self, "Browser Locked", f"Full browser internet block applied to {target_pc}.")
            self.refresh_table()

    def _on_unlock_full_browser_clicked(self):
        target_pc = self.pc_selector.currentData() or "ALL"
        self.blocker_backend.set_full_browser_block(target_pc, is_blocked=False)
        QMessageBox.information(self, "Browser Unlocked", f"Normal browser internet access restored for {target_pc}.")
        self.refresh_table()

    def _on_block_all_clicked(self):
        target_pc = self.pc_selector.currentData() or "ALL"
        reply = QMessageBox.question(
            self,
            "Confirm Block All",
            f"Are you sure you want to BLOCK ALL websites for {target_pc}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.blocker_backend.block_all_domains(target_pc, self.known_domains)
            self.refresh_table()

    def _on_unblock_all_clicked(self):
        target_pc = self.pc_selector.currentData() or "ALL"
        self.blocker_backend.unblock_all_domains(target_pc, self.known_domains)
        self.refresh_table()

    def _on_add_custom_domain(self):
        dom = self.custom_input.text().strip().lower()
        if not dom:
            return
        if "://" in dom:
            dom = dom.split("://", 1)[1]
        dom = dom.split("/", 1)[0]
        if dom.startswith("www."):
            dom = dom[4:]

        if dom not in self.known_domains:
            self.known_domains.append(dom)

        target_pc = self.pc_selector.currentData() or "ALL"
        self.blocker_backend.set_domain_block_state(target_pc, dom, is_blocked=True)
        self.custom_input.clear()
        QMessageBox.information(self, "Website Blocked", f"Website '{dom}' has been added and blocked successfully!")
        self.refresh_table()


class PowerPage(QWidget):
    """Remote PC Management Page."""
    def __init__(self, shutdown_callback, refresh_callback):
        super().__init__()
        self.shutdown_cb = shutdown_callback
        self.refresh_cb = refresh_callback
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        title = QLabel("💻 Computer Power Management")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Remote power shutdown and system execution management for connected lab PCs")
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.power_table = QTableWidget(0, 6)
        self.power_table.setHorizontalHeaderLabels(["PC Name", "IP Address", "Status", "CPU Usage", "RAM Usage", "Remote Power Action"])
        self.power_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.power_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.power_table)

    def update_data(self, client_rows, connected_set):
        self.power_table.setRowCount(0)
        for row_data in client_rows:
            name = row_data.get("pc_name") or "Unknown"
            is_online = name in connected_set

            row_idx = self.power_table.rowCount()
            self.power_table.insertRow(row_idx)

            cpu_val = float(row_data.get("cpu_usage") or 0.0)
            ram_val = float(row_data.get("ram_usage") or 0.0)

            items = [
                QTableWidgetItem(f"💻 {name}"),
                QTableWidgetItem(row_data.get("ip") or ""),
                QTableWidgetItem("🟢 Online" if is_online else "⚪ Offline"),
                QTableWidgetItem(f"{cpu_val:.1f}%"),
                QTableWidgetItem(f"{ram_val:.1f}%"),
            ]
            items[2].setForeground(QColor("#059669") if is_online else QColor("#64748B"))
            for col_idx, item in enumerate(items):
                self.power_table.setItem(row_idx, col_idx, item)

            btn = QPushButton("⚡ Remote Shutdown")
            btn.setObjectName("DangerBtn")
            btn.setEnabled(is_online)
            btn.clicked.connect(lambda checked=False, pc=name: self.shutdown_cb(pc))
            self.power_table.setCellWidget(row_idx, 5, btn)


class PendrivePage(QWidget):
    """Pendrive & Removable Drive Detection Page."""
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        header = QVBoxLayout()
        title = QLabel("🛡️ Pendrive & USB Drive Security Control")
        title.setObjectName("PageTitle")
        sub = QLabel("Real-time monitoring and security audit logs of external USB drives inserted into Lab PCs.")
        sub.setObjectName("PageSubtitle")
        header.addWidget(title)
        header.addWidget(sub)
        layout.addLayout(header)

        top_bar = QHBoxLayout()
        self.lbl_count = QLabel("Total USB Detections: 0")
        self.lbl_count.setStyleSheet("font-weight: bold; font-size: 14px; color: #047857;")

        btn_refresh = QPushButton("🔄 Refresh USB Logs")
        btn_refresh.setObjectName("SecondaryBtn")
        btn_refresh.clicked.connect(self.refresh_logs)

        top_bar.addWidget(self.lbl_count)
        top_bar.addStretch()
        top_bar.addWidget(btn_refresh)
        layout.addLayout(top_bar)

        self.usb_table = QTableWidget(0, 3)
        self.usb_table.setHorizontalHeaderLabels(["Timestamp", "Computer Name", "Drive Action Event"])
        self.usb_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.usb_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.usb_table)

    def refresh_logs(self):
        rows = self.db.all_usb_logs(limit=200)
        self.lbl_count.setText(f"Total USB Detections: {len(rows)}")
        self.usb_table.setRowCount(0)
        for data in rows:
            row_idx = self.usb_table.rowCount()
            self.usb_table.insertRow(row_idx)

            time_str = str(data.get("time") or "")
            pc_str = str(data.get("pc_name") or "Unknown")
            action_str = str(data.get("action") or "")

            item_time = QTableWidgetItem(time_str)
            item_pc = QTableWidgetItem(f"💻 {pc_str}")
            item_action = QTableWidgetItem(f"💾  {action_str}")

            self.usb_table.setItem(row_idx, 0, item_time)
            self.usb_table.setItem(row_idx, 1, item_pc)
            self.usb_table.setItem(row_idx, 2, item_action)


class KeyboardMousePage(QWidget):
    """Keyboard & Mouse Input Control Page."""
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        title = QLabel("⌨️ Keyboard & Mouse Control")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Peripheral input monitoring & lock status for student computers")
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.km_table = QTableWidget(0, 4)
        self.km_table.setHorizontalHeaderLabels(["Computer Name", "IP Address", "Input Lock Status", "Peripheral Controls"])
        self.km_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.km_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.km_table)

    def update_data(self, client_rows, connected_set):
        self.km_table.setRowCount(0)
        for row_data in client_rows:
            name = row_data.get("pc_name") or "Unknown"
            is_online = name in connected_set

            row_idx = self.km_table.rowCount()
            self.km_table.insertRow(row_idx)

            item_name = QTableWidgetItem(f"💻 {name}")
            item_ip = QTableWidgetItem(row_data.get("ip") or "")
            item_status = QTableWidgetItem("🟢 Active Normal" if is_online else "⚪ Offline")

            self.km_table.setItem(row_idx, 0, item_name)
            self.km_table.setItem(row_idx, 1, item_ip)
            self.km_table.setItem(row_idx, 2, item_status)

            btn = QPushButton("🔒 Lock Input" if is_online else "Disabled")
            btn.setObjectName("SecondaryBtn")
            btn.setEnabled(is_online)
            self.km_table.setCellWidget(row_idx, 3, btn)


class MessagesPage(QWidget):
    """Messages & Announcement Page."""
    def __init__(self, broadcast_callback):
        super().__init__()
        self.broadcast_cb = broadcast_callback
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        title = QLabel("💬 Messages & Announcements")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Send real-time broadcasts and view message logs across HSTU lab computers")
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        send_box = QGroupBox("📢 Broadcast Announcement to All Connected Student PCs")
        send_layout = QHBoxLayout(send_box)
        self.broadcast_input = QLineEdit()
        self.broadcast_input.setPlaceholderText("Type announcement message here to broadcast...")
        self.broadcast_input.returnPressed.connect(self._handle_send)

        send_btn = QPushButton("📢 Send Broadcast")
        send_btn.setObjectName("PrimaryBtn")
        send_btn.clicked.connect(self._handle_send)
        send_layout.addWidget(self.broadcast_input)
        send_layout.addWidget(send_btn)
        layout.addWidget(send_box)

        self.messages_table = QTableWidget(0, 4)
        self.messages_table.setHorizontalHeaderLabels(["Timestamp", "Sender", "Receiver", "Message Content"])
        self.messages_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.messages_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.messages_table)

    def _handle_send(self):
        text = self.broadcast_input.text().strip()
        if text:
            self.broadcast_cb(text)
            self.broadcast_input.clear()

    def update_messages(self, message_rows):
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
            for col_idx, item in enumerate(items):
                self.messages_table.setItem(row_idx, col_idx, item)


class LogsPage(QWidget):
    """Activity Audit Logs Page."""
    def __init__(self):
        super().__init__()
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        title = QLabel("📜 Activity & Audit Logs")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Complete system security audit trail and network connection history")
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.logs_table = QTableWidget(0, 3)
        self.logs_table.setHorizontalHeaderLabels(["Timestamp", "Computer Name", "Action Event"])
        self.logs_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.logs_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.logs_table)

    def update_logs(self, log_rows):
        self.logs_table.setRowCount(0)
        for data in log_rows:
            row_idx = self.logs_table.rowCount()
            self.logs_table.insertRow(row_idx)
            items = [
                QTableWidgetItem(str(data.get("time") or "")),
                QTableWidgetItem(data.get("pc_name") or ""),
                QTableWidgetItem(data.get("action") or ""),
            ]
            for col_idx, item in enumerate(items):
                self.logs_table.setItem(row_idx, col_idx, item)


class SettingsPage(QWidget):
    """Academic System Settings & Information Page."""
    def __init__(self):
        super().__init__()
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        title = QLabel("⚙️ System Settings & Configuration")
        title.setObjectName("PageTitle")
        subtitle = QLabel("HSTU Computer Lab Monitoring System configuration details")
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        box = QGroupBox("🏛️ Academic System Information")
        box_lay = QVBoxLayout(box)

        info_items = [
            ("Institution", "Hajee Mohammad Danesh Science and Technology University (HSTU)"),
            ("Department", "Computer Science and Engineering (CSE)"),
            ("Software Version", f"{VERSION} (Academic Enterprise Edition)"),
            ("Server IP Address", f"{SERVER_IP}"),
            ("Server Port", f"{SERVER_PORT}"),
            ("Database Name", "lab_monitor (MySQL 8.0)"),
        ]

        for label_str, val_str in info_items:
            row_lay = QHBoxLayout()
            lbl = QLabel(f"{label_str}:")
            lbl.setStyleSheet("font-weight: bold; color: #047857; min-width: 160px;")
            val = QLabel(val_str)
            val.setStyleSheet("color: #0F172A;")
            row_lay.addWidget(lbl)
            row_lay.addWidget(val)
            row_lay.addStretch()
            box_lay.addLayout(row_lay)

        layout.addWidget(box)
        layout.addStretch()


# ══════════════════════════════════════════════════════════════
# MAIN SERVER WINDOW
# ══════════════════════════════════════════════════════════════

class ServerSignals(QObject):
    event = pyqtSignal(str, dict)


class ServerWindow(QMainWindow):
    """Main Admin Server GUI Window (HSTU Academic Design)."""

    def __init__(self, admin_info=None):
        super().__init__()
        self.admin_info = admin_info or {"full_name": "Admin"}

        # Initialize Backend Services
        self.db = DatabaseManager()
        self.server = LabServer(db_manager=self.db)
        self.browser_blocker = BrowserBlockerBackend(db_manager=self.db, network_server=self.server)

        self.signals = ServerSignals()
        self.signals.event.connect(self._on_server_event)
        self.server.set_callback(lambda ev, data: self.signals.event.emit(ev, data or {}))

        self.setWindowTitle(f"HSTU Lab Monitor — {SERVER_TITLE}")
        self.setMinimumSize(1240, 780)
        self.setStyleSheet(HSTU_ACADEMIC_STYLE)
        self._build_ui()

        self.server.start()

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self._refresh_all)
        self.refresh_timer.start(2000)
        self._refresh_all()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_vbox = QVBoxLayout(central)
        main_vbox.setContentsMargins(0, 0, 0, 0)
        main_vbox.setSpacing(0)

        # Top Navigation Bar
        self.topbar = TopBarWidget(admin_name=self.admin_info.get("full_name", "Admin"))
        main_vbox.addWidget(self.topbar)

        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Sidebar Navigation
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(230)
        self.sidebar.setObjectName("Sidebar")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(12, 16, 12, 16)
        sidebar_layout.setSpacing(8)

        logo = QLabel("🏛️ HSTU LAB MONITOR")
        logo.setObjectName("SidebarLogo")
        sublogo = QLabel("Academic Admin Control")
        sublogo.setObjectName("SidebarSublogo")
        sidebar_layout.addWidget(logo)
        sidebar_layout.addWidget(sublogo)

        self.menu_buttons = [
            self._create_menu_btn("📊  Dashboard"),
            self._create_menu_btn("💻  PC Management"),
            self._create_menu_btn("🌐  Browser Control"),
            self._create_menu_btn("🛡️  USB Control"),
            self._create_menu_btn("⌨️  Keyboard & Mouse"),
            self._create_menu_btn("💬  Messages"),
            self._create_menu_btn("📜  Activity Logs"),
            self._create_menu_btn("⚙️  Settings"),
        ]

        for idx, btn in enumerate(self.menu_buttons):
            btn.clicked.connect(lambda checked=False, i=idx: self._show_page(i))
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        logout_btn = QPushButton("🚪 Exit Dashboard")
        logout_btn.setObjectName("LogoutBtn")
        logout_btn.clicked.connect(self.close)
        sidebar_layout.addWidget(logout_btn)

        # Pages Stack
        self.pages = QStackedWidget()
        self.page_dash = DashboardPage(admin_info=self.admin_info)
        self.page_power = PowerPage(shutdown_callback=self._handle_shutdown, refresh_callback=self._refresh_all)
        self.page_blocker = BrowserBlockerPage(blocker_backend=self.browser_blocker, db_manager=self.db)
        self.page_pendrive = PendrivePage(db_manager=self.db)
        self.page_km = KeyboardMousePage(db_manager=self.db)
        self.page_messages = MessagesPage(broadcast_callback=self._send_broadcast)
        self.page_logs = LogsPage()
        self.page_settings = SettingsPage()

        self.pages.addWidget(self.page_dash)      # Index 0
        self.pages.addWidget(self.page_power)     # Index 1
        self.pages.addWidget(self.page_blocker)   # Index 2
        self.pages.addWidget(self.page_pendrive)  # Index 3
        self.pages.addWidget(self.page_km)        # Index 4
        self.pages.addWidget(self.page_messages)  # Index 5
        self.pages.addWidget(self.page_logs)      # Index 6
        self.pages.addWidget(self.page_settings)  # Index 7

        content_layout.addWidget(self.sidebar)
        content_layout.addWidget(self.pages)

        main_vbox.addLayout(content_layout)
        self._show_page(0)

    def _create_menu_btn(self, text):
        btn = QPushButton(text)
        btn.setObjectName("NavBtn")
        btn.setCheckable(True)
        btn.setFixedHeight(44)
        return btn

    def _show_page(self, index):
        self.pages.setCurrentIndex(index)
        for i, btn in enumerate(self.menu_buttons):
            btn.setChecked(i == index)
        self._refresh_all()

    def _refresh_all(self):
        rows = self.db.all_clients()
        connected = set(self.server.connected_names())

        blocked_map = self.db.get_blocked_domains("ALL")
        blocked_count = len([d for d, b in blocked_map.items() if b and d != "__FULL_BROWSER__"])
        usb_rows = self.db.all_usb_logs(limit=200)

        self.topbar.update_connected_count(len(connected))
        self.page_dash.update_data(rows, connected, blocked_sites_count=blocked_count, usb_count=len(usb_rows))
        self.page_power.update_data(rows, connected)
        self.page_blocker.update_pc_list(list(connected))
        self.page_pendrive.refresh_logs()
        self.page_km.update_data(rows, connected)
        self.page_messages.update_messages(self.db.all_messages(limit=100))
        self.page_logs.update_logs(self.db.all_logs(limit=200))

    def _send_broadcast(self, text):
        self.server.send_all(text)
        self._refresh_all()

    def _handle_shutdown(self, pc_name):
        reply = QMessageBox.question(
            self,
            "Confirm Remote Shutdown",
            f"Are you sure you want to shut down computer '{pc_name}'?",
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
            self.statusBar().showMessage(f"🟢 Server listening on port {data.get('port')}")
        elif event == "error":
            msg = data.get("msg", "Unknown error")
            self.statusBar().showMessage(f"🔴 Server Error: {msg}")
            QMessageBox.warning(self, "Server Error", msg)
        elif event == "connected":
            pc_name = data.get("pc_name", "PC")
            self.statusBar().showMessage(f"💻 {pc_name} connected")
            self.browser_blocker.sync_client_blocklist(pc_name)
            self._refresh_all()
        elif event == "disconnected":
            self.statusBar().showMessage(f"💻 {data.get('pc_name', 'PC')} disconnected")
            self._refresh_all()
        elif event == "usb_detected":
            pc_name = data.get("pc_name", "PC")
            drive = data.get("drive", "Drive")
            self.statusBar().showMessage(f"⚠️ [PENDRIVE ALERT] USB Drive {drive} inserted into {pc_name}!", 10000)
            self._refresh_all()
            QMessageBox.warning(
                self,
                "🛡️ Pendrive Detected Alert!",
                f"⚠️ REMOVABLE USB DRIVE DETECTED!\n\n"
                f"Computer Name: {pc_name}\n"
                f"Drive Letter: {drive}\n\n"
                f"Security log entry recorded automatically.",
            )
        elif event in {"status", "msg_in", "msg_sent"}:
            self._refresh_all()

    def closeEvent(self, event):
        self.refresh_timer.stop()
        self.server.stop()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = ServerWindow()
    win.show()
    sys.exit(app.exec())
