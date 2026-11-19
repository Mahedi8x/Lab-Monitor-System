"""
==============================================================
  File: server/auth.py
  Purpose: Admin authentication — register, login, password hash
==============================================================

SECURITY NOTE (for learning):
  We use SHA-256 + salt to store passwords.
  The real password is NEVER saved — only its hash.
  Even if someone reads the database, they cannot get the password.

  How hashing works:
    "mypassword" + "randomsalt"  →  sha256()  →  "a3f9bc..."
    You cannot reverse this to get "mypassword" back.
"""

import hashlib, os, sys
import mysql.connector
from mysql.connector import Error

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_CONFIG
from database.schema import ensure_schema


def _hash_password(password: str, salt: str = "") -> str:
    """
    Combines password + salt and returns SHA-256 hex string.
    Salt makes identical passwords produce different hashes.
    """
    combined = password + salt + "lab_monitor_secret_pepper"
    return hashlib.sha256(combined.encode("utf-8")).hexdigest()


def _make_salt() -> str:
    """Generates 16 random hex characters as a salt."""
    return os.urandom(8).hex()


def _conn():
    ensure_schema(verbose=False)
    return mysql.connector.connect(**DB_CONFIG)


# ── public API ───────────────────────────────────────────────

def register_admin(full_name: str, username: str, password: str) -> tuple[bool, str]:
    """
    Creates a new admin account.
    Returns (True, "success message") or (False, "error message").
    """
    if not full_name.strip() or not username.strip() or not password.strip():
        return False, "All fields are required."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."
    if len(username) < 3:
        return False, "Username must be at least 3 characters."

    salt = _make_salt()
    hashed = _hash_password(password, salt)
    # We store:  salt$hash  so we can verify later
    stored = f"{salt}${hashed}"

    try:
        c = _conn(); cur = c.cursor()
        cur.execute(
            "INSERT INTO admins (full_name, username, password) VALUES (%s, %s, %s)",
            (full_name.strip(), username.strip().lower(), stored)
        )
        c.commit(); c.close()
        return True, f"Account created! Welcome, {full_name}."
    except Error as e:
        if "Duplicate entry" in str(e):
            return False, f"Username '{username}' is already taken."
        return False, f"Database error: {e}"


def _row_to_admin(row: dict) -> dict:
    avatar = row.get("avatar")
    if isinstance(avatar, (bytearray, memoryview)):
        avatar = bytes(avatar)
    full_name = row.get("full_name") or row.get("username") or "Admin"
    return {
        "id": row.get("id"),
        "full_name": full_name,
        "username": row.get("username") or "",
        "email": row.get("email") or "",
        "designation": row.get("designation") or "",
        "department": row.get("department") or "Department of CSE",
        "phone": row.get("phone") or "",
        "avatar": avatar if avatar else None,
    }


def login_admin(username: str, password: str) -> tuple[bool, str, dict]:
    """
    Verifies login credentials.
    Returns (True, "welcome msg", admin_profile_dict)
         or (False, "error msg", {})
    """
    if not username.strip() or not password.strip():
        return False, "Please enter username and password.", {}

    try:
        c = _conn(); cur = c.cursor(dictionary=True)
        cur.execute(
            "SELECT * FROM admins WHERE username = %s",
            (username.strip().lower(),)
        )
        row = cur.fetchone(); c.close()

        if not row:
            return False, "Username not found.", {}

        # Split stored value back into salt and hash
        stored = row.get("password") or ""
        if "$" not in stored:
            return False, "Account data corrupted. Please re-register.", {}

        salt, saved_hash = stored.split("$", 1)
        if _hash_password(password, salt) == saved_hash:
            profile = _row_to_admin(row)
            return True, f"Welcome back, {profile['full_name']}!", profile
        else:
            return False, "Incorrect password.", {}

    except Error as e:
        return False, f"Database error: {e}", {}


def get_admin_profile(admin_id: int) -> dict | None:
    """Fetch latest admin profile details including avatar bytes."""
    if not admin_id:
        return None
    try:
        c = _conn(); cur = c.cursor(dictionary=True)
        cur.execute("SELECT * FROM admins WHERE id = %s", (int(admin_id),))
        row = cur.fetchone(); c.close()
        return _row_to_admin(row) if row else None
    except Error:
        return None


def update_admin_avatar(admin_id: int, avatar_bytes: bytes | None) -> tuple[bool, str]:
    """Save or clear the admin profile picture in MySQL."""
    if not admin_id:
        return False, "Admin account not identified."
    try:
        c = _conn(); cur = c.cursor()
        cur.execute(
            "UPDATE admins SET avatar = %s WHERE id = %s",
            (avatar_bytes, int(admin_id)),
        )
        c.commit(); cur.close(); c.close()
        return True, "Profile photo updated." if avatar_bytes else "Profile photo removed."
    except Error as e:
        return False, f"Database error: {e}"


def update_admin_profile(
    admin_id: int,
    full_name: str,
    username: str,
    email: str = "",
    designation: str = "",
    department: str = "",
    phone: str = "",
    current_password: str = "",
    new_password: str = "",
) -> tuple[bool, str, dict]:
    """Update admin profile details and optionally change password."""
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
        c = _conn(); cur = c.cursor(dictionary=True)
        cur.execute("SELECT * FROM admins WHERE id = %s", (int(admin_id),))
        row = cur.fetchone()
        if not row:
            cur.close(); c.close()
            return False, "Admin account not found.", {}

        new_stored_pw = None
        if new_password:
            if len(new_password) < 4:
                cur.close(); c.close()
                return False, "New password must be at least 4 characters.", {}
            stored = row.get("password") or ""
            if "$" not in stored:
                cur.close(); c.close()
                return False, "Current password record is invalid.", {}
            salt, saved_hash = stored.split("$", 1)
            if not current_password or _hash_password(current_password, salt) != saved_hash:
                cur.close(); c.close()
                return False, "Current password is incorrect.", {}
            new_salt = _make_salt()
            new_stored_pw = f"{new_salt}${_hash_password(new_password, new_salt)}"

        if new_stored_pw:
            cur.execute(
                """
                UPDATE admins
                SET full_name = %s, username = %s, email = %s,
                    designation = %s, department = %s, phone = %s, password = %s
                WHERE id = %s
                """,
                (full_name, username, email, designation, department, phone, new_stored_pw, int(admin_id)),
            )
        else:
            cur.execute(
                """
                UPDATE admins
                SET full_name = %s, username = %s, email = %s,
                    designation = %s, department = %s, phone = %s
                WHERE id = %s
                """,
                (full_name, username, email, designation, department, phone, int(admin_id)),
            )
        c.commit()

        cur.execute("SELECT * FROM admins WHERE id = %s", (int(admin_id),))
        updated_row = cur.fetchone()
        cur.close(); c.close()
        return True, "Profile updated successfully.", _row_to_admin(updated_row)
    except Error as e:
        if "Duplicate entry" in str(e):
            return False, f"Username '{username}' is already taken.", {}
        return False, f"Database error: {e}", {}


def admin_count() -> int:
    """Returns how many admin accounts exist (used to show/hide Register tab)."""
    try:
        c = _conn(); cur = c.cursor()
        cur.execute("SELECT COUNT(*) FROM admins")
        n = cur.fetchone()[0]; c.close()
        return n
    except:
        return 0
