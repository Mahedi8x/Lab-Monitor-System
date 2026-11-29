# Creates the MySQL database and tables automatically if they do not exist.

import os
import sys
import mysql.connector
from mysql.connector import Error

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_CONFIG

_SCHEMA_READY = False


def _has_column(cur, table, column):
    cur.execute(f"SHOW COLUMNS FROM `{table}` LIKE %s", (column,))
    return len(cur.fetchall()) > 0


def _has_index(cur, table, index_name):
    cur.execute(f"SHOW INDEX FROM `{table}` WHERE Key_name = %s", (index_name,))
    return len(cur.fetchall()) > 0


def _add_column_if_missing(cur, table, column, definition, verbose=False):
    if not _has_column(cur, table, column):
        cur.execute(f"ALTER TABLE `{table}` ADD COLUMN `{column}` {definition}")
        if verbose:
            print(f"  Added column {table}.{column}")


def _migrate_old_tables(cur, verbose=False):
    """Add any newer columns or unique indexes if an older database already exists."""
    extra_columns = {
        "admins": [
            ("full_name", "VARCHAR(100) NOT NULL DEFAULT ''"),
            ("email", "VARCHAR(120) NOT NULL DEFAULT ''"),
            ("designation", "VARCHAR(120) NOT NULL DEFAULT ''"),
            ("department", "VARCHAR(120) NOT NULL DEFAULT 'Department of CSE'"),
            ("phone", "VARCHAR(40) NOT NULL DEFAULT ''"),
            ("avatar", "MEDIUMBLOB NULL"),
            ("created_at", "DATETIME DEFAULT CURRENT_TIMESTAMP"),
        ],
        "clients": [
            ("status", "VARCHAR(20) DEFAULT 'offline'"),
            ("cpu_usage", "FLOAT DEFAULT 0"),
            ("ram_usage", "FLOAT DEFAULT 0"),
            ("os_info", "VARCHAR(200) DEFAULT ''"),
            ("last_seen", "DATETIME DEFAULT CURRENT_TIMESTAMP"),
        ],
        "blocked_websites": [
            ("pc_name", "VARCHAR(100) NOT NULL DEFAULT 'ALL'"),
            ("is_blocked", "TINYINT(1) DEFAULT 1"),
            ("updated_at", "DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        ],
        "messages": [
            ("time", "DATETIME DEFAULT CURRENT_TIMESTAMP"),
        ],
        "activity_logs": [
            ("time", "DATETIME DEFAULT CURRENT_TIMESTAMP"),
        ],
        "usb_detector": [
            ("pc_name", "VARCHAR(100) NOT NULL DEFAULT ''"),
            ("drive", "VARCHAR(50) NOT NULL DEFAULT ''"),
            ("action", "VARCHAR(200) NOT NULL DEFAULT ''"),
            ("time", "DATETIME DEFAULT CURRENT_TIMESTAMP"),
        ],
    }

    for table, columns in extra_columns.items():
        for col_name, col_def in columns:
            _add_column_if_missing(cur, table, col_name, col_def, verbose)

    if not _has_index(cur, "admins", "username"):
        try:
            cur.execute("ALTER TABLE admins ADD UNIQUE KEY username (username)")
        except Error:
            pass

    if not _has_index(cur, "clients", "uq_pc"):
        try:
            cur.execute(
                """
                DELETE c1 FROM clients c1
                INNER JOIN clients c2 ON c1.pc_name = c2.pc_name AND c1.id > c2.id
                WHERE c1.pc_name <> ''
                """
            )
            cur.execute("ALTER TABLE clients ADD UNIQUE KEY uq_pc (pc_name)")
        except Error:
            pass

    if not _has_index(cur, "blocked_websites", "uq_pc_domain"):
        try:
            cur.execute("ALTER TABLE blocked_websites ADD UNIQUE KEY uq_pc_domain (pc_name, domain)")
        except Error:
            pass


def ensure_schema(verbose=False):
    """Create database and all 5 required tables if missing."""
    global _SCHEMA_READY
    if _SCHEMA_READY:
        return True

    conn = None
    try:
        server_cfg = {k: v for k, v in DB_CONFIG.items() if k != "database"}
        db_name = DB_CONFIG["database"]

        conn = mysql.connector.connect(**server_cfg)
        cur = conn.cursor()

        cur.execute(
            f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        cur.execute(f"USE `{db_name}`")

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS admins (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                username VARCHAR(50) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                email VARCHAR(120) NOT NULL DEFAULT '',
                designation VARCHAR(120) NOT NULL DEFAULT '',
                department VARCHAR(120) NOT NULL DEFAULT 'Department of CSE',
                phone VARCHAR(40) NOT NULL DEFAULT '',
                avatar MEDIUMBLOB NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS clients (
                id INT AUTO_INCREMENT PRIMARY KEY,
                pc_name VARCHAR(100) NOT NULL,
                ip VARCHAR(50),
                status VARCHAR(20) DEFAULT 'offline',
                cpu_usage FLOAT DEFAULT 0,
                ram_usage FLOAT DEFAULT 0,
                os_info VARCHAR(200) DEFAULT '',
                last_seen DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY uq_pc (pc_name)
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                sender VARCHAR(100),
                receiver VARCHAR(100),
                message TEXT,
                time DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                pc_name VARCHAR(100),
                action VARCHAR(200),
                time DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS blocked_websites (
                id INT AUTO_INCREMENT PRIMARY KEY,
                pc_name VARCHAR(100) NOT NULL DEFAULT 'ALL',
                domain VARCHAR(255) NOT NULL,
                is_blocked TINYINT(1) DEFAULT 1,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                UNIQUE KEY uq_pc_domain (pc_name, domain)
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS usb_detector (
                id INT AUTO_INCREMENT PRIMARY KEY,
                pc_name VARCHAR(100) NOT NULL,
                drive VARCHAR(50) NOT NULL DEFAULT '',
                action VARCHAR(200) NOT NULL DEFAULT '',
                time DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        _migrate_old_tables(cur, verbose)

        # Backfill existing USB logs from activity_logs if usb_detector is empty
        cur.execute("SELECT COUNT(*) FROM usb_detector")
        usb_count = cur.fetchall()[0][0]
        if usb_count == 0:
            cur.execute(
                """
                INSERT INTO usb_detector (pc_name, drive, action, time)
                SELECT
                    pc_name,
                    TRIM(REPLACE(action, 'USB Detected: Drive ', '')) AS drive,
                    action,
                    time
                FROM activity_logs
                WHERE action LIKE 'USB Detected%'
                ORDER BY id ASC
                """
            )

        conn.commit()
        cur.close()
        _SCHEMA_READY = True

        if verbose:
            print("Database and all 6 tables are ready.")
        return True

    except Error as e:
        print(f"[DB Schema Error] {e}")
        return False
    finally:
        if conn:
            try:
                conn.close()
            except Error:
                pass
