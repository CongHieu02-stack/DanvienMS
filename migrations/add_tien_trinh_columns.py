"""
Migration: Thêm các cột tiến trình tu trì vào bảng nhansu (SQLite)
"""
import sys
import os
import sqlite3

# Đảm bảo import được config.py từ thư mục gốc
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_PATH

def migrate():
    print(f"Connecting to SQLite database at: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Danh sách các cột cần thêm
    columns_to_add = [
        ("ngay_thinh_sinh", "DATE"),
        ("ngay_tap_sinh", "DATE"),
        ("ngay_khan_tam", "DATE"),
        ("ngay_khan_trong", "DATE"),
        ("ngay_chuc_nam", "DATE"),
        ("ngay_pho_te", "DATE"),
        ("ngay_linh_muc", "DATE")
    ]
    
    try:
        # Lấy danh sách cột hiện tại
        cursor.execute("PRAGMA table_info(nhansu)")
        existing_cols = {row[1] for row in cursor.fetchall()}
        
        # Thêm các cột chưa tồn tại
        for col_name, col_type in columns_to_add:
            if col_name not in existing_cols:
                cursor.execute(f"ALTER TABLE nhansu ADD COLUMN {col_name} {col_type} DEFAULT NULL")
                print(f"[OK] Added column '{col_name}' ({col_type}) to table nhansu")
            else:
                print(f"[INFO] Column '{col_name}' already exists")
        
        # Đồng bộ dữ liệu cũ (nếu có)
        cursor.execute("PRAGMA table_info(nhansu)")
        updated_cols = {row[1] for row in cursor.fetchall()}
        
        if "khan_tam" in updated_cols and "ngay_khan_tam" in updated_cols:
            cursor.execute("UPDATE nhansu SET ngay_khan_tam = khan_tam WHERE ngay_khan_tam IS NULL AND khan_tam IS NOT NULL")
            print("[SYNC] Synced data from 'khan_tam' to 'ngay_khan_tam'")
            
        if "khan_tron" in updated_cols and "ngay_khan_trong" in updated_cols:
            cursor.execute("UPDATE nhansu SET ngay_khan_trong = khan_tron WHERE ngay_khan_trong IS NULL AND khan_tron IS NOT NULL")
            print("[SYNC] Synced data from 'khan_tron' to 'ngay_khan_trong'")
            
        conn.commit()
        print("[SUCCESS] Migration completed successfully!")
        
    except sqlite3.Error as err:
        print(f"[ERROR] Error: {err}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    migrate()
