"""Migration: Thêm cột ten_thanh vào bảng nhansu"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import mysql.connector
from config import DB_CONFIG

def migrate():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    try:
        # Kiểm tra cột đã tồn tại chưa
        cursor.execute("""
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_NAME = 'nhansu' AND COLUMN_NAME = 'ten_thanh'
        """)
        exists = cursor.fetchone()[0] > 0

        if exists:
            print("Cột ten_thanh đã tồn tại.")
        else:
            # Thêm cột ten_thanh sau cột id
            cursor.execute("""
                ALTER TABLE nhansu
                ADD COLUMN ten_thanh VARCHAR(100) AFTER id
            """)
            conn.commit()
            print("Đã thêm cột ten_thanh thành công!")

    except Exception as e:
        print(f"Lỗi: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    migrate()
