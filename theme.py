# ==============================================================================
#  LabGuard — Centralized UI Theme & Color Settings
# ==============================================================================
#  এখান থেকে যেকোনো কালার বদলালে পুরো অ্যাপে (Login, Admin Server, Student PC)
#  সরাসরি সেই কালার আপডেট হয়ে যাবে! (অ্যাপ বন্ধ করে আবার চালু করলেই দেখাবে)
#
#  দ্রুত ব্যবহারের জন্য কিছু সুন্দর কালার কোড (Copy-Paste করতে পারো):
#    Emerald (Default) : "#059669"  (Hover: "#047857")
#    Royal Blue        : "#2563EB"  (Hover: "#1D4ED8")
#    Indigo / Purple   : "#7C3AED"  (Hover: "#6D28D9")
#    Teal              : "#0D9488"  (Hover: "#0F766E")
#    Orange            : "#EA580C"  (Hover: "#C2410C")
#    Red / Danger      : "#DC2626"  (Hover: "#B91C1C")
#    Dark Emerald BG   : "#0B231D"
#    Dark Navy BG      : "#0F172A"
#    Dark Blue BG      : "#1E3A8A"
#    Light Gray BG     : "#F8FAFC"
#    Pure White        : "#FFFFFF"
#  (চাইলে সরাসরি "blue", "red", "purple", "orange", "teal" ও লিখতে পারো!)
# ==============================================================================

import re


# ------------------------------------------------------------------------------
# 1. GLOBAL THEME COLORS (পুরো অ্যাপের সব কমন কালার)
# ------------------------------------------------------------------------------
THEME = {
    # ── Backgrounds & Cards (পেজ ও কার্ডের ব্যাকগ্রাউন্ড) ──
    "app_bg": "#F8FAFC",              # পুরো অ্যাপের মূল ব্যাকগ্রাউন্ড
    "card_bg": "#FFFFFF",             # সাদা কার্ড ও টেবিলের ব্যাকগ্রাউন্ড
    "subcard_bg": "#F8FAFC",          # ভেতরের ছোট বক্স (যেমন: Browser Lock banner)
    "topbar_bg": "#FFFFFF",           # সার্ভারের উপরের সাদা Top Bar
    "border": "#E2E8F0",              # কার্ড ও টেবিলের হালকা বর্ডার
    "input_border": "#CBD5E1",        # ইনপুট বক্স ও ড্রপডাউনের বর্ডার
    "divider": "#F1F5F9",             # চিকন ডিভাইডার লাইন

    # ── Sidebar & Dark Header (বাম পাশের সাইডবার ও ক্লায়েন্ট হেডার) ──
    "sidebar_bg": "#0B231D",          # Admin Sidebar + Login বাম প্যানেলের কালার
    "sidebar_bg_end": "#0F3128",      # Login বাম প্যানেলের নিচের গ্রেডিয়েন্ট কালার
    "sidebar_border": "#143A30",      # Sidebar ডান পাশের বর্ডার
    "sidebar_divider": "#163E34",     # Sidebar লোগোর নিচের লাইন
    "sidebar_text": "#CBD5E1",        # Sidebar মেনুর সাধারণ লেখার কালার
    "sidebar_subtext": "#94A3B8",     # Sidebar "Admin Console" সাব-টাইটেল
    "sidebar_active_bg": "#059669",   # Sidebar-এ যে পেজ সিলেক্ট থাকবে তার বাটন কালার
    "sidebar_active_text": "#FFFFFF", # সিলেক্টেড Sidebar বাটনের লেখার কালার
    "client_header_bg": "#0B231D",    # Student PC-র উপরের ডার্ক হেডার বার
    "client_header_subtitle": "#A7F3D0",  # Student PC-র "PC: DESKTOP-..." লেখার কালার

    # ── Text Colors (লেখার কালার) ──
    "text_primary": "#0F172A",        # মূল হেডিং ও টেবিলের লেখা
    "text_secondary": "#334155",      # সেকেন্ডারি লেবেল
    "text_label": "#475569",          # ফর্ম লেবেল ও ব্যাজ লেখা
    "text_muted": "#64748B",          # হালকা লেখা (সময়, টেবিল হেডার, অফলাইন)
    "text_white": "#FFFFFF",          # সাদা লেখা

    # ── Buttons: Primary (Add & Block Site, Send Broadcast, Upload Photo, Save Changes, Login, Connect, Send) ──
    "btn_primary_bg": "#059669",
    "btn_primary_hover": "#047857",
    "btn_primary_pressed": "#065F46",
    "btn_primary_text": "#FFFFFF",

    # ── Buttons: Success (Unblock Site, Unblock All Browsers) ──
    "btn_success_bg": "#059669",
    "btn_success_hover": "#047857",
    "btn_success_text": "#FFFFFF",

    # ── Buttons: Danger / Red (Shut Down, Shut Down All, Block Site, Block All Browsers, Disconnect) ──
    "btn_danger_bg": "#DC2626",
    "btn_danger_hover": "#B91C1C",
    "btn_danger_text": "#FFFFFF",

    # ── Buttons: Secondary / White (Unblock All Sites, Refresh Logs) ──
    "btn_secondary_bg": "#FFFFFF",
    "btn_secondary_hover_bg": "#F0FDF4",
    "btn_secondary_text": "#334155",
    "btn_secondary_border": "#CBD5E1",

    # ── Buttons: Danger Outline (Block All Sites, Remove Photo) ──
    "btn_danger_outline_bg": "#FFFFFF",
    "btn_danger_outline_hover_bg": "#FEF2F2",
    "btn_danger_outline_text": "#DC2626",
    "btn_danger_outline_border": "#FECACA",
    "btn_danger_outline_hover_border": "#EF4444",

    # ── Buttons: Exit Dashboard (Sidebar নিচের লাল বাটন) ──
    "btn_logout_text": "#FCA5A5",
    "btn_logout_hover_bg": "#DC2626",

    # ── Buttons: Disabled (যখন কোনো বাটন বন্ধ/ডিজেবল থাকে) ──
    "btn_disabled_bg": "#E2E8F0",
    "btn_disabled_text": "#94A3B8",

    # ── Accent, Progress Bar & Status Badges ──
    "accent": "#059669",              # ইনপুট বক্সে ক্লিক করলে বর্ডার কালার, লিংক কালার
    "accent_dark": "#047857",         # গাঢ় অ্যাক্সেন্ট (Online pill লেখা, hover)
    "accent_light_bg": "#ECFDF5",     # হালকা সবুজ ব্যাকগ্রাউন্ড (Online pill, dropdown)
    "accent_light_border": "#A7F3D0", # হালকা সবুজ বর্ডার
    "accent_hover_tint": "#F0FDF4",   # বাটনে মাউস নিলে হালকা টিন্ট
    "brand_fallback_bg": "#10B981",   # লোগো না থাকলে ফ্যালব্যাক ব্যাজ কালার
    "progress_bg": "#E2E8F0",         # Client CPU/RAM বার-এর খালি অংশ
    "progress_fill": "#059669",       # Client CPU/RAM বার-এর ভর্তি অংশ

    # ── Dashboard Metrics & Status Text ──
    "status_online": "#059669",       # Online / Unblocked / Active
    "status_offline": "#64748B",      # Offline
    "status_danger": "#DC2626",       # Blocked / Error
    "status_warning": "#D97706",      # USB Warning (Dashboard card)
    "status_warning_dark": "#B45309", # USB Table action text
    "status_info": "#0284C7",         # Total Registered PCs (Blue)

    # ── Alert / Status Banners (Error / Success মেসেজ বক্স) ──
    "alert_error_bg": "#FEF2F2",
    "alert_error_text": "#B91C1C",
    "alert_error_border": "#FECACA",
}


# ------------------------------------------------------------------------------
# 2. SINGLE BUTTON OVERRIDES (শুধু নির্দিষ্ট ১টা বাটনের কালার বদলাতে চাইলে!)
# ------------------------------------------------------------------------------
# ডিফল্টভাবে সবগুলো None রাখা আছে, তাই উপরের কমন কালার ব্যবহার করবে।
# যদি স্যার বলেন "শুধু Connect বাটনের কালার Blue করো" → নিচে লিখবে:
#     "client_connect_btn": "#2563EB",   (অথবা "blue")
# তাহলেই শুধু ওই একটা বাটনের কালার বদলে যাবে!
BUTTON_OVERRIDES = {
    # Login Window
    "login_btn": None,               # "Sign In" বাটন
    "register_btn": None,            # "Create Account" বাটন

    # Student PC (Client)
    "client_connect_btn": None,      # "Connect" বাটন
    "client_disconnect_btn": None,   # "Disconnect" / "Cancel" বাটন
    "client_send_btn": None,         # "Send" মেসেজ বাটন

    # Admin Dashboard (Server)
    "shutdown_all_btn": None,        # Power Control → "Shut Down All" বাটন
    "block_all_sites_btn": None,     # Browser Control → "Block All Sites" বাটন
    "unblock_all_sites_btn": None,   # Browser Control → "Unblock All Sites" বাটন
    "block_all_browsers_btn": None,  # Browser Control → "Block All Browsers" বাটন
    "add_site_btn": None,            # Browser Control → "Add and Block Site" বাটন
    "refresh_usb_btn": None,         # USB Control → "Refresh Logs" বাটন
    "send_broadcast_btn": None,      # Messages → "Send Broadcast" বাটন
    "upload_photo_btn": None,        # Admin Profile → "Upload Photo" বাটন
    "remove_photo_btn": None,        # Admin Profile → "Remove Photo" বাটন
    "save_profile_btn": None,        # Admin Profile → "Save Changes" বাটন
    "exit_dashboard_btn": None,      # Sidebar → "Exit Dashboard" বাটন
}


# ------------------------------------------------------------------------------
# 3. HELPER FUNCTIONS (এগুলোতে হাত দেওয়ার দরকার নেই)
# ------------------------------------------------------------------------------
def get_color(key):
    """Return a color value from THEME by key."""
    return THEME[key]


def render_qss(template_str):
    """Replace @token placeholders in a Qt stylesheet with values from THEME."""
    return re.sub(r"@([a-zA-Z0-9_]+)", lambda m: THEME[m.group(1)], template_str)


def darken_color(color_str, factor=0.82):
    """Slightly darken a #RRGGBB hex color for hover states; safely pass named colors through."""
    c = (color_str or "").strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", c):
        r = max(0, int(int(c[1:3], 16) * factor))
        g = max(0, int(int(c[3:5], 16) * factor))
        b = max(0, int(int(c[5:7], 16) * factor))
        return f"#{r:02X}{g:02X}{b:02X}"
    return c


def get_button_override(key):
    """Return a valid override color string, or None if unset / empty / 'none'."""
    val = BUTTON_OVERRIDES.get(key) if key else None
    if val is None:
        return None
    s = str(val).strip()
    if not s or s.lower() in ("none", "null", "default"):
        return None
    return s


def apply_button_override(button, key, radius=8, font_size=13):
    """Apply a single-button color override from BUTTON_OVERRIDES if configured."""
    color = get_button_override(key)
    if not color:
        button.setStyleSheet("")
        return False
    hover = darken_color(color)
    button.setStyleSheet(
        f"QPushButton {{"
        f"  background-color: {color};"
        f"  color: #FFFFFF;"
        f"  border: none;"
        f"  border-radius: {radius}px;"
        f"  padding: 0 14px;"
        f"  font-weight: 600;"
        f"  font-size: {font_size}px;"
        f"}}"
        f"QPushButton:hover {{ background-color: {hover}; }}"
        f"QPushButton:disabled {{"
        f"  background-color: {THEME['btn_disabled_bg']};"
        f"  color: {THEME['btn_disabled_text']};"
        f"}}"
    )
    return True
