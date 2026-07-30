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
        self.hosts_path = self._get_hosts_filepath()
        self._cb = callback
        self.running = True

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
        if domain:
            self.blocked_domains.add(domain)
            self.apply_rules()

    def unblock_domain(self, domain):
        domain = domain.lower().strip()
        if domain in self.blocked_domains:
            self.blocked_domains.remove(domain)
            self.apply_rules()

    def sync_blocklist(self, domain_list):
        self.blocked_domains = set(d.lower().strip() for d in domain_list if d.strip())
        self.apply_rules()

    def apply_rules(self):
        """Write blocked domains to Windows hosts file with fallback elevation."""
        if not os.path.exists(self.hosts_path):
            return False

        try:
            with open(self.hosts_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            if MARKER_START in content and MARKER_END in content:
                before = content.split(MARKER_START)[0]
                after = content.split(MARKER_END)[1]
                clean_content = before.rstrip() + "\n" + after.lstrip()
            else:
                clean_content = content.rstrip() + "\n"

            if self.blocked_domains:
                lines = [MARKER_START]
                for domain in sorted(self.blocked_domains):
                    # Redirect to 127.0.0.1, 0.0.0.0, and ::1 for maximum compatibility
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

            with open(self.hosts_path, "w", encoding="utf-8") as f:
                f.write(final_content)

            self._flush_dns()
            print(f"[Blocker] Applied {len(self.blocked_domains)} domain rules to hosts file.")
            return True

        except PermissionError:
            print("[Blocker] Direct write denied. Attempting elevated PowerShell write...")
            return self._elevated_write_hosts(final_content)
        except Exception as e:
            print(f"[Blocker Error] {e}")
            return False

    def _elevated_write_hosts(self, text_content):
        """PowerShell admin fallback to write system hosts file."""
        if platform.system().lower() != "windows":
            return False
        try:
            # Escape quotes for PowerShell
            safe_text = text_content.replace("`", "``").replace('"', '`"')
            ps_script = f'Set-Content -Path "{self.hosts_path}" -Value "{safe_text}" -Force'
            cmd = f'powershell -Command "Start-Process powershell -Verb RunAs -ArgumentList \'-Command {ps_script}\'"'
            subprocess.run(cmd, shell=True, capture_output=True, timeout=5)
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
            ps_commands = [
                'New-Item -Path "HKLM:\\SOFTWARE\\Policies\\Google\\Chrome" -Force -ErrorAction SilentlyContinue',
                'Set-ItemProperty -Path "HKLM:\\SOFTWARE\\Policies\\Google\\Chrome" -Name "BuiltInDnsClientEnabled" -Value 0 -Type DWord -Force -ErrorAction SilentlyContinue',
                'Set-ItemProperty -Path "HKLM:\\SOFTWARE\\Policies\\Google\\Chrome" -Name "DnsOverHttpsMode" -Value "off" -Type String -Force -ErrorAction SilentlyContinue',
                'New-Item -Path "HKLM:\\SOFTWARE\\Policies\\Microsoft\\Edge" -Force -ErrorAction SilentlyContinue',
                'Set-ItemProperty -Path "HKLM:\\SOFTWARE\\Policies\\Microsoft\\Edge" -Name "BuiltInDnsClientEnabled" -Value 0 -Type DWord -Force -ErrorAction SilentlyContinue',
                'Set-ItemProperty -Path "HKLM:\\SOFTWARE\\Policies\\Microsoft\\Edge" -Name "DnsOverHttpsMode" -Value "off" -Type String -Force -ErrorAction SilentlyContinue',
            ]
            full_cmd = "; ".join(ps_commands)
            subprocess.run(["powershell", "-Command", full_cmd], capture_output=True, timeout=5)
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
        """Block or unblock ALL browser internet access (Chrome, Edge, Firefox)."""
        self.full_browser_blocked = is_blocked
        if is_blocked:
            self._enable_browser_full_block()
            self.notify("full_browser_blocked", {})
        else:
            self._disable_browser_full_block()
            self.notify("full_browser_unblocked", {})

    @staticmethod
    def _enable_browser_full_block():
        """
        Enables instant System Proxy Lock via native Windows winreg module.
        Redirects Chrome & Edge to 127.0.0.1:9999 so every search/site displays 'No Internet Access'.
        Bypasses local subnet IPs (10.*, 192.168.*, 127.*) so socket to server NEVER drops!
        """
        if platform.system().lower() != "windows":
            return
        try:
            import winreg

            key_path = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS)
            winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 1)
            winreg.SetValueEx(key, "ProxyServer", 0, winreg.REG_SZ, "127.0.0.1:9999")
            winreg.SetValueEx(key, "ProxyOverride", 0, winreg.REG_SZ, "<local>;10.*;192.168.*;127.*;localhost")
            winreg.CloseKey(key)
            print("[Blocker] Enabled Instant Browser Lock via Winreg (No Internet Access on Browsers).")
        except Exception as e:
            print(f"[Blocker Browser Lock Error] {e}")

    @staticmethod
    def _disable_browser_full_block():
        """Disables System Proxy Lock, restoring normal web browsing instantly."""
        if platform.system().lower() != "windows":
            return
        try:
            import winreg

            key_path = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS)
            winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 0)
            winreg.CloseKey(key)
            print("[Blocker] Disabled Browser Lock (Browsing Restored).")
        except Exception as e:
            print(f"[Blocker Browser Unlock Error] {e}")



    def _active_window_monitor_loop(self):
        """
        Background loop inspecting active window titles & processes.
        Closes window/tab if active title or running process matches a blocked AI tool or site keyword.
        """
        if platform.system().lower() != "windows":
            return

        import ctypes

        user32 = ctypes.windll.user32
        WM_CLOSE = 0x0010

        while self.running:
            try:
                if self.blocked_domains:
                    hwnd = user32.GetForegroundWindow()
                    if hwnd:
                        length = user32.GetWindowTextLengthW(hwnd)
                        if length > 0:
                            buf = ctypes.create_unicode_buffer(length + 1)
                            user32.GetWindowTextW(hwnd, buf, length + 1)
                            title = buf.value.lower()

                            # Keywords to check (ChatGPT, OpenAI, Gemini, Copilot, Claude, DeepSeek, Perplexity, YouTube)
                            for domain in self.blocked_domains:
                                keyword = domain.split(".")[0] if "." in domain else domain
                                if len(keyword) >= 3 and (keyword in title or domain in title):
                                    user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
                                    self.notify("tab_closed", {"title": buf.value, "domain": domain})
                                    break
            except Exception:
                pass
            time.sleep(0.8)





# ══════════════════════════════════════════════════════════════
# 3. LAB CLIENT SOCKET ENGINE
# ══════════════════════════════════════════════════════════════

class LabClient:
    """Socket networking engine for student agent."""

    def __init__(self):
        self._sock = None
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

    def _usb_monitor_loop(self):
        """Background thread polling psutil.disk_partitions() every 3s to detect removable USB drives."""
        import ctypes

        previous_drives = set()
        try:
            for p in psutil.disk_partitions(all=True):
                if "removable" in p.opts.lower() or ctypes.windll.kernel32.GetDriveTypeW(p.device) == 2:
                    previous_drives.add(p.device)
        except Exception:
            pass

        while self.running:
            try:
                current_drives = set()
                for p in psutil.disk_partitions(all=True):
                    if "removable" in p.opts.lower() or ctypes.windll.kernel32.GetDriveTypeW(p.device) == 2:
                        current_drives.add(p.device)

                new_drives = current_drives - previous_drives
                for drive in new_drives:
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
            if msg.get("full_browser_blocked"):
                self.web_blocker.set_full_browser_block(True)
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
            if not self._sock:
                return False
            self._sock.sendall((json.dumps(data) + "\n").encode("utf-8"))
            return True
        except OSError:
            return False
