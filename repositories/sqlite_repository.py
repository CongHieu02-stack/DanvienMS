"""
SQLite Repository — Lưu trữ offline hoàn toàn (không cần cài MySQL)
File database: danvien.db sẽ được tạo tự động cạnh file .exe
"""
import sqlite3
import os
from entities.nhan_su import NhanSu


class SQLiteNhanSuRepository:
    def __init__(self, db_path=None):
        if db_path is None:
            # Mặc định: đặt DB cạnh file main.py (hoặc .exe khi đóng gói)
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base_dir, "danvien.db")
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Tự động tạo bảng nếu chưa tồn tại"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS nhansu (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ten_thanh TEXT DEFAULT '',
                ho TEXT DEFAULT '',
                ten TEXT DEFAULT '',
                ngay_sinh DATE,
                ngay_thinh_sinh DATE,
                khan_tam DATE,
                khan_tron DATE,
                chuc_vu TEXT DEFAULT '',
                hinh_anh TEXT DEFAULT 'default.png',
                ngay_cap_nhat_anh DATETIME,
                note TEXT DEFAULT '',
                ngay_tap_sinh DATE,
                ngay_khan_tam DATE,
                ngay_khan_trong DATE,
                ngay_chuc_nam DATE,
                ngay_pho_te DATE,
                ngay_linh_muc DATE
            )
        """)
        conn.commit()
        conn.close()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Trả về dict-like rows
        return conn

    def add(self, ns: NhanSu):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """INSERT INTO nhansu (ten_thanh, ho, ten, ngay_sinh, ngay_thinh_sinh, khan_tam, khan_tron, 
                                      chuc_vu, hinh_anh, ngay_cap_nhat_anh, note, ngay_tap_sinh, 
                                      ngay_khan_tam, ngay_khan_trong, ngay_chuc_nam, ngay_pho_te, ngay_linh_muc)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
        values = (ns.ten_thanh, ns.ho, ns.ten, ns.ngay_sinh, ns.ngay_thinh_sinh,
                  ns.khan_tam, ns.khan_tron, ns.chuc_vu, ns.hinh_anh, ns.ngay_cap_nhat_anh, ns.note,
                  ns.ngay_tap_sinh, ns.ngay_khan_tam, ns.ngay_khan_trong, ns.ngay_chuc_nam, ns.ngay_pho_te, ns.ngay_linh_muc)
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()

    def get_all(self, search_name=""):
        conn = self.get_connection()
        cursor = conn.cursor()
        if search_name:
            query = "SELECT * FROM nhansu WHERE ten LIKE ? OR ho LIKE ? OR ten_thanh LIKE ?"
            cursor.execute(query, (f"%{search_name}%", f"%{search_name}%", f"%{search_name}%"))
        else:
            cursor.execute("SELECT * FROM nhansu")
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        return [NhanSu(**dict(row)) for row in results]

    def update(self, ns: NhanSu):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """UPDATE nhansu 
                   SET ten_thanh=?, ho=?, ten=?, ngay_sinh=?, ngay_thinh_sinh=?, khan_tam=?, khan_tron=?, 
                       chuc_vu=?, hinh_anh=?, ngay_cap_nhat_anh=?, note=?, ngay_tap_sinh=?, 
                       ngay_khan_tam=?, ngay_khan_trong=?, ngay_chuc_nam=?, ngay_pho_te=?, ngay_linh_muc=? 
                   WHERE id = ?"""
        values = (ns.ten_thanh, ns.ho, ns.ten, ns.ngay_sinh, ns.ngay_thinh_sinh,
                  ns.khan_tam, ns.khan_tron, ns.chuc_vu, ns.hinh_anh,
                  ns.ngay_cap_nhat_anh, ns.note, ns.ngay_tap_sinh, ns.ngay_khan_tam,
                  ns.ngay_khan_trong, ns.ngay_chuc_nam, ns.ngay_pho_te, ns.ngay_linh_muc, ns.id)
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()

    def delete(self, ns_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM nhansu WHERE id=?", (ns_id,))
        conn.commit()
        cursor.close()
        conn.close()
