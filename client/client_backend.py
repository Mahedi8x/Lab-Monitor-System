# Client backend: TCP connection, CPU/RAM telemetry, USB watcher, website blocker, and shutdown

import ctypes
import json
import os
import platform
import re
import socket
import subprocess
import sys
import threading
import time
import psutil

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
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
    SERVER_IP,
    SERVER_PORT,
    UPDATE_INTERVAL,
)

IS_WINDOWS = platform.system().lower() == "windows"
MARKER_START = "# === LAB_MONITOR_BLOCKLIST_START ==="
MARKER_END = "# === LAB_MONITOR_BLOCKLIST_END ==="
WM_CLOSE = 0x0010


def _run_hidden(cmd, timeout=10):
    """Run an OS command without popping up a terminal window on Windows."""
    flags = subprocess.CREATE_NO_WINDOW if (IS_WINDOWS and hasattr(subprocess, "CREATE_NO_WINDOW")) else 0
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, creationflags=flags)


class SystemControl:
    """Executes local OS shutdown when requested by the Lab Admin."""

    @staticmethod
    def execute_shutdown(delay_seconds=5):
        system = platform.system().lower()
        delay = max(int(delay_seconds or 5), 0)

        if system == "windows":
            cmd = ["shutdown", "/s", "/t", str(delay), "/c", "Remote shutdown requested by Lab Monitor Admin"]
        elif system == "linux":
            cmd = ["shutdown", "-h", "now" if delay < 60 else f"+{delay // 60}"]
        elif system == "darwin":
            cmd = ["osascript", "-e", 'tell application "System Events" to shut down']
        else:
            return False, f"Unsupported OS: {platform.system()}"

        try:
            result = _run_hidden(cmd, timeout=10)
            if result.returncode == 0:
                return True, "Shutdown scheduled successfully"
            return False, result.stderr or "Shutdown command failed"
        except Exception as e:
            return False, str(e)


class WebsiteBlocker:
    """
    Blocks restricted websites and browsers using 3 layers:
      1. Hosts file entries + native Windows DNS cache flush
      2. Chrome/Edge Secure DNS (DoH) disabled via winreg
      3. Real-time active browser window and process monitor
    """

    BROWSER_PROCESSES = {
        "chrome.exe", "msedge.exe", "opera.exe", "opera_gx.exe",
        "firefox.exe", "brave.exe", "vivaldi.exe", "chromium.exe",
        "ucbrowser.exe", "waterfox.exe", "palemoon.exe", "seamonkey.exe",
        "maxthon.exe", "thorium.exe", "arc.exe", "zen.exe", "tor.exe",
        "dragon.exe", "iridium.exe", "slimjet.exe", "centbrowser.exe",
        "epic.exe", "yandex.exe", "iexplore.exe",
    }

    DOMAIN_LINKED_APPS = {
        "chatgpt.exe": {"chatgpt.com", "openai.com"},
        "discord.exe": {"discord.com", "discord.gg"},
    }

    GENERIC_SUBDOMAINS = {
        "www", "web", "app", "chat", "mail", "docs", "m", "mobile",
        "login", "auth", "account", "accounts", "my", "portal", "api", "dev", "beta",
    }

    BROWSER_TITLE_SUFFIXES = (
        " - google chrome",
        " - microsoft edge",
        " - microsoft\u200b edge",
        " - mozilla firefox",
        " — mozilla firefox",
        " - brave",
        " - opera",
        " - opera gx",
        " - vivaldi",
    )

    SAFE_NEWTAB_TITLES = {
        "new tab", "start page", "speed dial", "google chrome",
        "microsoft edge", "mozilla firefox", "brave", "opera", "about:blank",
    }

    def __init__(self, callback=None):
        self.blocked_domains = set()
        self.full_browser_blocked = False
        self.hosts_path = r"C:\Windows\System32\drivers\etc\hosts" if IS_WINDOWS else "/etc/hosts"
        self._hosts_lock = threading.Lock()
        self._cb = callback
        self.running = True

        self._ensure_system_proxy_off()
        self._disable_browser_doh()
        threading.Thread(target=self._monitor_windows_loop, daemon=True).start()

    def set_callback(self, fn):
        self._cb = fn

    def notify(self, event, data=None):
        if self._cb:
            self._cb(event, data or {})

    def block_domain(self, domain):
        domain = domain.lower().strip()
        if domain and domain != "__full_browser__":
            self.blocked_domains.add(domain)
            self.apply_rules()

    def unblock_domain(self, domain):
        domain = domain.lower().strip()
        if domain in self.blocked_domains:
            self.blocked_domains.remove(domain)
            self.apply_rules()

    def sync_blocklist(self, domain_list):
        self.blocked_domains = {
            d.lower().strip()
            for d in domain_list
            if d and d.strip() and d.lower().strip() != "__full_browser__"
        }
        self.apply_rules()

    def apply_rules(self):
        threading.Thread(target=self._write_hosts_file, daemon=True).start()
        return True

    def _write_hosts_file(self):
        if not os.path.exists(self.hosts_path):
            return False

        with self._hosts_lock:
            try:
                with open(self.hosts_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()

                # Remove old blocklist section if present
                if MARKER_START in content and MARKER_END in content:
                    before = content.split(MARKER_START)[0]
                    after = content.split(MARKER_END)[1]
                    clean_content = before.rstrip() + "\n" + after.lstrip()
                else:
                    clean_content = content.rstrip() + "\n"

                active_domains = sorted(self.blocked_domains)
                if active_domains:
                    lines = [MARKER_START]
                    for domain in active_domains:
                        lines.append(f"0.0.0.0 {domain}")
                        lines.append(f"127.0.0.1 {domain}")
                        lines.append(f"::1 {domain}")
                        if not domain.startswith("www."):
                            lines.append(f"0.0.0.0 www.{domain}")
                            lines.append(f"127.0.0.1 www.{domain}")
                            lines.append(f"::1 www.{domain}")
                    lines.append(MARKER_END)
                    final_content = clean_content + "\n" + "\n".join(lines) + "\n"
                else:
                    final_content = clean_content

                if content.strip() == final_content.strip():
                    return True

                with open(self.hosts_path, "w", encoding="utf-8") as f:
                    f.write(final_content)

                self._flush_dns()
                return True

            except PermissionError:
                # Non-admin mode: skip hosts write silently; Layer 3 still enforces blocking
                return False
            except Exception as e:
                print(f"[Blocker Error] {e}")
                return False

    @staticmethod
    def _disable_browser_doh():
        """Disable Chrome & Edge DNS-over-HTTPS via Windows Registry (no PowerShell)."""
        if not IS_WINDOWS:
            return
        try:
            import winreg
            subkeys = (
                r"SOFTWARE\Policies\Google\Chrome",
                r"SOFTWARE\Policies\Microsoft\Edge",
            )
            for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
                for subkey in subkeys:
                    try:
                        with winreg.CreateKeyEx(hive, subkey, 0, winreg.KEY_SET_VALUE) as key:
                            winreg.SetValueEx(key, "BuiltInDnsClientEnabled", 0, winreg.REG_DWORD, 0)
                            winreg.SetValueEx(key, "DnsOverHttpsMode", 0, winreg.REG_SZ, "off")
                    except OSError:
                        pass
        except Exception:
            pass

    @staticmethod
    def _flush_dns():
        try:
            if IS_WINDOWS:
                ctypes.windll.dnsapi.DnsFlushResolverCache()
            elif platform.system().lower() == "darwin":
                _run_hidden(["killall", "-HUP", "mDNSResponder"], timeout=5)
        except Exception:
            pass

    @staticmethod
    def _ensure_system_proxy_off():
        """Keep global Windows proxy disabled so non-browser apps never lose internet."""
        if not IS_WINDOWS:
            return
        try:
            import winreg
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 0)
            ctypes.windll.wininet.InternetSetOptionW(0, 39, 0, 0)
            ctypes.windll.wininet.InternetSetOptionW(0, 37, 0, 0)
        except Exception:
            pass

    def set_full_browser_block(self, is_blocked):
        self.full_browser_blocked = bool(is_blocked)
        self._ensure_system_proxy_off()
        if self.full_browser_blocked:
            self._close_all_browsers()
            self.notify("full_browser_blocked", {})
        else:
            self.notify("full_browser_unblocked", {})

    @staticmethod
    def _get_process_name(hwnd):
        pid = ctypes.c_ulong()
        ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value:
            return ""
        try:
            return psutil.Process(pid.value).name().lower()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return ""

    @staticmethod
    def _get_window_title(hwnd):
        user32 = ctypes.windll.user32
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return ""
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        return buf.value

    @classmethod
    def _close_all_browsers(cls):
        """Close only web browser processes listed in BROWSER_PROCESSES."""
        if not IS_WINDOWS:
            return
        try:
            user32 = ctypes.windll.user32
            hwnd = user32.GetForegroundWindow()
            if hwnd and cls._get_process_name(hwnd) in cls.BROWSER_PROCESSES:
                user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)

            for proc in psutil.process_iter(["pid", "name", "cmdline"]):
                try:
                    pname = (proc.info.get("name") or "").lower()
                    if pname not in cls.BROWSER_PROCESSES:
                        continue
                    cmdline = proc.info.get("cmdline") or []
                    if any(arg.startswith("--type=") for arg in cmdline):
                        continue
                    # Ignore Windows hidden Edge background helper
                    if pname == "msedge.exe":
                        joined = " ".join(cmdline).lower()
                        if "--no-startup-window" in joined or "edge_search_indexer" in joined:
                            continue
                    proc.terminate()
                except (psutil.NoSuchProcess, psutil.AccessDenied, Exception):
                    pass
        except Exception:
            pass

    @classmethod
    def _extract_keyword(cls, domain):
        parts = [p for p in domain.lower().strip().split(".") if p]
        while len(parts) > 1 and parts[0] in cls.GENERIC_SUBDOMAINS:
            parts.pop(0)
        return parts[0] if parts else ""

    @classmethod
    def _clean_title(cls, raw_title):
        title = raw_title.lower().strip()
        for suffix in cls.BROWSER_TITLE_SUFFIXES:
            if title.endswith(suffix):
                return title[:-len(suffix)].strip()
        return title

    @classmethod
    def _matches_domain(cls, page_title, domain):
        keyword = cls._extract_keyword(domain)
        if len(keyword) < 3:
            return False
        if keyword == "google":
            return page_title == "google" or "google search" in page_title or "google.com" in page_title
        if domain in page_title:
            return True
        return bool(re.search(rf"\b{re.escape(keyword)}\b", page_title))

    def _monitor_windows_loop(self):
        if not IS_WINDOWS:
            return

        user32 = ctypes.windll.user32
        while self.running:
            try:
                if self.full_browser_blocked:
                    self._close_all_browsers()

                elif self.blocked_domains:
                    hwnd = user32.GetForegroundWindow()
                    if hwnd:
                        proc_name = self._get_process_name(hwnd)

                        # Close domain-linked desktop app if its website is blocked
                        if proc_name in self.DOMAIN_LINKED_APPS:
                            for dom in self.DOMAIN_LINKED_APPS[proc_name]:
                                if dom in self.blocked_domains:
                                    user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
                                    self.notify("tab_closed", {"title": proc_name, "domain": dom})
                                    break

                        # Close browser window if active tab matches a blocked domain
                        elif proc_name in self.BROWSER_PROCESSES:
                            raw_title = self._get_window_title(hwnd)
                            page_title = self._clean_title(raw_title)
                            if page_title and page_title not in self.SAFE_NEWTAB_TITLES:
                                for domain in list(self.blocked_domains):
                                    if self._matches_domain(page_title, domain):
                                        user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
                                        self.notify("tab_closed", {"title": raw_title, "domain": domain})
                                        break
            except Exception:
                pass
            time.sleep(0.5)


class LabClient:
    """TCP socket client for Student Workstation Agent."""

    def __init__(self):
        self._sock = None
        self._send_lock = threading.Lock()
        self.running = False
        self._connecting = False
        self._shutdown_started = False
        self._connect_seq = 0
        self.pc_name = platform.node() or "Unknown-PC"
        self.os_info = f"{platform.system()} {platform.release()}"
        self._cb = None
        self._buf = ""
        self.web_blocker = WebsiteBlocker()

    def set_callback(self, fn):
        self._cb = fn

    def notify(self, event, data=None):
        if self._cb:
            self._cb(event, data or {})

    def cpu(self):
        return psutil.cpu_percent(interval=None)

    def ram(self):
        return psutil.virtual_memory().percent

    def connect(self, server_ip=SERVER_IP, port=SERVER_PORT):
        if self.running or self._connecting:
            return
        self._connecting = True
        self._connect_seq += 1
        token = self._connect_seq
        self.notify("connecting", {"server": server_ip, "port": port})
        threading.Thread(target=self._connect_worker, args=(server_ip, port, token), daemon=True).start()

    def _connect_worker(self, server_ip, port, token):
        sock = None
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(8)
            sock.connect((server_ip, port))
            sock.settimeout(None)

            # Abort if user clicked Cancel while connecting
            if token != self._connect_seq or not self._connecting:
                sock.close()
                return

            self._sock = sock
            self.running = True
            self._connecting = False
            self._shutdown_started = False
            self._buf = ""

            psutil.cpu_percent(interval=None)
            self._push({
                "type": MSG_REGISTER,
                "pc_name": self.pc_name,
                "cpu": self.cpu(),
                "ram": self.ram(),
                "os": self.os_info,
            })

            threading.Thread(target=self._recv_loop, daemon=True).start()
            threading.Thread(target=self._status_loop, daemon=True).start()
            threading.Thread(target=self._usb_monitor_loop, daemon=True).start()
            self.notify("connected", {"server": server_ip, "port": port})

        except Exception as e:
            if token == self._connect_seq and self._connecting:
                self.running = False
                self._connecting = False
                if sock:
                    try:
                        sock.close()
                    except OSError:
                        pass
                self.notify("error", {"msg": f"Connection failed: {e}"})

    def disconnect(self):
        was_active = self.running or self._connecting
        self.running = False
        self._connecting = False
        self._connect_seq += 1
        try:
            self._push({"type": MSG_DISCONNECT, "pc_name": self.pc_name})
        except OSError:
            pass
        if self._sock:
            try:
                self._sock.close()
            except OSError:
                pass
            self._sock = None
        if self.web_blocker.full_browser_blocked:
            self.web_blocker.set_full_browser_block(False)
        if was_active:
            self.notify("disconnected")

    def send_message(self, text):
        ok = self._push({"type": MSG_CLIENT_MSG, "pc_name": self.pc_name, "message": text})
        if ok:
            self.notify("msg_sent", {"text": text})
        return ok

    def _recv_loop(self):
        while self.running:
            try:
                chunk = self._sock.recv(4096)
                if not chunk:
                    break
                self._buf += chunk.decode("utf-8", errors="replace")
                while "\n" in self._buf:
                    line, self._buf = self._buf.split("\n", 1)
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        msg = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if isinstance(msg, dict):
                        self._handle_message(msg)
            except OSError:
                break
            except Exception as e:
                print(f"[Client Recv Error] {e}")
                break

        if self.running:
            self.running = False
            self.notify("disconnected")

    @staticmethod
    def _is_removable_drive(part):
        if "removable" in (part.opts or "").lower():
            return True
        if IS_WINDOWS:
            try:
                return ctypes.windll.kernel32.GetDriveTypeW(part.device) == 2
            except Exception:
                return False
        return False

    def _usb_monitor_loop(self):
        seen_drives = set()
        while self.running:
            try:
                current_drives = {
                    p.device for p in psutil.disk_partitions(all=True)
                    if self._is_removable_drive(p)
                }
                for drive in sorted(current_drives - seen_drives):
                    detected_time = time.strftime("%Y-%m-%d %H:%M:%S")
                    self.notify("usb_detected_local", {"drive": drive, "time": detected_time})
                    self._push({
                        "type": MSG_USB_DETECTED,
                        "pc_name": self.pc_name,
                        "drive": drive,
                        "time": detected_time,
                    })
                seen_drives = current_drives
            except Exception as e:
                print(f"[USB Monitor Error] {e}")
            time.sleep(3.0)

    def _status_loop(self):
        time.sleep(UPDATE_INTERVAL)
        while self.running:
            cpu = self.cpu()
            ram = self.ram()
            ok = self._push({
                "type": MSG_STATUS,
                "pc_name": self.pc_name,
                "cpu": cpu,
                "ram": ram,
                "os": self.os_info,
            })
            if ok:
                self.notify("status_sent", {"cpu": cpu, "ram": ram})
            else:
                self.running = False
                self.notify("disconnected")
                break
            time.sleep(UPDATE_INTERVAL)

    def _handle_message(self, msg):
        mtype = msg.get("type", "")
        if mtype == MSG_ACK:
            self.notify("ack", {"message": msg.get("message", "")})
        elif mtype == MSG_SERVER_MSG:
            self.notify("msg_in", {"from": msg.get("from", "SERVER"), "message": msg.get("message", "")})
        elif mtype == MSG_PING:
            self._push({"type": MSG_PONG, "pc_name": self.pc_name})
        elif mtype == MSG_SHUTDOWN:
            self._handle_shutdown(msg)
        elif mtype == MSG_BLOCK_WEBSITE:
            dom = msg.get("domain", "")
            if dom:
                self.web_blocker.block_domain(dom)
                self.notify("website_blocked", {"domain": dom})
        elif mtype == MSG_UNBLOCK_WEBSITE:
            dom = msg.get("domain", "")
            if dom:
                self.web_blocker.unblock_domain(dom)
                self.notify("website_unblocked", {"domain": dom})
        elif mtype == MSG_SYNC_BLOCKLIST:
            domains = msg.get("blocked_domains", [])
            self.web_blocker.sync_blocklist(domains)
            self.web_blocker.set_full_browser_block(bool(msg.get("full_browser_blocked", False)))
            self.notify("website_sync", {"count": len(domains)})
        elif mtype == MSG_BLOCK_ALL_BROWSERS:
            self.web_blocker.set_full_browser_block(True)
        elif mtype == MSG_UNBLOCK_ALL_BROWSERS:
            self.web_blocker.set_full_browser_block(False)

    def _handle_shutdown(self, msg):
        if self._shutdown_started:
            return
        self._shutdown_started = True
        delay = int(msg.get("delay") or REMOTE_SHUTDOWN_DELAY_SECONDS)

        self.notify("shutdown_requested", {"delay": delay})
        self._push({
            "type": MSG_CLIENT_MSG,
            "pc_name": self.pc_name,
            "message": f"Shutdown command received. Shutting down in {delay}s.",
        })

        ok, err = SystemControl.execute_shutdown(delay)
        if ok:
            self.notify("shutdown_started", {"delay": delay})
            time.sleep(min(max(delay, 1), 3))
            self.disconnect()
        else:
            self._shutdown_started = False
            self.notify("error", {"msg": f"Shutdown failed: {err}"})

    def _push(self, data):
        try:
            raw = (json.dumps(data) + "\n").encode("utf-8")
            with self._send_lock:
                if not self._sock:
                    return False
                self._sock.sendall(raw)
            return True
        except OSError:
            return False
