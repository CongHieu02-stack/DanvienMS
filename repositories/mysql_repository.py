import mysql.connector
from config import DB_CONFIG
from entities.nhan_su import NhanSu

class MySQLNhanSuRepository:
    def get_connection(self):
        return mysql.connector.connect(**DB_CONFIG)

    def add(self, ns: NhanSu):
        conn = self.get_connection()
        cursor = conn.cursor()
        # Thêm ten_thanh vào câu lệnh INSERT
        query = """INSERT INTO nhansu (ten_thanh, ho, ten, ngay_sinh, ngay_thinh_sinh, khan_tam, khan_tron, chuc_vu, hinh_anh, 
                                       ngay_cap_nhat_anh)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
        values = (ns.ten_thanh, ns.ho, ns.ten, ns.ngay_sinh, ns.ngay_thinh_sinh, ns.khan_tam, ns.khan_tron, ns.chuc_vu, ns.hinh_anh,
                  ns.ngay_cap_nhat_anh)
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()

    def get_all(self, search_name=""):
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM nhansu WHERE ten LIKE %s OR ho LIKE %s OR ten_thanh LIKE %s" if search_name else "SELECT * FROM nhansu"
        cursor.execute(query, (f"%{search_name}%", f"%{search_name}%", f"%{search_name}%") if search_name else ())
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        return [NhanSu(**row) for row in results]

    def update(self, ns: NhanSu):
        conn = self.get_connection()
        cursor = conn.cursor()
        # Cập nhật ten_thanh trong câu lệnh UPDATE
        query = """UPDATE nhansu 
                   SET ten_thanh=%s, ho=%s, ten=%s, ngay_sinh=%s, ngay_thinh_sinh=%s, khan_tam=%s, khan_tron=%s, 
                       chuc_vu=%s, hinh_anh=%s, ngay_cap_nhat_anh=%s 
                   WHERE id = %s"""
        values = (ns.ten_thanh, ns.ho, ns.ten, ns.ngay_sinh, ns.ngay_thinh_sinh, ns.khan_tam, ns.khan_tron, ns.chuc_vu, ns.hinh_anh,
                  ns.ngay_cap_nhat_anh, ns.id)
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()

    def delete(self, ns_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM nhansu WHERE id=%s", (ns_id,))
        conn.commit()
        cursor.close()
        conn.close()