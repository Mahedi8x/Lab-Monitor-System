"""
==============================================================
  CENTRALIZED COMPUTER LAB MONITORING SYSTEM
  File: config.py  (shared by BOTH server and client)
==============================================================
STUDENT NOTE — Before running on two PCs:
  1. Find the SERVER PC's hotspot IP:
       Windows: open CMD → type  ipconfig
                look for "Wireless LAN adapter" or "Mobile Hotspot"
                copy the IPv4 Address  (e.g. 192.168.137.1)
  2. Paste that IP into SERVER_IP below on the CLIENT PC copy
  3. Run server_app.py on SERVER first, then client_app.py on CLIENT
"""

import json
import os
import sys

# ── NETWORK ────────────────────────────────────────────────
SERVER_HOST = "0.0.0.0"        # Server binds to ALL interfaces
SERVER_IP   = "192.168.0.175"  # ← CHANGE THIS to your server's hotspot IP
SERVER_PORT = 5000

CLIENT_TIMEOUT  = 30   # seconds of silence before client marked offline
UPDATE_INTERVAL = 5    # how often clients send CPU/RAM updates (seconds)
REMOTE_SHUTDOWN_DELAY_SECONDS = 5

# ── DATABASE ───────────────────────────────────────────────
DB_CONFIG = {
    "host"    : "localhost",
    "user"    : "root",
    "password": "mehedi",  # ← CHANGE THIS
    "database": "lab_monitor",
    "port"    : 3306,
}


def resource_path(relative_path: str) -> str:
    """Resolve bundled resource paths for both source runs and PyInstaller EXEs."""
    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, relative_path)


def _load_external_overrides():
    """Optionally override SERVER_IP, SERVER_PORT, or DB_CONFIG from lab_config.json next to the EXE/script."""
    global SERVER_HOST, SERVER_IP, SERVER_PORT, DB_CONFIG
    if getattr(sys, "frozen", False):
        app_dir = os.path.dirname(os.path.abspath(sys.executable))
    else:
        app_dir = os.path.dirname(os.path.abspath(__file__))

    override_file = os.path.join(app_dir, "lab_config.json")
    if not os.path.isfile(override_file):
        return
    try:
        with open(override_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return
        if "SERVER_HOST" in data:
            SERVER_HOST = str(data["SERVER_HOST"])
        if "SERVER_IP" in data:
            SERVER_IP = str(data["SERVER_IP"])
        if "SERVER_PORT" in data:
            SERVER_PORT = int(data["SERVER_PORT"])
        if isinstance(data.get("DB_CONFIG"), dict):
            DB_CONFIG.update(data["DB_CONFIG"])
    except Exception:
        pass


_load_external_overrides()

# ── MESSAGE TYPES ──────────────────────────────────────────
MSG_REGISTER   = "REGISTER"
MSG_STATUS     = "STATUS"
MSG_CLIENT_MSG = "CLIENT_MSG"
MSG_DISCONNECT = "DISCONNECT"
MSG_SERVER_MSG = "SERVER_MSG"
MSG_ACK        = "ACK"
MSG_PING       = "PING"
MSG_PONG       = "PONG"
MSG_SHUTDOWN   = "SHUTDOWN"
MSG_BLOCK_WEBSITE   = "BLOCK_WEBSITE"
MSG_UNBLOCK_WEBSITE = "UNBLOCK_WEBSITE"
MSG_SYNC_BLOCKLIST  = "SYNC_BLOCKLIST"
MSG_BLOCK_ALL_BROWSERS   = "BLOCK_ALL_BROWSERS"
MSG_UNBLOCK_ALL_BROWSERS = "UNBLOCK_ALL_BROWSERS"
MSG_USB_DETECTED         = "USB_DETECTED"



# ── DEFAULT BLOCKED WEBSITES (LAB ANTI-CHEATING & GOOGLE SEARCH BLOCK) ──
DEFAULT_BLOCKED_SITES = [
    "google.com",
    "google.com.bd",
    "chatgpt.com",
    "openai.com",
    "gemini.google.com",
    "copilot.microsoft.com",
    "claude.ai",
    "deepseek.com",
    "perplexity.ai",
    "youtube.com",
]





# ── GUI ────────────────────────────────────────────────────
SERVER_TITLE = "Lab Monitor — Admin Dashboard"
CLIENT_TITLE = "Lab Monitor — Student PC Agent"
VERSION      = "0.3"
COLOR_ONLINE  = "#2ECC71"
COLOR_OFFLINE = "#E74C3C"
COLOR_ACCENT  = "#3498DB"
COLOR_WARNING = "#F39C12"
