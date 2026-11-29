"""Prepare clean UI screenshots and 300-DPI academic diagrams for the HSTU Project Report."""

import os
import sys

REPO_ROOT = r"C:\Users\Mehedi\Lab-Monitor-System"
SCRATCH_DIR = r"C:\Users\Mehedi\.gemini\antigravity\brain\c4274e0c-6f39-4c84-828c-258b738b1ce1\scratch"
UPLOAD_DIR = r"C:\Users\Mehedi\.gemini\antigravity\brain\c4274e0c-6f39-4c84-828c-258b738b1ce1\.user_uploaded"
ASSET_OUT = os.path.join(SCRATCH_DIR, "report_assets")
os.makedirs(ASSET_OUT, exist_ok=True)

sys.path.insert(0, os.path.join(REPO_ROOT, "server"))
sys.path.insert(0, REPO_ROOT)

from PIL import Image, ImageChops
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif"]
plt.rcParams["axes.edgecolor"] = "#222222"
plt.rcParams["axes.linewidth"] = 1.0


def prepare_cover_logo():
    """Prepare crisp official rectangular white-background HSTU logo for 4cm x 4cm Cover Page."""
    src = os.path.join(UPLOAD_DIR, "media_1795101592547_525d34a8.jpg")
    im = Image.open(src).convert("RGB")
    bg = Image.new("RGB", im.size, (255, 255, 255))
    diff = ImageChops.difference(im, bg)
    bbox = diff.convert("L").point(lambda p: 255 if p > 18 else 0).getbbox()
    cropped = im.crop(bbox)
    side = max(cropped.size) + 20
    sq = Image.new("RGB", (side, side), (255, 255, 255))
    sq.paste(cropped, ((side - cropped.width) // 2, (side - cropped.height) // 2))
    out = os.path.join(ASSET_OUT, "cover_hstu_logo.png")
    sq.resize((600, 600), Image.Resampling.LANCZOS).save(out, "PNG")
    print("OK cover_hstu_logo.png")


def prepare_screenshots():
    """Process user's crisp live screenshots and capture popup-free remaining screens from live app."""
    # 1. User's real live Dashboard (2 Online PCs + Md Mehedi avatar)
    im_dash = Image.open(os.path.join(UPLOAD_DIR, "media_1795439044737_ffdacf6f.png")).convert("RGB")
    im_dash.save(os.path.join(ASSET_OUT, "fig_5_2_dashboard.png"), "PNG")

    # 2. User's real live Power Control (2 Online PCs + active Shut Down / Shut Down All)
    im_pow = Image.open(os.path.join(UPLOAD_DIR, "media_1795439044738_8d88913f.png")).convert("RGB")
    im_pow.save(os.path.join(ASSET_OUT, "fig_5_3_power.png"), "PNG")

    # 3. User's real Admin Profile (crop Windows taskbar cleanly from bottom ~48px)
    im_prof = Image.open(os.path.join(UPLOAD_DIR, "media_1795439044769_aa445c85.jpg")).convert("RGB")
    w, h = im_prof.size
    # Detect taskbar at bottom (~6% of height on 1024x640 screenshot -> ~36px)
    crop_h = int(h * 0.935)
    im_prof.crop((0, 0, w, crop_h)).save(os.path.join(ASSET_OUT, "fig_5_8_profile.png"), "PNG")

    # 4. User's real connected Student Workstation Agent (ACER-ASPIRE, Connected, live telemetry)
    im_cli = Image.open(os.path.join(UPLOAD_DIR, "media_1795439060492_389fcfd6.jpg")).convert("RGB")
    im_cli.save(os.path.join(ASSET_OUT, "fig_5_10_client.png"), "PNG")

    # 5. Live crisp captures from actual PyQt6 app (zero Snipping Tool overlap, Md Mehedi id=9 avatar)
    from PyQt6.QtWidgets import QApplication
    from auth import get_admin_profile
    from login_app import LoginWindow
    from server_app import ServerWindow

    app = QApplication([])

    # Login screen
    lwin = LoginWindow()
    lwin.show()
    app.processEvents()
    lwin.grab().save(os.path.join(ASSET_OUT, "fig_5_1_login.png"))
    lwin.close()

    # Main ServerWindow using Md Mehedi (id=9) profile with real photo
    profile = get_admin_profile(9) or {"id": 9, "full_name": "Md Mehedi", "username": "mehedi12"}
    swin = ServerWindow(admin_info=profile)
    swin.resize(1280, 760)
    swin.show()
    app.processEvents()

    # Browser Control (page 2) — populate active PCs cleanly as seen in live session
    swin._show_page(2)
    swin.page_blocker.update_pc_list(["ACER-ASPIRE", "DESKTOP-FREFMK7"])
    app.processEvents()
    swin.grab().save(os.path.join(ASSET_OUT, "fig_5_4_browser.png"))

    # USB Control (page 3)
    swin._show_page(3)
    app.processEvents()
    swin.grab().save(os.path.join(ASSET_OUT, "fig_5_5_usb.png"))

    # Messages (page 4)
    swin._show_page(4)
    app.processEvents()
    swin.grab().save(os.path.join(ASSET_OUT, "fig_5_6_messages.png"))

    # Activity Logs (page 5)
    swin._show_page(5)
    app.processEvents()
    swin.grab().save(os.path.join(ASSET_OUT, "fig_5_7_logs.png"))

    # Info (page 7)
    swin._show_page(7)
    app.processEvents()
    swin.grab().save(os.path.join(ASSET_OUT, "fig_5_9_info.png"))

    swin.close()
    print("OK all 10 application screenshots")


def _box(ax, x, y, w, h, title, lines=None, fc="#F8FAFC", ec="#111111", lw=1.3, title_size=10, body_size=8.5, header_fc=None):
    rect = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.14",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2
    )
    ax.add_patch(rect)
    if header_fc:
        hh = min(0.45, h * 0.28)
        hrect = FancyBboxPatch(
            (x, y + h - hh), w, hh,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor=header_fc, edgecolor=ec, linewidth=lw, zorder=3
        )
        ax.add_patch(hrect)
        ax.text(x + w / 2, y + h - hh / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color="#FFFFFF", zorder=4)
        if lines:
            body_text = "\n".join(lines)
            ax.text(x + w / 2, y + (h - hh) / 2, body_text, ha="center", va="center",
                    fontsize=body_size, color="#111111", linespacing=1.35, zorder=4)
    else:
        if lines:
            ax.text(x + w / 2, y + h - 0.30, title, ha="center", va="center",
                    fontsize=title_size, fontweight="bold", color="#111111", zorder=4)
            body_text = "\n".join(lines)
            ax.text(x + w / 2, y + (h - 0.35) / 2, body_text, ha="center", va="center",
                    fontsize=body_size, color="#222222", linespacing=1.35, zorder=4)
        else:
            ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                    fontsize=title_size, fontweight="bold", color="#111111", zorder=4)


def _arrow(ax, x1, y1, x2, y2, label="", style="<|-|>", color="#111111", lw=1.3, rad=0.0, lpos=0.5, dy=0.18, dx=0.0):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=style, mutation_scale=13, linewidth=lw, color=color,
        connectionstyle=f"arc3,rad={rad}", zorder=5
    )
    ax.add_patch(arr)
    if label:
        mx = x1 + (x2 - x1) * lpos + dx
        my = y1 + (y2 - y1) * lpos + dy
        ax.text(mx, my, label, ha="center", va="center", fontsize=8, fontweight="bold",
                color="#111111", bbox=dict(boxstyle="round,pad=0.18", fc="#FFFFFF", ec="#CBD5E1", lw=0.7), zorder=6)


def draw_fig_4_1_architecture():
    """Figure 4.1: Overall Client-Server System Architecture."""
    fig, ax = plt.subplots(figsize=(10.5, 5.8), dpi=300)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.8)
    ax.axis("off")

    # Student Workstations Tier (Left)
    tier_cli = FancyBboxPatch((0.25, 0.35), 4.0, 7.1, boxstyle="round,pad=0.05,rounding_size=0.2",
                              fc="#F8FAFC", ec="#475569", lw=1.2, ls="--", zorder=1)
    ax.add_patch(tier_cli)
    ax.text(2.25, 7.18, "CLIENT TIER (Student Workstations)", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color="#111111")

    _box(ax, 0.55, 4.95, 3.4, 1.9, "Student PC #1 (HSTU_Lab_Client.exe)",
         ["• PyQt6 Agent UI (Telemetry & Chat)",
          "• psutil CPU/RAM & USB Drive Watcher",
          "• WebsiteBlocker (Hosts + WinReg + Win32)",
          "• SystemControl (Remote Shutdown)"],
         fc="#FFFFFF", header_fc="#1E293B", title_size=8.5, body_size=7.8)

    _box(ax, 0.55, 2.75, 3.4, 1.8, "Student PC #2 ... PC #20",
         ["• Standalone Windows Executable (17.94 MB)",
          "• Heartbeat Telemetry (Every 5 sec)",
          "• Real-Time Browser & Domain Enforcer",
          "• Removable USB Partition Detector"],
         fc="#FFFFFF", header_fc="#334155", title_size=8.5, body_size=7.8)

    _box(ax, 0.55, 0.70, 3.4, 1.65, "Local OS Security Hooks",
         ["• C:\\Windows\\System32\\drivers\\etc\\hosts",
          "• HKCU/HKLM Chrome & Edge DoH Policy",
          "• Win32 user32 / kernel32 / dnsapi APIs"],
         fc="#F1F5F9", ec="#334155", title_size=8.5, body_size=7.8)

    _arrow(ax, 2.25, 2.75, 2.25, 2.38, style="<|-|>", lw=1.1)

    # LAN / TCP Transport Cloud (Middle-Left)
    _box(ax, 4.65, 3.15, 2.1, 2.5, "LAN TCP/IP\nTransport Layer",
         ["Port: 5000", "Framing: NDJSON", "(Newline JSON)", "Timeout: 30s", "Thread-Safe Locks"],
         fc="#FFFFFF", ec="#111111", lw=1.5, title_size=9, body_size=7.8)

    _arrow(ax, 3.98, 5.8, 4.63, 4.75, label="REGISTER / STATUS", style="<|-|>", dy=0.35, dx=-0.05)
    _arrow(ax, 3.98, 3.65, 4.63, 4.05, label="USB / MSG / CMD", style="<|-|>", dy=-0.35, dx=-0.05)

    # Admin Server Tier (Center-Right)
    tier_srv = FancyBboxPatch((7.15, 0.35), 3.6, 7.1, boxstyle="round,pad=0.05,rounding_size=0.2",
                              fc="#F8FAFC", ec="#475569", lw=1.2, ls="--", zorder=1)
    ax.add_patch(tier_srv)
    ax.text(8.95, 7.18, "SERVER TIER (Admin Console)", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color="#111111")

    _box(ax, 7.4, 5.25, 3.1, 1.6, "Auth & Admin GUI (PyQt6)",
         ["• Login & SHA-256 + Salt Auth",
          "• Dashboard, Power & Browser UI",
          "• USB Audit, Broadcast & Profile"],
         fc="#FFFFFF", header_fc="#0F172A", title_size=8.5, body_size=7.8)

    _box(ax, 7.4, 2.95, 3.1, 1.9, "Multi-Threaded LabServer",
         ["• TCP Listener (0.0.0.0:5000)",
          "• Per-Client Handler Threads",
          "• BrowserBlockerBackend",
          "• Single & All Remote Shutdown"],
         fc="#FFFFFF", header_fc="#1E293B", title_size=8.5, body_size=7.8)

    _box(ax, 7.4, 0.70, 3.1, 1.85, "DatabaseManager Layer",
         ["• mysql-connector-python (TLS)",
          "• Auto Schema Migration",
          "• Upsert Telemetry & Audit Logs",
          "• BLOB Avatar Persistence"],
         fc="#FFFFFF", header_fc="#334155", title_size=8.5, body_size=7.8)

    _arrow(ax, 6.78, 4.4, 7.38, 4.05, label="TCP Socket", style="<|-|>", dy=0.32)
    _arrow(ax, 8.95, 5.23, 8.95, 4.88, style="<|-|>", lw=1.2)
    _arrow(ax, 8.95, 2.93, 8.95, 2.58, style="<|-|>", lw=1.2)

    # Data Tier (Right)
    tier_db = FancyBboxPatch((11.15, 0.35), 2.6, 7.1, boxstyle="round,pad=0.05,rounding_size=0.2",
                             fc="#F8FAFC", ec="#475569", lw=1.2, ls="--", zorder=1)
    ax.add_patch(tier_db)
    ax.text(12.45, 7.18, "DATA TIER", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color="#111111")

    _box(ax, 11.35, 1.45, 2.2, 4.9, "MySQL Server\n(lab_monitor)",
         ["Port: 3306\n",
          "1. admins\n   (creds, avatar)\n",
          "2. clients\n   (CPU, RAM, IP)\n",
          "3. blocked_websites\n   (ALL & per-PC)\n",
          "4. messages\n   (broadcasts)\n",
          "5. activity_logs\n   (USB & events)"],
         fc="#FFFFFF", header_fc="#1E293B", title_size=8.8, body_size=7.8)

    _arrow(ax, 10.52, 1.65, 11.33, 2.45, label="SQL", style="<|-|>", dy=0.35)

    plt.tight_layout(pad=0.2)
    fig.savefig(os.path.join(ASSET_OUT, "fig_4_1_architecture.png"), dpi=300, facecolor="#FFFFFF")
    plt.close(fig)
    print("OK fig_4_1_architecture.png")


def draw_fig_4_2_usecase():
    """Figure 4.2: Use Case Diagram."""
    fig, ax = plt.subplots(figsize=(10.0, 6.2), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8.2)
    ax.axis("off")

    # System boundary
    boundary = FancyBboxPatch((2.4, 0.4), 7.2, 7.4, boxstyle="round,pad=0.05,rounding_size=0.15",
                              fc="#FFFFFF", ec="#111111", lw=1.6)
    ax.add_patch(boundary)
    ax.text(6.0, 7.52, "HSTU Centralized Computer Lab Monitoring System", ha="center", va="center",
            fontsize=10.5, fontweight="bold", color="#111111")

    def draw_actor(x, y, label):
        ax.add_patch(plt.Circle((x, y + 0.65), 0.24, fc="#FFFFFF", ec="#111111", lw=1.4, zorder=4))
        ax.plot([x, x], [y + 0.41, y - 0.15], color="#111111", lw=1.4)
        ax.plot([x - 0.32, x + 0.32], [y + 0.22, y + 0.22], color="#111111", lw=1.4)
        ax.plot([x, x - 0.26], [y - 0.15, y - 0.60], color="#111111", lw=1.4)
        ax.plot([x, x + 0.26], [y - 0.15, y - 0.60], color="#111111", lw=1.4)
        ax.text(x, y - 0.92, label, ha="center", va="center", fontsize=9, fontweight="bold", color="#111111")

    draw_actor(1.05, 4.3, "Lab Admin /\nInstructor")
    draw_actor(10.95, 4.3, "Student PC\nAgent")

    use_cases = [
        (4.6, 6.75, "Authenticate & Manage\nAdmin Profile"),
        (4.6, 5.70, "Monitor Live PC\nStatus, CPU & RAM"),
        (4.6, 4.65, "Remote Power Control\n(Single / Shut Down All)"),
        (4.6, 3.60, "Manage Website &\nFull Browser Blocking"),
        (4.6, 2.55, "Review USB Alerts &\nSecurity Audit Logs"),
        (4.6, 1.50, "Broadcast Messages\nto Lab Workstations"),
        (7.7, 5.70, "Register & Stream\nHardware Telemetry"),
        (7.7, 4.45, "Execute Remote\nOS Shutdown"),
        (7.7, 3.20, "Enforce Hosts, DoH &\nBrowser Restrictions"),
        (7.7, 1.95, "Detect USB Insertion\n& Send Chat Replies"),
    ]

    for cx, cy, txt in use_cases:
        ell = Ellipse((cx, cy), width=2.75, height=0.82, fc="#F8FAFC", ec="#111111", lw=1.2, zorder=3)
        ax.add_patch(ell)
        ax.text(cx, cy, txt, ha="center", va="center", fontsize=8.0, color="#111111", zorder=4)

    # Admin links
    for _, cy, _ in use_cases[:6]:
        ax.plot([1.45, 3.22], [4.35, cy], color="#334155", lw=1.0, zorder=2)

    # Client links
    for _, cy, _ in use_cases[6:]:
        ax.plot([10.55, 9.08], [4.35, cy], color="#334155", lw=1.0, zorder=2)

    # Internal dashed include/notify arrows
    _arrow(ax, 5.98, 5.70, 6.32, 5.70, style="<|-|>", lw=0.9, color="#475569")
    _arrow(ax, 5.98, 4.65, 6.32, 4.45, style="-|>", lw=0.9, color="#475569")
    _arrow(ax, 5.98, 3.60, 6.32, 3.20, style="-|>", lw=0.9, color="#475569")
    _arrow(ax, 6.32, 1.95, 5.98, 2.55, style="-|>", lw=0.9, color="#475569")
    _arrow(ax, 5.98, 1.50, 6.32, 1.95, style="<|-|>", lw=0.9, color="#475569")

    plt.tight_layout(pad=0.2)
    fig.savefig(os.path.join(ASSET_OUT, "fig_4_2_usecase.png"), dpi=300, facecolor="#FFFFFF")
    plt.close(fig)
    print("OK fig_4_2_usecase.png")


def draw_fig_4_3_er_diagram():
    """Figure 4.3: Database Entity-Relationship Diagram (lab_monitor)."""
    fig, ax = plt.subplots(figsize=(10.5, 5.8), dpi=300)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.6)
    ax.axis("off")

    def draw_table(x, y, w, h, name, fields):
        rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                              fc="#FFFFFF", ec="#111111", lw=1.3, zorder=2)
        ax.add_patch(rect)
        hh = 0.45
        hrect = FancyBboxPatch((x, y + h - hh), w, hh, boxstyle="round,pad=0.02,rounding_size=0.06",
                               fc="#1E293B", ec="#111111", lw=1.3, zorder=3)
        ax.add_patch(hrect)
        ax.text(x + w / 2, y + h - hh / 2, name, ha="center", va="center",
                fontsize=9.2, fontweight="bold", color="#FFFFFF", zorder=4)
        step = (h - hh - 0.16) / max(len(fields), 1)
        for i, f in enumerate(fields):
            fy = y + h - hh - 0.18 - i * step
            fw = "bold" if f.startswith("PK") or f.startswith("UQ") else "normal"
            ax.text(x + 0.14, fy, f, ha="left", va="center", fontsize=7.6, fontweight=fw, color="#111111", zorder=4)

    draw_table(0.4, 3.8, 3.6, 3.4, "admins", [
        "PK  id : INT AUTO_INCREMENT",
        "    full_name : VARCHAR(100)",
        "UQ  username : VARCHAR(50)",
        "    password : VARCHAR(255) [salt$sha256]",
        "    email : VARCHAR(120)",
        "    designation : VARCHAR(120)",
        "    department : VARCHAR(120)",
        "    phone : VARCHAR(40)",
        "    avatar : MEDIUMBLOB",
        "    created_at : DATETIME",
    ])

    draw_table(5.0, 4.1, 3.8, 3.1, "clients", [
        "PK  id : INT AUTO_INCREMENT",
        "UQ  pc_name : VARCHAR(100)",
        "    ip : VARCHAR(50)",
        "    status : VARCHAR(20)",
        "    cpu_usage : FLOAT",
        "    ram_usage : FLOAT",
        "    os_info : VARCHAR(200)",
        "    last_seen : DATETIME",
    ])

    draw_table(9.8, 4.5, 3.8, 2.5, "blocked_websites", [
        "PK  id : INT AUTO_INCREMENT",
        "UQ  pc_name : VARCHAR(100) ['ALL'|PC]",
        "UQ  domain : VARCHAR(255)",
        "    is_blocked : TINYINT(1)",
        "    updated_at : DATETIME",
    ])

    draw_table(2.0, 0.55, 4.1, 2.35, "messages", [
        "PK  id : INT AUTO_INCREMENT",
        "    sender : VARCHAR(100) ['SERVER'|PC]",
        "    receiver : VARCHAR(100) ['ALL'|'SERVER']",
        "    message : TEXT",
        "    time : DATETIME",
    ])

    draw_table(8.0, 0.55, 4.2, 2.35, "activity_logs", [
        "PK  id : INT AUTO_INCREMENT",
        "    pc_name : VARCHAR(100)",
        "    action : VARCHAR(200) [USB/Conn/Policy]",
        "    time : DATETIME",
    ])

    # Logical relationships (pc_name / admin management)
    _arrow(ax, 4.02, 5.65, 4.98, 5.65, label="manages (1:N)", style="-|>", dy=0.25)
    _arrow(ax, 8.82, 5.75, 9.78, 5.75, label="policies (1:N)", style="-|>", dy=0.25)
    _arrow(ax, 6.2, 4.08, 4.6, 2.93, label="exchanges (1:N)", style="<|-|>", dy=0.18, dx=-0.55)
    _arrow(ax, 7.6, 4.08, 9.4, 2.93, label="generates (1:N)", style="-|>", dy=0.18, dx=0.55)
    _arrow(ax, 2.2, 3.78, 3.1, 2.93, label="broadcasts", style="-|>", dy=0.12, dx=-0.55)

    plt.tight_layout(pad=0.2)
    fig.savefig(os.path.join(ASSET_OUT, "fig_4_3_er_diagram.png"), dpi=300, facecolor="#FFFFFF")
    plt.close(fig)
    print("OK fig_4_3_er_diagram.png")


def draw_fig_4_4_protocol_blocker():
    """Figure 4.4: TCP JSON Protocol Sequence & Multi-Layer Website/Browser Blocking Architecture."""
    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=300)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    # Left half: TCP JSON Sequence Flow
    ax.add_patch(FancyBboxPatch((0.2, 0.3), 6.5, 6.6, boxstyle="round,pad=0.04,rounding_size=0.15",
                                fc="#FFFFFF", ec="#334155", lw=1.2))
    ax.text(3.45, 6.62, "(a) Client-Server NDJSON Protocol Flow", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color="#111111")

    _box(ax, 0.55, 5.65, 2.1, 0.65, "Student Client", fc="#F1F5F9", title_size=8.8)
    _box(ax, 4.25, 5.65, 2.1, 0.65, "Admin Server", fc="#F1F5F9", title_size=8.8)
    ax.plot([1.6, 1.6], [0.65, 5.62], color="#475569", lw=1.2, ls="--")
    ax.plot([5.3, 5.3], [0.65, 5.62], color="#475569", lw=1.2, ls="--")

    seq = [
        (5.15, True, "1. REGISTER {pc_name, cpu, ram, os}"),
        (4.45, False, "2. ACK + SYNC_BLOCKLIST {domains, lock}"),
        (3.75, True, "3. STATUS {cpu, ram} (every 5s heartbeat)"),
        (3.05, False, "4. BLOCK_WEBSITE / BLOCK_ALL_BROWSERS"),
        (2.35, True, "5. USB_DETECTED {pc_name, drive}"),
        (1.65, False, "6. SERVER_MSG / SHUTDOWN {delay: 5}"),
        (0.95, True, "7. DISCONNECT (graceful close)"),
    ]
    for y, c2s, txt in seq:
        if c2s:
            _arrow(ax, 1.65, y, 5.25, y, label=txt, style="-|>", dy=0.22, lw=1.15)
        else:
            _arrow(ax, 5.25, y, 1.65, y, label=txt, style="-|>", dy=0.22, lw=1.15)

    # Right half: Multi-Layer Website & Browser Blocking Pipeline
    ax.add_patch(FancyBboxPatch((7.1, 0.3), 6.7, 6.6, boxstyle="round,pad=0.04,rounding_size=0.15",
                                fc="#FFFFFF", ec="#334155", lw=1.2))
    ax.text(10.45, 6.62, "(b) Multi-Layer Website & Browser Blocker", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color="#111111")

    _box(ax, 7.55, 5.35, 5.8, 0.92, "Incoming Policy Command (Admin Server)",
         ["BLOCK_WEBSITE | UNBLOCK_WEBSITE | BLOCK_ALL_BROWSERS | SYNC_BLOCKLIST"],
         fc="#F1F5F9", ec="#111111", title_size=8.6, body_size=7.4)

    _box(ax, 7.55, 3.85, 5.8, 1.15, "Layer 1: OS Hosts File & Native DNS Flush",
         ["• Maps blocked domains + www.* to 0.0.0.0, 127.0.0.1, ::1",
          "• Calls dnsapi.DnsFlushResolverCache() (Zero PowerShell)"],
         fc="#FFFFFF", header_fc="#1E293B", title_size=8.4, body_size=7.6)

    _box(ax, 7.55, 2.30, 5.8, 1.15, "Layer 2: Browser DoH Policy via Python winreg",
         ["• Sets BuiltInDnsClientEnabled=0 & DnsOverHttpsMode='off'",
          "• Enforced silently on Chrome & Edge (HKCU / HKLM)"],
         fc="#FFFFFF", header_fc="#334155", title_size=8.4, body_size=7.6)

    _box(ax, 7.55, 0.60, 5.8, 1.32, "Layer 3: Real-Time Active Window & Process Enforcer",
         ["• Strict BROWSER_PROCESSES whitelist (24 browsers only)",
          "• Strips browser suffix & closes restricted domain windows (WM_CLOSE)",
          "• Preserves non-browser apps (IDE, Discord) during browser lock"],
         fc="#FFFFFF", header_fc="#0F172A", title_size=8.4, body_size=7.5)

    _arrow(ax, 10.45, 5.33, 10.45, 5.03, style="-|>", lw=1.2)
    _arrow(ax, 10.45, 3.83, 10.45, 3.48, style="-|>", lw=1.2)
    _arrow(ax, 10.45, 2.28, 10.45, 1.95, style="-|>", lw=1.2)

    plt.tight_layout(pad=0.2)
    fig.savefig(os.path.join(ASSET_OUT, "fig_4_4_protocol_blocker.png"), dpi=300, facecolor="#FFFFFF")
    plt.close(fig)
    print("OK fig_4_4_protocol_blocker.png")


def draw_fig_6_1_cost_analysis():
    """Figure 6.1: 3-Year Cumulative Cost Comparison (BDT) for a 20-PC Computer Lab."""
    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=300)

    systems = [
        "Proposed System\n(HSTU Lab Monitor)",
        "LanSchool Air\n(20 PCs, Annual Sub.)",
        "NetSupport School\n(20 PCs, Est. Sub.)",
        "Enterprise Suite\n(Perpetual + Maint.)",
    ]
    # All values in BDT (1 USD ≈ 120 BDT) for 20 PCs over 3 years:
    # Proposed: 2,500 BDT setup/deployment + 1,500 BDT/yr maintenance (electricity/local IT support) => Y1=4,000, Y2=5,500, Y3=7,000
    # LanSchool Air: ~$7/PC/yr * 20 PCs = $140/yr = 16,800 BDT/yr + 3,000 setup => Y1=19,800, Y2=36,600, Y3=53,400
    # NetSupport School (est. education subscription ~$12/PC/yr * 20 = $240/yr = 28,800 BDT/yr + 4,000 setup) => Y1=32,800, Y2=61,600, Y3=90,400
    # Commercial Perpetual + 20% annual maintenance (~$35/PC = 84,000 BDT Y1 + 16,800/yr) => Y1=84,000, Y2=100,800, Y3=117,600
    y1 = [4000, 19800, 32800, 84000]
    y3 = [7000, 53400, 90400, 117600]

    x = range(len(systems))
    w = 0.34
    bars1 = ax.bar([i - w / 2 for i in x], y1, width=w, label="Year 1 Cost (BDT)", color="#94A3B8", edgecolor="#111111", linewidth=0.9)
    bars3 = ax.bar([i + w / 2 for i in x], y3, width=w, label="3-Year Cumulative TCO (BDT)", color="#1E293B", edgecolor="#111111", linewidth=0.9)

    for b in list(bars1) + list(bars3):
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 2200, f"৳{h:,.0f}", ha="center", va="bottom",
                fontsize=8.2, fontweight="bold", color="#111111")

    ax.set_xticks(list(x))
    ax.set_xticklabels(systems, fontsize=8.8)
    ax.set_ylabel("Total Cost in BDT (৳)", fontsize=9.5, fontweight="bold")
    ax.set_ylim(0, 136000)
    ax.yaxis.grid(True, linestyle="--", alpha=0.5, color="#94A3B8")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.8, loc="upper left")

    plt.tight_layout(pad=0.35)
    fig.savefig(os.path.join(ASSET_OUT, "fig_6_1_cost_analysis.png"), dpi=300, facecolor="#FFFFFF")
    plt.close(fig)
    print("OK fig_6_1_cost_analysis.png")


if __name__ == "__main__":
    prepare_cover_logo()
    prepare_screenshots()
    draw_fig_4_1_architecture()
    draw_fig_4_2_usecase()
    draw_fig_4_3_er_diagram()
    draw_fig_4_4_protocol_blocker()
    draw_fig_6_1_cost_analysis()
    print("ALL REPORT ASSETS READY!")
