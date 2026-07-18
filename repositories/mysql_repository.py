import mysql.connector
from config import DB_CONFIG
from entities.nhan_su import NhanSu

class MySQLNhanSuRepository:
    def get_connection(self):
        return mysql.connector.connect(**DB_CONFIG)

    def _map_to_entity(self, row):
        if not row:
            return None
        return NhanSu(
            id=row.get("id"),
            ten_thanh=row.get("ten_thanh", ""),
            ho=row.get("ho", ""),
            ten=row.get("ten", ""),
            ngay_sinh=row.get("ngay_sinh"),
            ngay_thinh_sinh=row.get("ngay_thinh_sinh"),
            ngay_tap_sinh=row.get("ngay_tap_sinh"),
            ngay_khan_tam=row.get("ngay_khan_tam") or row.get("khan_tam"),
            ngay_khan_trong=row.get("ngay_khan_trong") or row.get("khan_tron"),
            khan_tam=row.get("khan_tam"),
            khan_tron=row.get("khan_tron"),
            chuc_vu=row.get("chuc_vu", ""),
            hinh_anh=row.get("hinh_anh", "default.png"),
            ngay_cap_nhat_anh=row.get("ngay_cap_nhat_anh"),
            note=row.get("note", ""),
            ngay_chuc_nam=row.get("ngay_chuc_nam"),
            ngay_pho_te=row.get("ngay_pho_te"),
            ngay_linh_muc=row.get("ngay_linh_muc")
        )

    def add(self, ns: NhanSu):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """INSERT INTO nhansu (ten_thanh, ho, ten, ngay_sinh, ngay_thinh_sinh, ngay_tap_sinh, 
                                       ngay_khan_tam, ngay_khan_trong, ngay_chuc_nam, ngay_pho_te, 
                                       ngay_linh_muc, khan_tam, khan_tron, chuc_vu, hinh_anh, 
                                       ngay_cap_nhat_anh)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
        values = (ns.ten_thanh, ns.ho, ns.ten, ns.ngay_sinh, ns.ngay_thinh_sinh, ns.ngay_tap_sinh,
                  ns.ngay_khan_tam, ns.ngay_khan_trong, ns.ngay_chuc_nam, ns.ngay_pho_te,
                  ns.ngay_linh_muc, ns.khan_tam, ns.khan_tron, ns.chuc_vu, ns.hinh_anh,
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
        return [self._map_to_entity(row) for row in results]

    def update(self, ns: NhanSu):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """UPDATE nhansu 
                   SET ten_thanh=%s, ho=%s, ten=%s, ngay_sinh=%s, ngay_thinh_sinh=%s, ngay_tap_sinh=%s, 
                       ngay_khan_tam=%s, ngay_khan_trong=%s, ngay_chuc_nam=%s, ngay_pho_te=%s, 
                       ngay_linh_muc=%s, khan_tam=%s, khan_tron=%s, chuc_vu=%s, hinh_anh=%s, 
                       ngay_cap_nhat_anh=%s 
                   WHERE id = %s"""
        values = (ns.ten_thanh, ns.ho, ns.ten, ns.ngay_sinh, ns.ngay_thinh_sinh, ns.ngay_tap_sinh,
                  ns.ngay_khan_tam, ns.ngay_khan_trong, ns.ngay_chuc_nam, ns.ngay_pho_te,
                  ns.ngay_linh_muc, ns.khan_tam, ns.khan_tron, ns.chuc_vu, ns.hinh_anh,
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