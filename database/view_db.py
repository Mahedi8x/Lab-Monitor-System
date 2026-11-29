"""
Quick database viewer for Lab Monitor System.
Run:
    python database/view_db.py
Or view a specific table:
    python database/view_db.py clients
    python database/view_db.py activity_logs 20
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import mysql.connector
from config import DB_CONFIG

def print_table(title, rows):
    print(f"\n{'='*70}")
    print(f"  TABLE: {title.upper()} ({len(rows)} rows)")
    print(f"{'='*70}")
    if not rows:
        print("  (Empty table / No records)")
        return

    def _fmt(v):
        if isinstance(v, (bytes, bytearray, memoryview)):
            return f"<BLOB {len(v)/1024:.1f} KB>"
        if v is None:
            return "-"
        return str(v).replace("\n", " ")

    columns = list(rows[0].keys())
    # Calculate column widths
    widths = {}
    for col in columns:
        max_val = max(len(_fmt(r.get(col))) for r in rows)
        widths[col] = max(len(col), min(max_val, 40))

    header = " | ".join(col.ljust(widths[col]) for col in columns)
    print(header)
    print("-" * len(header))

    for r in rows:
        line = []
        for col in columns:
            val = _fmt(r.get(col))
            if len(val) > widths[col]:
                val = val[:widths[col]-3] + "..."
            line.append(val.ljust(widths[col]))
        print(" | ".join(line))

def main():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cur = conn.cursor(dictionary=True)
    except Exception as e:
        print(f"[Error] Could not connect to MySQL: {e}")
        return

    tables = ["admins", "clients", "blocked_websites", "messages", "usb_detector", "activity_logs"]
    
    target_table = sys.argv[1].lower() if len(sys.argv) > 1 else None
    try:
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    except ValueError:
        limit = 15

    if target_table:
        if target_table == "usb":
            target_table = "usb_detector"
        if target_table not in tables:
            print(f"Unknown table '{target_table}'. Available: {', '.join(tables)}")
            return
        cur.execute(f"SELECT * FROM {target_table} ORDER BY id DESC LIMIT {limit}")
        rows = cur.fetchall()
        print_table(f"{target_table} (Latest {len(rows)})", rows)
    else:
        print("\n=== LAB MONITOR DATABASE SUMMARY ===")
        print(f"Database: {DB_CONFIG['database']} | Host: {DB_CONFIG['host']}\n")
        for table in tables:
            cur.execute(f"SELECT * FROM {table} ORDER BY id DESC LIMIT 10")
            rows = cur.fetchall()
            print_table(f"{table} (Latest {len(rows)})", rows)
            
        print("\nTip: View specific table or more rows:")
        print("  python database/view_db.py usb_detector")
        print("  python database/view_db.py activity_logs 50")
        print("  python database/view_db.py clients")
        print("  python database/view_db.py admins")

    cur.close()
    conn.close()

if __name__ == "__main__":
    main()
