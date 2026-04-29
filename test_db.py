import mysql.connector
from config import DB_CONFIG

try:
    conn = mysql.connector.connect(**DB_CONFIG)
    if conn.is_connected():
        print("✅ Kết nối Database thành công!")
        conn.close()
except Exception as e:
    print(f"❌ Lỗi kết nối: {e}")