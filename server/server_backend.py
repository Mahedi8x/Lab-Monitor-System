# Server backend: MySQL DatabaseManager, BrowserBlockerBackend, and TCP LabServer

import json
import os
import socket
import sys
import threading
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

FULL_BROWSER_KEY = "__full_browser__"


class DatabaseManager:
    """Handles all MySQL reads and writes for clients, rules, messages, and logs."""

    def __init__(self):
        ensure_schema(verbose=False)

    def _connect(self):
        return mysql.connector.connect(**DB_CONFIG)

    def _run_write(self, sql, params=()):
        """Execute an INSERT / UPDATE / DELETE query safely."""
        try:
            conn = self._connect()
            cur = conn.cursor()
            cur.execute(sql, params)
            conn.commit()
            cur.close()
            conn.close()
        except Error as e:
            print(f"[DB Write Error] {e}")

    def _fetch_all(self, sql, params=()):
        """Execute a SELECT query and return rows as a list of dicts."""
        try:
            conn = self._connect()
            cur = conn.cursor(dictionary=True)
            cur.execute(sql, params)
            rows = cur.fetchall()
            cur.close()
            conn.close()
            return rows
        except Error as e:
            print(f"[DB Read Error] {e}")
            return []

    # Client PC records
    def upsert_client(self, pc_name, ip, cpu, ram, os_info):
        sql = """
            INSERT INTO clients (pc_name, ip, status, cpu_usage, ram_usage, os_info, last_seen)
            VALUES (%s, %s, 'online', %s, %s, %s, NOW())
            ON DUPLICATE KEY UPDATE
                ip = VALUES(ip),
                status = 'online',
                cpu_usage = VALUES(cpu_usage),
                ram_usage = VALUES(ram_usage),
                os_info = VALUES(os_info),
                last_seen = NOW()
        """
        self._run_write(sql, (pc_name, ip, float(cpu or 0), float(ram or 0), os_info or ""))

    def set_offline(self, pc_name):
        self._run_write(
            "UPDATE clients SET status = 'offline', last_seen = NOW() WHERE pc_name = %s",
            (pc_name,),
        )

    def set_all_offline(self):
        self._run_write("UPDATE clients SET status = 'offline'")

    def all_clients(self):
        sql = """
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
        return self._fetch_all(sql)

    # Messages and activity logs
    def save_msg(self, sender, receiver, text):
        self._run_write(
            "INSERT INTO messages (sender, receiver, message, time) VALUES (%s, %s, %s, NOW())",
            (sender, receiver, text),
        )

    def all_messages(self, limit=100):
        return self._fetch_all("SELECT * FROM messages ORDER BY time DESC LIMIT %s", (int(limit),))

    def log(self, pc_name, action):
        self._run_write(
            "INSERT INTO activity_logs (pc_name, action, time) VALUES (%s, %s, NOW())",
            (pc_name, action),
        )

    def all_logs(self, limit=200):
        return self._fetch_all("SELECT * FROM activity_logs ORDER BY time DESC LIMIT %s", (int(limit),))

    def save_usb_detection(self, pc_name, drive, action=None):
        drive_str = str(drive or "Unknown")
        action_str = action or f"USB Detected: Drive {drive_str}"
        self._run_write(
            "INSERT INTO usb_detector (pc_name, drive, action, time) VALUES (%s, %s, %s, NOW())",
            (pc_name, drive_str, action_str),
        )

    def all_usb_logs(self, limit=200):
        return self._fetch_all(
            "SELECT id, pc_name, drive, action, time FROM usb_detector "
            "ORDER BY time DESC, id DESC LIMIT %s",
            (int(limit),),
        )

    # Blocked website rules
    def save_blocked_domain(self, pc_name, domain, is_blocked):
        dom = domain.lower().strip()
        if not dom:
            return
        try:
            conn = self._connect()
            cur = conn.cursor()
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

            # A global 'ALL' rule replaces any old per-PC rule for the same domain
            if pc_name == "ALL":
                cur.execute(
                    "DELETE FROM blocked_websites WHERE LOWER(domain) = %s AND pc_name <> 'ALL'",
                    (dom,),
                )
            elif dom != FULL_BROWSER_KEY:
                cur.execute(
                    "INSERT IGNORE INTO blocked_websites (pc_name, domain, is_blocked, updated_at) "
                    "VALUES ('ALL', %s, 0, NOW())",
                    (dom,),
                )

            conn.commit()
            cur.close()
            conn.close()
        except Error as e:
            print(f"[DB Error] save_blocked_domain: {e}")

    def get_blocked_domains(self, pc_name="ALL"):
        if pc_name == "ALL":
            rows = self._fetch_all(
                "SELECT domain, is_blocked, pc_name FROM blocked_websites WHERE pc_name = 'ALL' ORDER BY domain ASC"
            )
        else:
            rows = self._fetch_all(
                "SELECT domain, is_blocked, pc_name FROM blocked_websites "
                "WHERE pc_name = %s OR pc_name = 'ALL' ORDER BY domain ASC",
                (pc_name,),
            )

        # Specific PC rule overrides the global 'ALL' rule
        blocked_map = {}
        for r in rows:
            dom = r["domain"].lower().strip()
            if dom not in blocked_map or r["pc_name"] == pc_name:
                blocked_map[dom] = bool(r["is_blocked"])
        return blocked_map

    def get_all_browser_rules(self):
        return self._fetch_all("SELECT * FROM blocked_websites ORDER BY pc_name, domain")


class BrowserBlockerBackend:
    """Manages website and full-browser blocking policies and syncs them to clients."""

    def __init__(self, db_manager, network_server):
        self.db = db_manager
        self.server = network_server
        self._seed_default_sites()

    def _seed_default_sites(self):
        existing_all = set()
        for rule in self.db.get_all_browser_rules():
            if rule.get("pc_name") == "ALL" and rule.get("domain"):
                existing_all.add(rule["domain"].lower().strip())

        for site in DEFAULT_BLOCKED_SITES:
            if site.lower().strip() not in existing_all:
                self.db.save_blocked_domain("ALL", site, is_blocked=False)

    def _collect_all_domains(self, pc_name, domain_list):
        targets = set()
        for d in domain_list or []:
            targets.add(d.lower().strip())
        for d in self.db.get_blocked_domains(pc_name).keys():
            targets.add(d.lower().strip())
        for rule in self.db.get_all_browser_rules():
            targets.add((rule.get("domain") or "").lower().strip())
        for d in DEFAULT_BLOCKED_SITES:
            targets.add(d.lower().strip())

        targets.discard("")
        targets.discard(FULL_BROWSER_KEY)
        return sorted(targets)

    def set_domain_block_state(self, pc_name, domain, is_blocked):
        domain = domain.lower().strip()
        if not domain or domain == FULL_BROWSER_KEY:
            return False

        self.db.save_blocked_domain(pc_name, domain, is_blocked)
        action = "BLOCK" if is_blocked else "UNBLOCK"
        self.db.log(pc_name, f"Website {action}: {domain}")

        payload = {
            "type": MSG_BLOCK_WEBSITE if is_blocked else MSG_UNBLOCK_WEBSITE,
            "domain": domain,
            "target": pc_name,
        }
        if pc_name == "ALL":
            self.server.broadcast(payload)
        else:
            self.server.send_to_client(pc_name, payload)
        return True

    def block_all_domains(self, pc_name, domain_list):
        domains = self._collect_all_domains(pc_name, domain_list)
        for dom in domains:
            self.db.save_blocked_domain(pc_name, dom, is_blocked=True)
        self.db.log(pc_name, f"Website BLOCK ALL ({len(domains)} sites)")
        self._sync_target(pc_name)

    def unblock_all_domains(self, pc_name, domain_list):
        domains = self._collect_all_domains(pc_name, domain_list)
        for dom in domains:
            self.db.save_blocked_domain(pc_name, dom, is_blocked=False)
        self.db.log(pc_name, f"Website UNBLOCK ALL ({len(domains)} sites)")
        self._sync_target(pc_name)

    def set_full_browser_block(self, pc_name, is_blocked):
        self.db.save_blocked_domain(pc_name, FULL_BROWSER_KEY, is_blocked)
        status_text = "FULL BROWSER BLOCK" if is_blocked else "FULL BROWSER UNBLOCK"
        self.db.log(pc_name, f"Browser Security: {status_text}")

        payload = {
            "type": MSG_BLOCK_ALL_BROWSERS if is_blocked else MSG_UNBLOCK_ALL_BROWSERS,
            "target": pc_name,
        }
        if pc_name == "ALL":
            self.server.broadcast(payload)
        else:
            self.server.send_to_client(pc_name, payload)
        return True

    def _sync_target(self, pc_name):
        if pc_name == "ALL":
            for client_pc in self.server.connected_names():
                self.sync_client_blocklist(client_pc)
        else:
            self.sync_client_blocklist(pc_name)

    def sync_client_blocklist(self, pc_name):
        blocked_map = self.db.get_blocked_domains(pc_name)
        blocked_domains = [
            dom for dom, blocked in blocked_map.items()
            if blocked and dom != FULL_BROWSER_KEY
        ]
        payload = {
            "type": MSG_SYNC_BLOCKLIST,
            "blocked_domains": blocked_domains,
            "full_browser_blocked": bool(blocked_map.get(FULL_BROWSER_KEY, False)),
        }
        self.server.send_to_client(pc_name, payload)


class LabServer:
    """Multi-threaded TCP socket server for connected student PCs."""

    def __init__(self, db_manager=None):
        self.db = db_manager or DatabaseManager()
        self.clients = {}      # pc_name -> socket
        self.client_ips = {}   # pc_name -> ip address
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
        buffer = ""

        try:
            sock.settimeout(CLIENT_TIMEOUT)
            while self.running:
                try:
                    chunk = sock.recv(4096)
                except socket.timeout:
                    print(f"[Timeout] No heartbeat from {pc_name or ip}")
                    break
                if not chunk:
                    break

                buffer += chunk.decode("utf-8", errors="replace")
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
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
                    name = msg.get("pc_name") or pc_name or f"PC-{ip}"

                    if mtype == MSG_REGISTER:
                        pc_name = name
                        with self._lock:
                            old_sock = self.clients.get(pc_name)
                            self.clients[pc_name] = sock
                            self.client_ips[pc_name] = ip

                        if old_sock and old_sock is not sock:
                            try:
                                old_sock.close()
                            except OSError:
                                pass

                        self.db.upsert_client(pc_name, ip, msg.get("cpu", 0), msg.get("ram", 0), msg.get("os", ""))
                        self.db.log(pc_name, f"Connected from {ip}")
                        self._send(sock, {"type": MSG_ACK, "message": f"Welcome {pc_name}"})
                        self.notify("connected", {"pc_name": pc_name, "ip": ip})

                    elif mtype == MSG_STATUS and pc_name:
                        cpu = msg.get("cpu", 0)
                        ram = msg.get("ram", 0)
                        self.db.upsert_client(pc_name, ip, cpu, ram, msg.get("os", ""))
                        self.notify("status", {"pc_name": pc_name, "cpu": cpu, "ram": ram})

                    elif mtype == MSG_CLIENT_MSG:
                        text = msg.get("message", "")
                        self.db.save_msg(pc_name or ip, "SERVER", text)
                        self.notify("msg_in", {"from": pc_name, "message": text})

                    elif mtype == MSG_USB_DETECTED:
                        drive = msg.get("drive") or "Unknown"
                        action = f"USB Detected: Drive {drive}"
                        self.db.save_usb_detection(pc_name, drive, action)
                        self.db.log(pc_name, action)
                        self.notify("usb_detected", {"pc_name": pc_name, "drive": drive, "action": action})

                    elif mtype == MSG_DISCONNECT:
                        return

        except Exception as e:
            print(f"[Server Handler Error] ({pc_name}): {e}")

        finally:
            if pc_name:
                still_same_socket = False
                with self._lock:
                    if self.clients.get(pc_name) is sock:
                        del self.clients[pc_name]
                        self.client_ips.pop(pc_name, None)
                        still_same_socket = True
                if still_same_socket:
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
        return self._send(sock, data) if sock else False

    def broadcast(self, data):
        with self._lock:
            sockets = list(self.clients.values())
        sent_any = False
        for sock in sockets:
            if self._send(sock, data):
                sent_any = True
        return sent_any

    def send_all(self, text):
        payload = {"type": MSG_SERVER_MSG, "from": "SERVER", "message": text}
        ok = self.broadcast(payload)
        if ok:
            self.db.save_msg("SERVER", "ALL", text)
            self.notify("msg_sent", {"text": text})
        return ok

    def send_shutdown(self, pc_name, delay=REMOTE_SHUTDOWN_DELAY_SECONDS):
        ok = self.send_to_client(pc_name, {"type": MSG_SHUTDOWN, "delay": delay})
        if ok:
            self.db.log(pc_name, f"Remote shutdown requested ({delay}s delay)")
            self.notify("shutdown_sent", {"pc_name": pc_name})
        return ok

    def send_shutdown_all(self, delay=REMOTE_SHUTDOWN_DELAY_SECONDS):
        payload = {"type": MSG_SHUTDOWN, "delay": delay}
        sent_to = []
        for pc_name in self.connected_names():
            if self.send_to_client(pc_name, payload):
                self.db.log(pc_name, f"Remote shutdown requested (ALL, {delay}s delay)")
                sent_to.append(pc_name)
        if sent_to:
            self.notify("shutdown_all_sent", {"count": len(sent_to), "pcs": sent_to})
        return sent_to

    def _send(self, sock, data):
        try:
            raw = (json.dumps(data) + "\n").encode("utf-8")
            with self._send_lock:
                sock.sendall(raw)
            return True
        except OSError:
            return False
