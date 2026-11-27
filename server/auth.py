# Admin authentication and profile management (SHA-256 + salt, MySQL)

import hashlib
import os
import sys
import mysql.connector
from mysql.connector import Error

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_CONFIG
from database.schema import ensure_schema

PEPPER = "lab_monitor_secret_pepper"


def _make_salt():
    """Generate a random 16-character hex salt."""
    return os.urandom(8).hex()


def _hash_password(password, salt=""):
    """Hash password with salt and pepper using SHA-256."""
    text = password + salt + PEPPER
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _verify_password(plain_password, stored_value):
    """Check if a plain password matches the stored 'salt$hash' string."""
    if not stored_value or "$" not in stored_value:
        return False
    salt, saved_hash = stored_value.split("$", 1)
    return _hash_password(plain_password, salt) == saved_hash


def _connect():
    ensure_schema(verbose=False)
    return mysql.connector.connect(**DB_CONFIG)


def _format_admin(row):
    """Convert a MySQL admin row into a clean Python dict."""
    avatar = row.get("avatar")
    if isinstance(avatar, (bytearray, memoryview)):
        avatar = bytes(avatar)

    return {
        "id": row.get("id"),
        "full_name": row.get("full_name") or row.get("username") or "Admin",
        "username": row.get("username") or "",
        "email": row.get("email") or "",
        "designation": row.get("designation") or "",
        "department": row.get("department") or "Department of CSE",
        "phone": row.get("phone") or "",
        "avatar": avatar if avatar else None,
    }


def register_admin(full_name, username, password):
    """Create a new admin account in MySQL."""
    full_name = full_name.strip()
    username = username.strip().lower()

    if not full_name or not username or not password.strip():
        return False, "All fields are required."
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."

    salt = _make_salt()
    stored_password = f"{salt}${_hash_password(password, salt)}"

    try:
        conn = _connect()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO admins (full_name, username, password) VALUES (%s, %s, %s)",
            (full_name, username, stored_password),
        )
        conn.commit()
        cur.close()
        conn.close()
        return True, f"Account created! Welcome, {full_name}."
    except Error as e:
        if "Duplicate entry" in str(e):
            return False, f"Username '{username}' is already taken."
        return False, f"Database error: {e}"


def login_admin(username, password):
    """Verify admin username and password."""
    username = username.strip().lower()
    if not username or not password.strip():
        return False, "Please enter username and password.", {}

    try:
        conn = _connect()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM admins WHERE username = %s", (username,))
        row = cur.fetchone()
        cur.close()
        conn.close()

        if not row:
            return False, "Username not found.", {}

        if not _verify_password(password, row.get("password") or ""):
            return False, "Incorrect password.", {}

        profile = _format_admin(row)
        return True, f"Welcome back, {profile['full_name']}!", profile
    except Error as e:
        return False, f"Database error: {e}", {}


def get_admin_profile(admin_id):
    """Fetch the latest profile record for an admin."""
    if not admin_id:
        return None
    try:
        conn = _connect()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM admins WHERE id = %s", (int(admin_id),))
        row = cur.fetchone()
        cur.close()
        conn.close()
        return _format_admin(row) if row else None
    except Error:
        return None


def update_admin_avatar(admin_id, avatar_bytes):
    """Save or remove the admin profile picture in MySQL."""
    if not admin_id:
        return False, "Admin account not identified."
    try:
        conn = _connect()
        cur = conn.cursor()
        cur.execute(
            "UPDATE admins SET avatar = %s WHERE id = %s",
            (avatar_bytes, int(admin_id)),
        )
        conn.commit()
        cur.close()
        conn.close()
        msg = "Profile photo updated." if avatar_bytes else "Profile photo removed."
        return True, msg
    except Error as e:
        return False, f"Database error: {e}"


def update_admin_profile(
    admin_id,
    full_name,
    username,
    email="",
    designation="",
    department="",
    phone="",
    current_password="",
    new_password="",
):
    """Update admin profile fields and optionally change the password."""
    if not admin_id:
        return False, "Admin account not identified.", {}

    full_name = full_name.strip()
    username = username.strip().lower()
    email = email.strip()
    designation = designation.strip()
    department = department.strip()
    phone = phone.strip()

    if not full_name:
        return False, "Full name is required.", {}
    if len(username) < 3:
        return False, "Username must be at least 3 characters.", {}

    try:
        conn = _connect()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM admins WHERE id = %s", (int(admin_id),))
        row = cur.fetchone()
        if not row:
            cur.close()
            conn.close()
            return False, "Admin account not found.", {}

        fields = [
            "full_name = %s",
            "username = %s",
            "email = %s",
            "designation = %s",
            "department = %s",
            "phone = %s",
        ]
        values = [full_name, username, email, designation, department, phone]

        # Only validate and update password if the user entered a new one
        if new_password:
            if len(new_password) < 4:
                cur.close()
                conn.close()
                return False, "New password must be at least 4 characters.", {}
            if not _verify_password(current_password, row.get("password") or ""):
                cur.close()
                conn.close()
                return False, "Current password is incorrect.", {}

            new_salt = _make_salt()
            new_hash = f"{new_salt}${_hash_password(new_password, new_salt)}"
            fields.append("password = %s")
            values.append(new_hash)

        values.append(int(admin_id))
        sql = f"UPDATE admins SET {', '.join(fields)} WHERE id = %s"
        cur.execute(sql, tuple(values))
        conn.commit()

        cur.execute("SELECT * FROM admins WHERE id = %s", (int(admin_id),))
        updated = cur.fetchone()
        cur.close()
        conn.close()
        return True, "Profile updated successfully.", _format_admin(updated)

    except Error as e:
        if "Duplicate entry" in str(e):
            return False, f"Username '{username}' is already taken.", {}
        return False, f"Database error: {e}", {}


def admin_count():
    """Return total number of registered admin accounts."""
    try:
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM admins")
        count = cur.fetchone()[0]
        cur.close()
        conn.close()
        return count
    except Error:
        return 0
