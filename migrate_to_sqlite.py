"""
Migration Tool: MySQL → SQLite
Chạy 1 lần để chuyển dữ liệu từ MySQL sang SQLite cho offline mode.

Cách dùng:
    python migrate_to_sqlite.py
"""
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# MySQL Config cũ để migrate
MYSQL_DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Hieu2005!",
    "database": "danvien",
    "port": 3306
}

try:
    import mysql.connector
except ImportError:
    print("❌ Không tìm thấy mysql-connector-python. Cài bằng: pip install mysql-connector-python")
    sys.exit(1)

from repositories.sqlite_repository import SQLiteNhanSuRepository
from entities.nhan_su import NhanSu
from config import DB_PATH


def migrate():
    print("=" * 60)
    print("  MIGRATION TOOL: MySQL -> SQLite")
    print("  Dan Vien An Phuoc - He thong Quan ly Nhan su")
    print("=" * 60)

    # 1. Ket noi MySQL
    print("\nConnecting to MySQL...")
    try:
        mysql_conn = mysql.connector.connect(**MYSQL_DB_CONFIG)
        cursor = mysql_conn.cursor(dictionary=True)
        print("[+] Connected to MySQL successfully!")
    except Exception as e:
        print(f"[-] Could not connect to MySQL: {e}")
        print("\nIf you do not need to migrate old data, the app will run fine with empty SQLite.")
        return

    # 2. Khoi tao SQLite
    print(f"\nCreating SQLite database at: {DB_PATH}")
    sqlite_repo = SQLiteNhanSuRepository(DB_PATH)
    print("[+] SQLite database is ready!")

    # 3. Doc du lieu tu MySQL
    print("\nReading data from MySQL...")
    cursor.execute("SELECT * FROM nhansu")
    rows = cursor.fetchall()
    print(f"   Found {len(rows)} records in MySQL")

    # 4. Chuyen sang SQLite
    if len(rows) == 0:
        print("\nNo data to migrate.")
    else:
        print("\nMigrating data to SQLite...")
        success = 0
        errors = 0
        for row in rows:
            try:
                # Xu ly date objects thanh string
                for key in ['ngay_sinh', 'ngay_thinh_sinh', 'khan_tam', 'khan_tron']:
                    if row.get(key) and hasattr(row[key], 'strftime'):
                        row[key] = row[key].strftime('%Y-%m-%d')

                if row.get('ngay_cap_nhat_anh') and hasattr(row['ngay_cap_nhat_anh'], 'strftime'):
                    row['ngay_cap_nhat_anh'] = row['ngay_cap_nhat_anh'].strftime('%Y-%m-%d %H:%M:%S')

                # Filter keys to match SQLite schema
                valid_keys = ['id', 'ten_thanh', 'ho', 'ten', 'ngay_sinh', 'ngay_thinh_sinh', 'khan_tam', 'khan_tron', 'chuc_vu', 'hinh_anh', 'ngay_cap_nhat_anh', 'note']
                row_filtered = {k: v for k, v in row.items() if k in valid_keys}

                ns = NhanSu(**row_filtered)
                sqlite_repo.add(ns)
                success += 1
                print(f"   [+] [{success}] {ns.ten_thanh} {ns.ho} {ns.ten} ({ns.chuc_vu})")
            except Exception as e:
                errors += 1
                print(f"   [-] Error: {row.get('ten', 'N/A')} - {e}")

        print(f"\n{'=' * 60}")
        print(f"  RESULT: {success} success, {errors} errors")
        print(f"{'=' * 60}")

    # 5. Dong ket noi MySQL
    cursor.close()
    mysql_conn.close()
    print("\n[+] Migration completed! App is now running offline with SQLite.")
    print(f"   Database file: {DB_PATH}")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    migrate()
    input("\nPress Enter to exit...")
