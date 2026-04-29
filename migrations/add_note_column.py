"""
Migration: Thêm cột 'note' vào bảng nhansu
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import mysql.connector
from config import DB_CONFIG

def migrate():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    try:
        # Thêm cột note sau cột ngay_cap_nhat_anh
        cursor.execute("""
            ALTER TABLE nhansu 
            ADD COLUMN note TEXT AFTER ngay_cap_nhat_anh
        """)
        print("✅ Đã thêm cột 'note' vào bảng nhansu")
        
        conn.commit()
        print("🎉 Migration hoàn tất!")
        
    except mysql.connector.Error as err:
        if err.errno == 1060:  # Duplicate column
            print("⚠️ Cột 'note' đã tồn tại")
        else:
            print(f"❌ Lỗi: {err}")
            conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    migrate()
