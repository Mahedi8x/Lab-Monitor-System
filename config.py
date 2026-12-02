# Shared configuration for LabGuard (Server and Client)

import json
import os
import sys

# Network settings
SERVER_HOST = "0.0.0.0"
SERVER_IP = "192.168.0.175"
SERVER_PORT = 5000

CLIENT_TIMEOUT = 30
UPDATE_INTERVAL = 5
REMOTE_SHUTDOWN_DELAY_SECONDS = 5

# MySQL database settings
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "mehedi",
    "database": "lab_monitor",
    "port": 3306,
}


def resource_path(relative_path):
    """Return full path for assets in both normal Python and PyInstaller EXE runs."""
    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, relative_path)


def load_local_config():
    """Allow optional overrides from lab_config.json placed next to the EXE or script."""
    global SERVER_HOST, SERVER_IP, SERVER_PORT

    if getattr(sys, "frozen", False):
        folder = os.path.dirname(os.path.abspath(sys.executable))
    else:
        folder = os.path.dirname(os.path.abspath(__file__))

    config_file = os.path.join(folder, "lab_config.json")
    if not os.path.isfile(config_file):
        return

    try:
        with open(config_file, "r", encoding="utf-8") as f:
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


load_local_config()

# Socket message types
MSG_REGISTER = "REGISTER"
MSG_STATUS = "STATUS"
MSG_CLIENT_MSG = "CLIENT_MSG"
MSG_DISCONNECT = "DISCONNECT"
MSG_SERVER_MSG = "SERVER_MSG"
MSG_ACK = "ACK"
MSG_PING = "PING"
MSG_PONG = "PONG"
MSG_SHUTDOWN = "SHUTDOWN"
MSG_BLOCK_WEBSITE = "BLOCK_WEBSITE"
MSG_UNBLOCK_WEBSITE = "UNBLOCK_WEBSITE"
MSG_SYNC_BLOCKLIST = "SYNC_BLOCKLIST"
MSG_BLOCK_ALL_BROWSERS = "BLOCK_ALL_BROWSERS"
MSG_UNBLOCK_ALL_BROWSERS = "UNBLOCK_ALL_BROWSERS"
MSG_USB_DETECTED = "USB_DETECTED"

# Default websites available in Browser Control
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

# Application branding, window titles and version
APP_NAME = "LabGuard"
SERVER_TITLE = f"{APP_NAME} — Admin Dashboard"
CLIENT_TITLE = f"{APP_NAME} — Student PC"
VERSION = "0.3"
COLOR_ONLINE = "#2ECC71"
COLOR_OFFLINE = "#E74C3C"
COLOR_ACCENT = "#3498DB"
COLOR_WARNING = "#F39C12"
