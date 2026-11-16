"""
==============================================================
  CENTRALIZED COMPUTER LAB MONITORING SYSTEM — CLIENT BACKEND
  File: client/client_backend.py
==============================================================
Network engine, domain hosts blocker, and power execution for Student PC Agent.
"""

import json
import os
import platform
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


# ══════════════════════════════════════════════════════════════
# 1. SYSTEM CONTROL (SHUTDOWN EXECUTION)
# ══════════════════════════════════════════════════════════════

class SystemControl:
    """Manages local operating system actions."""

    @staticmethod
    def execute_shutdown(delay_seconds=5):
        """Execute OS shutdown command after specified delay."""
        system = platform.system().lower()
        delay = max(int(delay_seconds or 5), 0)

        if system == "windows":
            cmd = [
                "shutdown",
                "/s",
                "/t",
                str(delay),
                "/c",
                "Remote shutdown requested by Lab Monitor Admin",
            ]
        elif system == "linux":
            cmd = ["shutdown", "-h", "now" if delay < 60 else f"+{delay // 60}"]
        elif system == "darwin":
            cmd = ["osascript", "-e", 'tell application "System Events" to shut down']
        else:
            return False, f"Unsupported OS: {platform.system()}"

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if res.returncode == 0:
                return True, "Shutdown scheduled successfully"
            return False, res.stderr or "Shutdown command failed"
        except Exception as e:
            return False, str(e)


# ══════════════════════════════════════════════════════════════
# 2. WEBSITE BLOCKER (HOSTS FILE ENGINE)
# ══════════════════════════════════════════════════════════════

MARKER_START = "# === LAB_MONITOR_BLOCKLIST_START ==="
MARKER_END = "# === LAB_MONITOR_BLOCKLIST_END ==="


class WebsiteBlocker:
    """
    Multi-Layer Website Blocker for Student PC Agent.
    Layer 1: Windows System Hosts file modification (127.0.0.1 & 0.0.0.0 & ::1).
    Layer 2: Disable Chrome/Edge Secure DNS (DNS-over-HTTPS) via Registry Policy.
    Layer 3: Active Browser Window Monitor (closes blocked tabs on Chrome/Edge/Firefox).
    """

    def __init__(self, callback=None):
        self.blocked_domains = set()
        self.full_browser_blocked = False
        self.hosts_path = self._get_hosts_filepath()
        self._hosts_lock = threading.Lock()
        self._cb = callback
        self.running = True

        # Ensure any stale proxy lock from a previous crash is cleared on startup
        self._disable_browser_full_block()

        # Disable Chrome/Edge DoH so Chrome obeys hosts file
        self._disable_browser_doh()

        # Start Active Window Enforcer Loop in daemon thread
        threading.Thread(target=self._active_window_monitor_loop, daemon=True).start()

    def set_callback(self, fn):
        self._cb = fn

    def notify(self, event, data=None):
        if self._cb:
            self._cb(event, data or {})

    @staticmethod
    def _get_hosts_filepath():
        if platform.system().lower() == "windows":
            return r"C:\Windows\System32\drivers\etc\hosts"
        return "/etc/hosts"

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
        self.blocked_domains = set(
            d.lower().strip()
            for d in domain_list
            if d and d.strip() and d.lower().strip() != "__full_browser__"
        )
        self.apply_rules()

    def apply_rules(self):
        """Schedule hosts file update asynchronously so socket recv loop never blocks."""
        threading.Thread(target=self._apply_rules_sync, daemon=True).start()
        return True

    def _apply_rules_sync(self):
        """Write blocked domains to Windows hosts file with fallback elevation."""
        if not os.path.exists(self.hosts_path):
            return False

        with self._hosts_lock:
            final_content = None
            try:
                with open(self.hosts_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()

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

                    new_block_text = "\n".join(lines) + "\n"
                    final_content = clean_content + "\n" + new_block_text
                else:
                    final_content = clean_content

                # Skip writing if hosts content is already identical
                if content.strip() == final_content.strip():
                    return True

                with open(self.hosts_path, "w", encoding="utf-8") as f:
                    f.write(final_content)

                self._flush_dns()
                print(f"[Blocker] Applied {len(active_domains)} domain rules to hosts file.")
                return True

            except PermissionError:
                if final_content is not None:
                    print("[Blocker] Direct write denied. Attempting elevated PowerShell write...")
                    return self._elevated_write_hosts(final_content)
                return False
            except Exception as e:
                print(f"[Blocker Error] {e}")
                return False

    def _elevated_write_hosts(self, text_content):
        """PowerShell admin fallback using a temp file to safely write multi-line hosts file."""
        if platform.system().lower() != "windows":
            return False
        try:
            import tempfile

            tmp_path = os.path.join(tempfile.gettempdir(), "lab_monitor_hosts.tmp")
            with open(tmp_path, "w", encoding="utf-8") as f:
                f.write(text_content)

            ps_cmd = (
                f"Start-Process powershell -Verb RunAs -WindowStyle Hidden -Wait "
                f"-ArgumentList '-NoProfile -Command Copy-Item -LiteralPath \"{tmp_path}\" "
                f"-Destination \"{self.hosts_path}\" -Force'"
            )
            subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, timeout=10)
            self._flush_dns()
            return True
        except Exception as e:
            print(f"[Blocker] Elevated write error: {e}")
            return False

    @staticmethod
    def _disable_browser_doh():
        """Disable Chrome & Edge Secure DNS (DoH) via Windows Registry policy."""
        if platform.system().lower() != "windows":
            return
        try:
            for root_hive in ("HKCU", "HKLM"):
                ps_commands = [
                    f'New-Item -Path "{root_hive}:\\SOFTWARE\\Policies\\Google\\Chrome" -Force -ErrorAction SilentlyContinue',
                    f'Set-ItemProperty -Path "{root_hive}:\\SOFTWARE\\Policies\\Google\\Chrome" -Name "BuiltInDnsClientEnabled" -Value 0 -Type DWord -Force -ErrorAction SilentlyContinue',
                    f'Set-ItemProperty -Path "{root_hive}:\\SOFTWARE\\Policies\\Google\\Chrome" -Name "DnsOverHttpsMode" -Value "off" -Type String -Force -ErrorAction SilentlyContinue',
                    f'New-Item -Path "{root_hive}:\\SOFTWARE\\Policies\\Microsoft\\Edge" -Force -ErrorAction SilentlyContinue',
                    f'Set-ItemProperty -Path "{root_hive}:\\SOFTWARE\\Policies\\Microsoft\\Edge" -Name "BuiltInDnsClientEnabled" -Value 0 -Type DWord -Force -ErrorAction SilentlyContinue',
                    f'Set-ItemProperty -Path "{root_hive}:\\SOFTWARE\\Policies\\Microsoft\\Edge" -Name "DnsOverHttpsMode" -Value "off" -Type String -Force -ErrorAction SilentlyContinue',
                ]
                full_cmd = "; ".join(ps_commands)
                subprocess.run(["powershell", "-NoProfile", "-Command", full_cmd], capture_output=True, timeout=5)
        except Exception:
            pass

    @staticmethod
    def _flush_dns():
        try:
            if platform.system().lower() == "windows":
                subprocess.run(["ipconfig", "/flushdns"], capture_output=True, timeout=5)
            elif platform.system().lower() == "darwin":
                subprocess.run(["killall", "-HUP", "mDNSResponder"], capture_output=True, timeout=5)
        except Exception:
            pass

    def set_full_browser_block(self, is_blocked):
        """Block or unblock ALL web browsers (Chrome, Edge, Opera, Firefox, Brave, etc.) ONLY."""
        is_blocked = bool(is_blocked)
        self.full_browser_blocked = is_blocked
        # Always ensure global Windows proxy is OFF so non-browser apps (Discord, ChatGPT app, etc.) are never affected
        self._disable_browser_full_block()
        if is_blocked:
            self._close_all_browser_windows()
            self.notify("full_browser_blocked", {})
        else:
            self.notify("full_browser_unblocked", {})

    @staticmethod
    def _refresh_wininet_proxy():
        """Notify Windows WinINET that proxy settings changed."""
        if platform.system().lower() != "windows":
            return
        try:
            import ctypes

            INTERNET_OPTION_SETTINGS_CHANGED = 39
            INTERNET_OPTION_REFRESH = 37
            ctypes.windll.wininet.InternetSetOptionW(0, INTERNET_OPTION_SETTINGS_CHANGED, 0, 0)
            ctypes.windll.wininet.InternetSetOptionW(0, INTERNET_OPTION_REFRESH, 0, 0)
        except Exception:
            pass

    @classmethod
    def _enable_browser_full_block(cls):
        """
        Browser lock is enforced strictly on web browser processes (BROWSER_PROCESSES)
        without enabling the global Windows System Proxy so desktop apps like Discord/ChatGPT stay unaffected.
        """
        cls._disable_browser_full_block()

    @classmethod
    def _disable_browser_full_block(cls):
        """Ensure Windows Global System Proxy is disabled so desktop apps never lose internet."""
        if platform.system().lower() != "windows":
            return
        try:
            import winreg

            key_path = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS)
            winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 0)
            winreg.CloseKey(key)
            cls._refresh_wininet_proxy()
        except Exception as e:
            print(f"[Blocker Browser Unlock Error] {e}")

    @classmethod
    def _is_background_browser_helper(cls, proc_name, cmdline):
        """Ignore hidden Windows system Edge background helper processes when Edge window is not open."""
        if proc_name == "msedge.exe" and cmdline:
            joined = " ".join(cmdline).lower()
            if "--no-startup-window" in joined or "edge_search_indexer" in joined:
                return True
        return False

    @classmethod
    def _close_all_browser_windows(cls):
        """Close all running web browser applications (Chrome, Edge, Opera, Firefox, Brave, etc.) ONLY."""
        if platform.system().lower() != "windows":
            return
        try:
            import ctypes

            user32 = ctypes.windll.user32
            WM_CLOSE = 0x0010

            # 1. If foreground window is a browser, send WM_CLOSE
            hwnd = user32.GetForegroundWindow()
            if hwnd:
                pid = ctypes.c_ulong()
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if pid.value:
                    try:
                        pname = psutil.Process(pid.value).name().lower()
                        if pname in cls.BROWSER_PROCESSES:
                            user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass

            # 2. Terminate running main web browser processes (strictly in BROWSER_PROCESSES)
            for proc in psutil.process_iter(["pid", "name", "cmdline"]):
                try:
                    pname = (proc.info.get("name") or "").lower()
                    if pname not in cls.BROWSER_PROCESSES:
                        continue
                    cmdline = proc.info.get("cmdline") or []
                    # Only target main browser process (not child renderer/utility or hidden system preloader)
                    if any(arg.startswith("--type=") for arg in cmdline):
                        continue
                    if cls._is_background_browser_helper(pname, cmdline):
                        continue
                    proc.terminate()
                except (psutil.NoSuchProcess, psutil.AccessDenied, Exception):
                    pass
        except Exception:
            pass

    # Strictly web browser executables ONLY (never includes Discord, ChatGPT app, VS Code, etc.)
    BROWSER_PROCESSES = {
        "chrome.exe",         # Google Chrome
        "msedge.exe",         # Microsoft Edge
        "opera.exe",          # Opera Browser
        "opera_gx.exe",       # Opera GX
        "firefox.exe",        # Mozilla Firefox
        "brave.exe",          # Brave Browser
        "vivaldi.exe",        # Vivaldi Browser
        "chromium.exe",       # Chromium
        "ucbrowser.exe",      # UC Browser
        "waterfox.exe",       # Waterfox
        "palemoon.exe",       # Pale Moon
        "seamonkey.exe",      # SeaMonkey
        "maxthon.exe",        # Maxthon
        "thorium.exe",        # Thorium Browser
        "arc.exe",            # Arc Browser
        "zen.exe",            # Zen Browser
        "tor.exe",            # Tor Browser
        "dragon.exe",         # Comodo Dragon
        "iridium.exe",        # Iridium
        "slimjet.exe",        # Slimjet
        "centbrowser.exe",    # CentBrowser
        "epic.exe",           # Epic Privacy Browser
        "yandex.exe",         # Yandex Browser
        "iexplore.exe",       # Internet Explorer
    }

    # Desktop apps linked to specific website domain rules (only blocked if their domain is blocked in the list)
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
        "new tab",
        "start page",
        "speed dial",
        "google",
        "google chrome",
        "microsoft edge",
        "mozilla firefox",
        "brave",
        "opera",
        "about:blank",
    }

    @classmethod
    def _extract_domain_keyword(cls, domain):
        """Extract meaningful brand/site keyword from domain, skipping generic subdomains."""
        parts = [p for p in domain.lower().strip().split(".") if p]
        while len(parts) > 1 and parts[0] in cls.GENERIC_SUBDOMAINS:
            parts.pop(0)
        return parts[0] if parts else ""

    @classmethod
    def _clean_browser_title(cls, raw_title):
        """Strip trailing browser application name (e.g. ' - Google Chrome') from window title."""
        title = raw_title.lower().strip()
        for suffix in cls.BROWSER_TITLE_SUFFIXES:
            if title.endswith(suffix):
                title = title[: -len(suffix)].strip()
                break
        return title

    def _active_window_monitor_loop(self):
        """
        Background loop:
        1. If full_browser_blocked is True: blocks ONLY web browsers in BROWSER_PROCESSES
           (Chrome, Edge, Opera, Firefox, Brave, etc.). Other apps (Discord, ChatGPT app, etc.) are untouched.
        2. If full_browser_blocked is False: allows all browsers to open and only blocks specific websites
           (or domain-linked apps) that are actively blocked in self.blocked_domains.
        """
        if platform.system().lower() != "windows":
            return

        import ctypes
        import re

        user32 = ctypes.windll.user32
        WM_CLOSE = 0x0010

        while self.running:
            try:
                # 1. Enforce Full Browser Block strictly on BROWSER_PROCESSES (even in background)
                if self.full_browser_blocked:
                    self._close_all_browser_windows()

                # 2. Check foreground window for specific blocked website domains
                if self.blocked_domains:
                    hwnd = user32.GetForegroundWindow()
                    if hwnd:
                        pid = ctypes.c_ulong()
                        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                        proc_name = ""
                        if pid.value:
                            try:
                                proc_name = psutil.Process(pid.value).name().lower()
                            except (psutil.NoSuchProcess, psutil.AccessDenied):
                                proc_name = ""

                        # 2a. Check if foreground app is a domain-linked desktop app (only if its domain is blocked)
                        if proc_name in self.DOMAIN_LINKED_APPS:
                            trigger_domains = self.DOMAIN_LINKED_APPS[proc_name]
                            matched_dom = next((d for d in trigger_domains if d in self.blocked_domains), None)
                            if matched_dom:
                                user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
                                self.notify("tab_closed", {"title": proc_name, "domain": matched_dom})

                        # 2b. Check if foreground app is a web browser visiting a blocked website
                        elif proc_name in self.BROWSER_PROCESSES and not self.full_browser_blocked:
                            length = user32.GetWindowTextLengthW(hwnd)
                            if length > 0:
                                buf = ctypes.create_unicode_buffer(length + 1)
                                user32.GetWindowTextW(hwnd, buf, length + 1)
                                page_title = self._clean_browser_title(buf.value)

                                if page_title and page_title not in self.SAFE_NEWTAB_TITLES:
                                    for domain in list(self.blocked_domains):
                                        keyword = self._extract_domain_keyword(domain)
                                        if not keyword or len(keyword) < 3:
                                            continue
                                        if keyword == "google":
                                            matched = "google search" in page_title or "google.com" in page_title
                                        else:
                                            matched = (
                                                domain in page_title
                                                or bool(re.search(rf"\b{re.escape(keyword)}\b", page_title))
                                            )
                                        if matched:
                                            user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
                                            self.notify("tab_closed", {"title": buf.value, "domain": domain})
                                            break
            except Exception:
                pass
            time.sleep(0.5)





# ══════════════════════════════════════════════════════════════
# 3. LAB CLIENT SOCKET ENGINE
# ══════════════════════════════════════════════════════════════

class LabClient:
    """Socket networking engine for student agent."""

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
        timeout = 8
        sock = None
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.connect((server_ip, port))
            sock.settimeout(None)

            if token != self._connect_seq or not self._connecting:
                sock.close()
                return

            self._sock = sock
            self.running = True
            self._connecting = False
            self._shutdown_started = False
            self._buf = ""

            psutil.cpu_percent(interval=None)
            self._push(
                {
                    "type": MSG_REGISTER,
                    "pc_name": self.pc_name,
                    "cpu": self.cpu(),
                    "ram": self.ram(),
                    "os": self.os_info,
                }
            )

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
        try:
            if self._sock:
                self._sock.close()
        except OSError:
            pass
        self._sock = None
        if self.web_blocker.full_browser_blocked:
            self.web_blocker.set_full_browser_block(False)
        if was_active:
            self.notify("disconnected")

    def send_message(self, text):
        ok = self._push(
            {
                "type": MSG_CLIENT_MSG,
                "pc_name": self.pc_name,
                "message": text,
            }
        )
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
                        self._process(msg)
            except OSError:
                break
            except Exception as e:
                print(f"[Client Recv Error] {e}")
                break

        if self.running:
            self.running = False
            self.notify("disconnected")

    @staticmethod
    def _is_removable_partition(part):
        """Return True if a psutil disk partition is a removable USB drive."""
        if "removable" in (part.opts or "").lower():
            return True
        if platform.system().lower() == "windows":
            try:
                import ctypes

                return ctypes.windll.kernel32.GetDriveTypeW(part.device) == 2
            except Exception:
                return False
        return False

    def _usb_monitor_loop(self):
        """
        Background thread polling psutil.disk_partitions() every 3s to detect removable USB drives.
        Also reports any removable USB drives that were already plugged in before connecting.
        """
        previous_drives = set()

        while self.running:
            try:
                current_drives = set()
                for p in psutil.disk_partitions(all=True):
                    if self._is_removable_partition(p):
                        current_drives.add(p.device)

                new_drives = current_drives - previous_drives
                for drive in sorted(new_drives):
                    print(f"[USB DETECTED] Removable drive inserted: {drive}")
                    self.notify("usb_detected_local", {"drive": drive})
                    self._push(
                        {
                            "type": MSG_USB_DETECTED,
                            "pc_name": self.pc_name,
                            "drive": drive,
                        }
                    )
                previous_drives = current_drives
            except Exception as e:
                print(f"[USB Monitor Error] {e}")

            time.sleep(3.0)

    def _status_loop(self):

        time.sleep(UPDATE_INTERVAL)
        while self.running:
            cpu = self.cpu()
            ram = self.ram()
            ok = self._push(
                {
                    "type": MSG_STATUS,
                    "pc_name": self.pc_name,
                    "cpu": cpu,
                    "ram": ram,
                    "os": self.os_info,
                }
            )
            if ok:
                self.notify("status_sent", {"cpu": cpu, "ram": ram})
            else:
                self.running = False
                self.notify("disconnected")
                break
            time.sleep(UPDATE_INTERVAL)

    def _process(self, msg):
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
        self._push(
            {
                "type": MSG_CLIENT_MSG,
                "pc_name": self.pc_name,
                "message": f"Shutdown command received. Shutting down in {delay}s.",
            }
        )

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
            payload_bytes = (json.dumps(data) + "\n").encode("utf-8")
            with self._send_lock:
                if not self._sock:
                    return False
                self._sock.sendall(payload_bytes)
            return True
        except OSError:
            return False
