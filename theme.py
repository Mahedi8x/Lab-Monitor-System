import re


THEME = {
    "app_bg": "#F8FAFC",
    "card_bg": "#FFFFFF",
    "subcard_bg": "#F8FAFC",
    "topbar_bg": "#FFFFFF",
    "border": "#E2E8F0",
    "input_border": "#CBD5E1",
    "divider": "#F1F5F9",

    "sidebar_bg": "#0B231D",
    "sidebar_bg_end": "#0F3128",
    "sidebar_border": "#143A30",
    "sidebar_divider": "#163E34",
    "sidebar_text": "#CBD5E1",
    "sidebar_subtext": "#94A3B8",
    "sidebar_active_bg": "#059669",
    "sidebar_active_text": "#FFFFFF",
    "client_header_bg": "#0B231D",
    "client_header_subtitle": "#A7F3D0",

    "text_primary": "#0F172A",
    "text_secondary": "#334155",
    "text_label": "#475569",
    "text_muted": "#64748B",
    "text_white": "#FFFFFF",

    "btn_primary_bg": "#059669",
    "btn_primary_hover": "#047857",
    "btn_primary_pressed": "#065F46",
    "btn_primary_text": "#FFFFFF",

    "btn_success_bg": "#059669",
    "btn_success_hover": "#047857",
    "btn_success_text": "#FFFFFF",

    "btn_danger_bg": "#DC2626",
    "btn_danger_hover": "#B91C1C",
    "btn_danger_text": "#FFFFFF",

    "btn_secondary_bg": "#FFFFFF",
    "btn_secondary_hover_bg": "#F0FDF4",
    "btn_secondary_text": "#334155",
    "btn_secondary_border": "#CBD5E1",

    "btn_danger_outline_bg": "#FFFFFF",
    "btn_danger_outline_hover_bg": "#FEF2F2",
    "btn_danger_outline_text": "#DC2626",
    "btn_danger_outline_border": "#FECACA",
    "btn_danger_outline_hover_border": "#EF4444",

    "btn_logout_text": "#FCA5A5",
    "btn_logout_hover_bg": "#DC2626",

    "btn_disabled_bg": "#E2E8F0",
    "btn_disabled_text": "#94A3B8",

    "accent": "#059669",
    "accent_dark": "#047857",
    "accent_light_bg": "#ECFDF5",
    "accent_light_border": "#A7F3D0",
    "accent_hover_tint": "#F0FDF4",
    "brand_fallback_bg": "#10B981",
    "progress_bg": "#E2E8F0",
    "progress_fill": "#059669",

    "status_online": "#059669",
    "status_offline": "#64748B",
    "status_danger": "#DC2626",
    "status_warning": "#D97706",
    "status_warning_dark": "#B45309",
    "status_info": "#0284C7",

    "alert_error_bg": "#FEF2F2",
    "alert_error_text": "#B91C1C",
    "alert_error_border": "#FECACA",
}

BUTTON_OVERRIDES = {
    "login_btn": None,
    "register_btn": None,

    "client_connect_btn": None,
    "client_disconnect_btn": None,
    "client_send_btn": None,

    "shutdown_all_btn": None,
    "block_all_sites_btn": None,
    "unblock_all_sites_btn": None,
    "block_all_browsers_btn": None,
    "add_site_btn": None,
    "refresh_usb_btn": None,
    "send_broadcast_btn": None,
    "upload_photo_btn": None,
    "remove_photo_btn": None,
    "save_profile_btn": None,
    "exit_dashboard_btn": None,
}


def get_color(key):
    return THEME[key]


def render_qss(template_str):
    return re.sub(r"@([a-zA-Z0-9_]+)", lambda m: THEME[m.group(1)], template_str)


def darken_color(color_str, factor=0.82):
    c = (color_str or "").strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", c):
        r = max(0, int(int(c[1:3], 16) * factor))
        g = max(0, int(int(c[3:5], 16) * factor))
        b = max(0, int(int(c[5:7], 16) * factor))
        return f"#{r:02X}{g:02X}{b:02X}"
    return c


def get_button_override(key):
    val = BUTTON_OVERRIDES.get(key) if key else None
    if val is None:
        return None
    s = str(val).strip()
    if not s or s.lower() in ("none", "null", "default"):
        return None
    return s


def apply_button_override(button, key, radius=8, font_size=13):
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
