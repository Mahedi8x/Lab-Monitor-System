"""
==============================================================
  CENTRALIZED COMPUTER LAB MONITORING SYSTEM — SERVER BACKEND
  File: server/server_backend.py
==============================================================
Network engine, database manager, and browser blocker logic for Admin Server.
"""

import json
import os
import socket
import sys
import threading
from datetime import datetime

import mysql.connector
from mysql.connector import Error

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    CLIENT_TIMEOUT,
    DB_CONFIG,
    DEFAULT_BLOCKED_SITES,
    MSG_ACK,
    MSG_BLOCK_ALL_BROWSERS,
    MSG_BLOCK_WEBSITE,
    MSG_CLIENT_MSG,
    MSG_DISCONNECT,
    MSG_PING,
    MSG_PONG,
    MSG_REGISTER,
    MSG_SERVER_MSG,
    MSG_SHUTDOWN,
    MSG_STATUS,
    MSG_SYNC_BLOCKLIST,
    MSG_UNBLOCK_ALL_BROWSERS,
    MSG_UNBLOCK_WEBSITE,
    MSG_USB_DETECTED,
    REMOTE_SHUTDOWN_DELAY_SECONDS,
    SERVER_HOST,
    SERVER_PORT,
)
from database.schema import ensure_schema


# ══════════════════════════════════════════════════════════════
# 1. DATABASE MANAGER
# ══════════════════════════════════════════════════════════════

class DatabaseManager:
    """Manages MySQL database operations for clients, logs, messages, and blocked websites."""

    def __init__(self):
        ensure_schema(verbose=False)

    def _conn(self):
        return mysql.connector.connect(**DB_CONFIG)

    # ── Client PC Records ─────────────────────────────────────
    def upsert_client(self, pc_name, ip, cpu, ram, os_info):
        """Insert a new client or update existing client status."""
        try:
            c = self._conn()
            cur = c.cursor()
            cur.execute(
                """
                INSERT INTO clients (pc_name, ip, status, cpu_usage, ram_usage, os_info, last_seen)
                VALUES (%s, %s, 'online', %s, %s, %s, NOW())
                ON DUPLICATE KEY UPDATE
                  ip = VALUES(ip),
                  status = 'online',
                  cpu_usage = VALUES(cpu_usage),
                  ram_usage = VALUES(ram_usage),
                  os_info = VALUES(os_info),
                  last_seen = NOW()
                """,
                (pc_name, ip, float(cpu or 0), float(ram or 0), os_info or ""),
            )
            c.commit()
            cur.close()
            c.close()
        except Error as e:
            print(f"[DB Error] upsert_client: {e}")

    def set_offline(self, pc_name):
        """Mark client status as offline."""
        try:
            c = self._conn()
            cur = c.cursor()
            cur.execute(
                "UPDATE clients SET status = 'offline', last_seen = NOW() WHERE pc_name = %s",
                (pc_name,),
            )
            c.commit()
            cur.close()
            c.close()
        except Error as e:
            print(f"[DB Error] set_offline: {e}")

    def set_all_offline(self):
        """Reset all clients to offline (used on server startup/shutdown)."""
        try:
            c = self._conn()
            cur = c.cursor()
            cur.execute("UPDATE clients SET status = 'offline'")
            c.commit()
            cur.close()
            c.close()
        except Error as e:
            print(f"[DB Error] set_all_offline: {e}")

    def all_clients(self):
        """Fetch all recorded clients."""
        try:
            c = self._conn()
            cur = c.cursor(dictionary=True)
            cur.execute(
                """
                SELECT
                    pc_name,
                    ip,
                    COALESCE(status, 'offline') AS status,
                    COALESCE(cpu_usage, 0.0) AS cpu_usage,
                    COALESCE(ram_usage, 0.0) AS ram_usage,
                    COALESCE(os_info, '') AS os_info,
                    last_seen
                FROM clients
                ORDER BY pc_name
                """
            )
            rows = cur.fetchall()
            cur.close()
            c.close()
            return rows
        except Error as e:
            print(f"[DB Error] all_clients: {e}")
            return []

    # ── Messages & Activity Logs ──────────────────────────────
    def save_msg(self, sender, receiver, text):
        """Save chat/broadcast message."""
        try:
            c = self._conn()
            cur = c.cursor()
            cur.execute(
                "INSERT INTO messages(sender, receiver, message) VALUES(%s, %s, %s)",
                (sender, receiver, text),
            )
            c.commit()
            cur.close()
            c.close()
        except Error as e:
            print(f"[DB Error] save_msg: {e}")

    def all_messages(self, limit=100):
        """Fetch recent message history."""
        try:
            c = self._conn()
            cur = c.cursor(dictionary=True)
            cur.execute("SELECT * FROM messages ORDER BY time DESC LIMIT %s", (int(limit),))
            rows = cur.fetchall()
            cur.close()
            c.close()
            return rows
        except Error as e:
            print(f"[DB Error] all_messages: {e}")
            return []

    def log(self, pc_name, action):
        """Save system event log."""
        try:
            c = self._conn()
            cur = c.cursor()
            cur.execute(
                "INSERT INTO activity_logs(pc_name, action) VALUES(%s, %s)",
                (pc_name, action),
            )
            c.commit()
            cur.close()
            c.close()
        except Error as e:
            print(f"[DB Error] log: {e}")

    def all_logs(self, limit=200):
        """Fetch recent activity logs."""
        try:
            c = self._conn()
            cur = c.cursor(dictionary=True)
            cur.execute("SELECT * FROM activity_logs ORDER BY time DESC LIMIT %s", (int(limit),))
            rows = cur.fetchall()
            cur.close()
            c.close()
            return rows
        except Error as e:
            print(f"[DB Error] all_logs: {e}")
            return []

    def all_usb_logs(self, limit=200):
        """Fetch USB drive detection event logs."""
        try:
            c = self._conn()
            cur = c.cursor(dictionary=True)
            cur.execute(
                "SELECT * FROM activity_logs WHERE action LIKE 'USB Detected%' ORDER BY time DESC LIMIT %s",
                (int(limit),),
            )
            rows = cur.fetchall()
            cur.close()
            c.close()
            return rows
        except Error as e:
            print(f"[DB Error] all_usb_logs: {e}")
            return []


    # ── Browser Blocker Domain Records ────────────────────────
    def save_blocked_domain(self, pc_name, domain, is_blocked):
        """Save or update domain blocking state for PC or 'ALL'."""
        dom = domain.lower().strip()
        if not dom:
            return
        try:
            c = self._conn()
            cur = c.cursor()
            cur.execute(
                """
                INSERT INTO blocked_websites (pc_name, domain, is_blocked, updated_at)
                VALUES (%s, %s, %s, NOW())
                ON DUPLICATE KEY UPDATE
                  is_blocked = VALUES(is_blocked),
                  updated_at = NOW()
                """,
                (pc_name, dom, 1 if is_blocked else 0),
            )
            if pc_name == "ALL":
                # Global 'ALL' rule overrides and clears any stale per-PC rule for this domain
                cur.execute(
                    "DELETE FROM blocked_websites WHERE LOWER(domain) = %s AND pc_name <> 'ALL'",
                    (dom,),
                )
            elif dom != "__full_browser__":
                # Ensure custom domains added for a specific PC also exist in the global 'ALL' catalog (default allowed)
                cur.execute(
                    """
                    INSERT IGNORE INTO blocked_websites (pc_name, domain, is_blocked, updated_at)
                    VALUES ('ALL', %s, 0, NOW())
                    """,
                    (dom,),
                )
            c.commit()
            cur.close()
            c.close()
        except Error as e:
            print(f"[DB Error] save_blocked_domain: {e}")

    def get_blocked_domains(self, pc_name="ALL"):
        """Get active domain blocklist map for specific target PC or ALL."""
        try:
            c = self._conn()
            cur = c.cursor(dictionary=True)
            if pc_name == "ALL":
                cur.execute(
                    """
                    SELECT domain, is_blocked, pc_name
                    FROM blocked_websites
                    WHERE pc_name = 'ALL'
                    ORDER BY domain ASC
                    """
                )
            else:
                cur.execute(
                    """
                    SELECT domain, is_blocked, pc_name
                    FROM blocked_websites
                    WHERE pc_name = %s OR pc_name = 'ALL'
                    ORDER BY domain ASC
                    """,
                    (pc_name,),
                )
            rows = cur.fetchall()
            cur.close()
            c.close()

            blocked_map = {}
            for r in rows:
                dom = r["domain"].lower().strip()
                if dom not in blocked_map or r["pc_name"] == pc_name:
                    blocked_map[dom] = bool(r["is_blocked"])
            return blocked_map
        except Error as e:
            print(f"[DB Error] get_blocked_domains: {e}")
            return {}

    def get_all_browser_rules(self):
        """Fetch all browser block rules from database."""
        try:
            c = self._conn()
            cur = c.cursor(dictionary=True)
            cur.execute("SELECT * FROM blocked_websites ORDER BY pc_name, domain")
            rows = cur.fetchall()
            cur.close()
            c.close()
            return rows
        except Error as e:
            print(f"[DB Error] get_all_browser_rules: {e}")
            return []


# ══════════════════════════════════════════════════════════════
# 2. BROWSER BLOCKER BACKEND SERVICE
# ══════════════════════════════════════════════════════════════

FULL_BROWSER_KEY = "__full_browser__"


class BrowserBlockerBackend:
    """Backend engine for Website & AI blocking commands."""

    def __init__(self, db_manager, network_server):
        self.db = db_manager
        self.server = network_server
        self._seed_default_sites()

    def _seed_default_sites(self):
        """Seed default websites into database if rules table is empty."""
        rules = self.db.get_all_browser_rules()
        existing_all = {
            r["domain"].lower().strip()
            for r in rules
            if r.get("pc_name") == "ALL" and r.get("domain")
        }
        for site in DEFAULT_BLOCKED_SITES:
            if site.lower().strip() not in existing_all:
                self.db.save_blocked_domain(pc_name="ALL", domain=site, is_blocked=False)

    def set_domain_block_state(self, pc_name, domain, is_blocked):
        """Block or unblock a single domain for target PC or ALL PCs."""
        domain = domain.lower().strip()
        if not domain or domain == FULL_BROWSER_KEY:
            return False

        self.db.save_blocked_domain(pc_name, domain, is_blocked)
        action_str = "BLOCK" if is_blocked else "UNBLOCK"
        self.db.log(pc_name, f"Website {action_str}: {domain}")

        msg_type = MSG_BLOCK_WEBSITE if is_blocked else MSG_UNBLOCK_WEBSITE
        payload = {"type": msg_type, "domain": domain, "target": pc_name}

        if pc_name == "ALL":
            self.server.broadcast(payload)
        else:
            self.server.send_to_client(pc_name, payload)

        return True

    def block_all_domains(self, pc_name, domain_list):
        """Block all domains in list for target PC or ALL and sync in one shot."""
        all_db_domains = [
            (r.get("domain") or "").lower().strip()
            for r in self.db.get_all_browser_rules()
        ]
        existing = list(self.db.get_blocked_domains(pc_name).keys())
        all_targets = {
            d.lower().strip()
            for d in (list(domain_list or []) + existing + all_db_domains + list(DEFAULT_BLOCKED_SITES))
            if d and d.lower().strip() != FULL_BROWSER_KEY
        }
        for dom in sorted(all_targets):
            self.db.save_blocked_domain(pc_name, dom, is_blocked=True)

        self.db.log(pc_name, f"Website BLOCK ALL ({len(all_targets)} sites)")
        self._sync_target(pc_name)

    def unblock_all_domains(self, pc_name, domain_list):
        """Unblock all domains in list for target PC or ALL and sync in one shot."""
        all_db_domains = [
            (r.get("domain") or "").lower().strip()
            for r in self.db.get_all_browser_rules()
        ]
        existing = list(self.db.get_blocked_domains(pc_name).keys())
        all_targets = {
            d.lower().strip()
            for d in (list(domain_list or []) + existing + all_db_domains + list(DEFAULT_BLOCKED_SITES))
            if d and d.lower().strip() != FULL_BROWSER_KEY
        }
        for dom in sorted(all_targets):
            self.db.save_blocked_domain(pc_name, dom, is_blocked=False)

        self.db.log(pc_name, f"Website UNBLOCK ALL ({len(all_targets)} sites)")
        self._sync_target(pc_name)

    def set_full_browser_block(self, pc_name, is_blocked):
        """Block or unblock ALL browser access (Chrome, Edge, Firefox) for target PC or ALL PCs."""
        self.db.save_blocked_domain(pc_name, FULL_BROWSER_KEY, is_blocked)
        action_str = (
            "FULL BROWSER BLOCK (NO INTERNET ACCESS)"
            if is_blocked
            else "FULL BROWSER UNBLOCK (INTERNET RESTORED)"
        )
        self.db.log(pc_name, f"Browser Security: {action_str}")

        msg_type = MSG_BLOCK_ALL_BROWSERS if is_blocked else MSG_UNBLOCK_ALL_BROWSERS
        payload = {"type": msg_type, "target": pc_name}

        if pc_name == "ALL":
            self.server.broadcast(payload)
        else:
            self.server.send_to_client(pc_name, payload)

        return True

    def _sync_target(self, pc_name):
        """Sync updated blocklist to a specific client or all connected clients."""
        if pc_name == "ALL":
            for client_pc in self.server.connected_names():
                self.sync_client_blocklist(client_pc)
        else:
            self.sync_client_blocklist(pc_name)

    def sync_client_blocklist(self, pc_name):
        """Send complete list of active blocked domains & full browser block state when client connects."""
        blocked_map = self.db.get_blocked_domains(pc_name)
        blocked_domains = [
            dom
            for dom, is_b in blocked_map.items()
            if is_b and dom.lower().strip() != FULL_BROWSER_KEY
        ]
        full_browser_blocked = bool(blocked_map.get(FULL_BROWSER_KEY, False))

        payload = {
            "type": MSG_SYNC_BLOCKLIST,
            "blocked_domains": blocked_domains,
            "full_browser_blocked": full_browser_blocked,
        }
        self.server.send_to_client(pc_name, payload)



# ══════════════════════════════════════════════════════════════
# 3. NETWORK SOCKET SERVER (LabServer)
# ══════════════════════════════════════════════════════════════

class LabServer:
    """Multi-threaded TCP Socket Server for Lab PCs."""

    def __init__(self, db_manager=None):
        self.db = db_manager or DatabaseManager()
        self.clients = {}  # pc_name -> socket
        self.client_ips = {}  # pc_name -> ip
        self._lock = threading.Lock()
        self._send_lock = threading.Lock()
        self._server_sock = None
        self.running = False
        self._cb = None

    def set_callback(self, fn):
        self._cb = fn

    def notify(self, event, data=None):
        if self._cb:
            self._cb(event, data or {})

    def start(self, host=SERVER_HOST, port=SERVER_PORT):
        if self.running:
            return
        self.db.set_all_offline()
        self.running = True
        threading.Thread(target=self._listen_loop, args=(host, port), daemon=True).start()

    def stop(self):
        self.running = False
        if self._server_sock:
            try:
                self._server_sock.close()
            except OSError:
                pass
            self._server_sock = None

        with self._lock:
            for sock in self.clients.values():
                try:
                    sock.close()
                except OSError:
                    pass
            self.clients.clear()
            self.client_ips.clear()
        self.db.set_all_offline()

    def _listen_loop(self, host, port):
        try:
            self._server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self._server_sock.bind((host, port))
            self._server_sock.listen(50)
            self.notify("started", {"host": host, "port": port})
        except Exception as e:
            self.running = False
            self.notify("error", {"msg": f"Failed to start server: {e}"})
            return

        while self.running:
            try:
                sock, addr = self._server_sock.accept()
                threading.Thread(target=self._client_handler, args=(sock, addr), daemon=True).start()
            except OSError:
                break
            except Exception as e:
                print(f"[Socket Error] Accept failed: {e}")
                break

    def _client_handler(self, sock, addr):
        pc_name = None
        ip = addr[0]
        buf = ""

        try:
            sock.settimeout(CLIENT_TIMEOUT)
            while self.running:
                try:
                    chunk = sock.recv(4096)
                except socket.timeout:
                    print(f"[Server Timeout] No heartbeat from {pc_name or ip} within {CLIENT_TIMEOUT}s")
                    break
                if not chunk:
                    break
                buf += chunk.decode("utf-8", errors="replace")

                while "\n" in buf:
                    line, buf = buf.split("\n", 1)
                    line = line.strip()
                    if not line:
                        continue

                    try:
                        msg = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    if not isinstance(msg, dict):
                        continue

                    mtype = msg.get("type")
                    c_name = msg.get("pc_name") or pc_name or f"PC-{ip}"

                    if mtype == MSG_REGISTER:
                        pc_name = c_name
                        old_sock = None
                        with self._lock:
                            old_sock = self.clients.get(pc_name)
                            self.clients[pc_name] = sock
                            self.client_ips[pc_name] = ip

                        if old_sock and old_sock is not sock:
                            try:
                                old_sock.close()
                            except OSError:
                                pass

                        cpu = msg.get("cpu", 0)
                        ram = msg.get("ram", 0)
                        os_info = msg.get("os", "")
                        self.db.upsert_client(pc_name, ip, cpu, ram, os_info)
                        self.db.log(pc_name, f"Connected from {ip}")

                        self._send(sock, {"type": MSG_ACK, "message": f"Welcome {pc_name}"})
                        self.notify("connected", {"pc_name": pc_name, "ip": ip})

                    elif mtype == MSG_STATUS:
                        if pc_name:
                            cpu = msg.get("cpu", 0)
                            ram = msg.get("ram", 0)
                            os_info = msg.get("os", "")
                            self.db.upsert_client(pc_name, ip, cpu, ram, os_info)
                            self.notify("status", {"pc_name": pc_name, "cpu": cpu, "ram": ram})

                    elif mtype == MSG_CLIENT_MSG:
                        text = msg.get("message", "")
                        self.db.save_msg(sender=pc_name or ip, receiver="SERVER", text=text)
                        self.notify("msg_in", {"from": pc_name, "message": text})

                    elif mtype == MSG_USB_DETECTED:
                        drive_letter = msg.get("drive") or "Unknown"
                        log_action = f"USB Detected: Drive {drive_letter}"
                        self.db.log(pc_name, log_action)
                        self.notify("usb_detected", {"pc_name": pc_name, "drive": drive_letter, "action": log_action})

                    elif mtype == MSG_PONG:
                        pass

                    elif mtype == MSG_DISCONNECT:
                        break


        except Exception as e:
            print(f"[Server Handler Error] ({pc_name}): {e}")

        finally:
            if pc_name:
                was_current = False
                with self._lock:
                    if self.clients.get(pc_name) is sock:
                        del self.clients[pc_name]
                        self.client_ips.pop(pc_name, None)
                        was_current = True
                if was_current:
                    self.db.set_offline(pc_name)
                    self.db.log(pc_name, "Disconnected")
                    self.notify("disconnected", {"pc_name": pc_name})

            try:
                sock.close()
            except OSError:
                pass

    def connected_names(self):
        with self._lock:
            return list(self.clients.keys())

    def send_to_client(self, pc_name, data):
        with self._lock:
            sock = self.clients.get(pc_name)
        if sock:
            return self._send(sock, data)
        return False

    def broadcast(self, data):
        with self._lock:
            target_socks = list(self.clients.values())

        success_count = 0
        for sock in target_socks:
            if self._send(sock, data):
                success_count += 1
        return success_count > 0

    def send_all(self, text):
        payload = {"type": MSG_SERVER_MSG, "from": "SERVER", "message": text}
        ok = self.broadcast(payload)
        if ok:
            self.db.save_msg(sender="SERVER", receiver="ALL", text=text)
            self.notify("msg_sent", {"text": text})
        return ok

    def send_shutdown(self, pc_name, delay=REMOTE_SHUTDOWN_DELAY_SECONDS):
        payload = {"type": MSG_SHUTDOWN, "delay": delay}
        ok = self.send_to_client(pc_name, payload)
        if ok:
            self.db.log(pc_name, f"Remote shutdown requested ({delay}s delay)")
            self.notify("shutdown_sent", {"pc_name": pc_name})
        return ok

    def send_shutdown_all(self, delay=REMOTE_SHUTDOWN_DELAY_SECONDS):
        """Send remote shutdown command to all currently connected PCs."""
        payload = {"type": MSG_SHUTDOWN, "delay": delay}
        targets = self.connected_names()
        sent_to = []
        for pc_name in targets:
            if self.send_to_client(pc_name, payload):
                self.db.log(pc_name, f"Remote shutdown requested (ALL, {delay}s delay)")
                sent_to.append(pc_name)
        if sent_to:
            self.notify("shutdown_all_sent", {"count": len(sent_to), "pcs": sent_to})
        return sent_to

    def _send(self, sock, data):
        try:
            payload_bytes = (json.dumps(data) + "\n").encode("utf-8")
            with self._send_lock:
                sock.sendall(payload_bytes)
            return True
        except OSError:
            return False
