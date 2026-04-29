"""
Migration: Thêm cột 'ho' vào bảng nhansu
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
        # Thêm cột ho sau cột ten_thanh
        cursor.execute("""
            ALTER TABLE nhansu 
            ADD COLUMN ho VARCHAR(100) AFTER ten_thanh
        """)
        print("✅ Đã thêm cột 'ho' vào bảng nhansu")
        
        # Cập nhật index nếu cần
        cursor.execute("""
            ALTER TABLE nhansu 
            ADD INDEX idx_ho (ho)
        """)
        print("✅ Đã tạo index cho cột 'ho'")
        
        conn.commit()
        print("🎉 Migration hoàn tất!")
        
    except mysql.connector.Error as err:
        if err.errno == 1060:  # Duplicate column
            print("⚠️ Cột 'ho' đã tồn tại")
        else:
            print(f"❌ Lỗi: {err}")
            conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    migrate()
