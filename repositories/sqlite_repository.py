"""
SQLite Repository — Lưu trữ offline hoàn toàn (không cần cài MySQL)
File database: danvien.db sẽ được tạo tự động cạnh file .exe
"""
import sqlite3
import os
from entities.nhan_su import NhanSu
from entities.ban_van import DanhMucVanBan, BanVanPhapLy, HinhAnhBanVan


class SQLiteNhanSuRepository:
    def __init__(self, db_path=None):
        if db_path is None:
            # Mặc định: đặt DB cạnh file main.py (hoặc .exe khi đóng gói)
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base_dir, "danvien.db")
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Tự động tạo bảng và nâng cấp schema nếu chưa tồn tại"""
        conn = sqlite3.connect(self.db_path, timeout=5.0)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
        except Exception:
            pass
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
                ngay_linh_muc DATE,
                is_da_mat INTEGER DEFAULT 0,
                ngay_qua_doi DATE DEFAULT '',
                ghi_chu_qua_doi TEXT DEFAULT ''
            )
        """)
        conn.commit()

        # Tự động thêm cột mới nếu DB đã tồn tại từ trước (migration)
        cursor.execute("PRAGMA table_info(nhansu)")
        rows = cursor.fetchall()
        columns = [row[1] for row in rows]  # col index 1 = name, avoid Row factory issues
        if 'is_da_mat' not in columns:
            cursor.execute("ALTER TABLE nhansu ADD COLUMN is_da_mat INTEGER DEFAULT 0")
            conn.commit()
        if 'ngay_qua_doi' not in columns:
            cursor.execute("ALTER TABLE nhansu ADD COLUMN ngay_qua_doi TEXT DEFAULT NULL")
            conn.commit()
        if 'ghi_chu_qua_doi' not in columns:
            cursor.execute("ALTER TABLE nhansu ADD COLUMN ghi_chu_qua_doi TEXT DEFAULT NULL")
            conn.commit()
        conn.close()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=5.0)
        conn.row_factory = sqlite3.Row  # Trả về dict-like rows
        return conn

    def add(self, ns: NhanSu):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """INSERT INTO nhansu (ten_thanh, ho, ten, ngay_sinh, ngay_thinh_sinh, khan_tam, khan_tron, 
                                      chuc_vu, hinh_anh, ngay_cap_nhat_anh, note, ngay_tap_sinh, 
                                      ngay_khan_tam, ngay_khan_trong, ngay_chuc_nam, ngay_pho_te, ngay_linh_muc,
                                      is_da_mat, ngay_qua_doi, ghi_chu_qua_doi)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
        values = (ns.ten_thanh, ns.ho, ns.ten, ns.ngay_sinh, ns.ngay_thinh_sinh,
                  ns.khan_tam, ns.khan_tron, ns.chuc_vu, ns.hinh_anh, ns.ngay_cap_nhat_anh, ns.note,
                  ns.ngay_tap_sinh, ns.ngay_khan_tam, ns.ngay_khan_trong, ns.ngay_chuc_nam, ns.ngay_pho_te, ns.ngay_linh_muc,
                  ns.is_da_mat, ns.ngay_qua_doi, ns.ghi_chu_qua_doi)
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()

    def _row_to_nhansu(self, row):
        if not row:
            return None
        d = dict(row)
        try:
            return NhanSu(**d)
        except TypeError:
            import inspect
            sig = inspect.signature(NhanSu.__init__)
            valid_keys = {param for param in sig.parameters if param != 'self'}
            filtered_d = {k: v for k, v in d.items() if k in valid_keys}
            return NhanSu(**filtered_d)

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
        return [self._row_to_nhansu(row) for row in results]

    def update(self, ns: NhanSu):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """UPDATE nhansu 
                   SET ten_thanh=?, ho=?, ten=?, ngay_sinh=?, ngay_thinh_sinh=?, khan_tam=?, khan_tron=?, 
                       chuc_vu=?, hinh_anh=?, ngay_cap_nhat_anh=?, note=?, ngay_tap_sinh=?, 
                       ngay_khan_tam=?, ngay_khan_trong=?, ngay_chuc_nam=?, ngay_pho_te=?, ngay_linh_muc=?,
                       is_da_mat=?, ngay_qua_doi=?, ghi_chu_qua_doi=?
                   WHERE id = ?"""
        values = (ns.ten_thanh, ns.ho, ns.ten, ns.ngay_sinh, ns.ngay_thinh_sinh,
                  ns.khan_tam, ns.khan_tron, ns.chuc_vu, ns.hinh_anh,
                  ns.ngay_cap_nhat_anh, ns.note, ns.ngay_tap_sinh, ns.ngay_khan_tam,
                  ns.ngay_khan_trong, ns.ngay_chuc_nam, ns.ngay_pho_te, ns.ngay_linh_muc,
                  ns.is_da_mat, ns.ngay_qua_doi, ns.ghi_chu_qua_doi, ns.id)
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


class SQLiteBanVanRepository:
    def __init__(self, db_path=None):
        if db_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base_dir, "danvien.db")
        self.db_path = db_path
        self._init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=5.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        conn = self.get_connection()
        try:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
        except Exception:
            pass
        cursor = conn.cursor()

        # Bảng danh mục văn bản (thư mục)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS van_ban_danh_muc (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ten_danh_muc TEXT NOT NULL,
                mo_ta TEXT DEFAULT '',
                thu_tu INTEGER DEFAULT 0,
                ngay_tao DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Bảng bản văn pháp lý
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ban_van_phap_ly (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                danh_muc_id INTEGER,
                tieu_de TEXT NOT NULL,
                so_hieu TEXT DEFAULT '',
                ngay_ban_hanh DATE,
                co_quan_ban_hanh TEXT DEFAULT '',
                noi_dung TEXT DEFAULT '',
                ghi_chu TEXT DEFAULT '',
                is_quan_trong INTEGER DEFAULT 1,
                ngay_tao DATETIME DEFAULT CURRENT_TIMESTAMP,
                ngay_cap_nhat DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (danh_muc_id) REFERENCES van_ban_danh_muc(id) ON DELETE CASCADE
            )
        """)

        # Bảng hình ảnh đính kèm của bản văn
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ban_van_hinh_anh (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ban_van_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                mo_ta TEXT DEFAULT '',
                thu_tu INTEGER DEFAULT 0,
                FOREIGN KEY (ban_van_id) REFERENCES ban_van_phap_ly(id) ON DELETE CASCADE
            )
        """)
        conn.commit()

        # Seed 2 danh mục mặc định nếu chưa có
        cursor.execute("SELECT COUNT(*) as cnt FROM van_ban_danh_muc")
        row = cursor.fetchone()
        if row and row['cnt'] == 0:
            cursor.execute("INSERT INTO van_ban_danh_muc (ten_danh_muc, mo_ta, thu_tu) VALUES (?, ?, ?)",
                           ("Bản văn của Giáo hội", "Sắc lệnh, Thỉnh nguyện thư, Hiến chế, Tuyên ngôn...", 1))
            cursor.execute("INSERT INTO van_ban_danh_muc (ten_danh_muc, mo_ta, thu_tu) VALUES (?, ?, ?)",
                           ("Bản văn của Xã hội", "Quyết định, Thông báo, Giấy phép, Nghị định...", 2))
            conn.commit()

        conn.close()

    # --- DANH MỤC CRUD ---
    def get_all_danh_muc(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """
            SELECT d.*, COUNT(b.id) as count_ban_van
            FROM van_ban_danh_muc d
            LEFT JOIN ban_van_phap_ly b ON d.id = b.danh_muc_id
            GROUP BY d.id
            ORDER BY d.thu_tu ASC, d.id ASC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        return [DanhMucVanBan(**dict(row)) for row in rows]

    def add_danh_muc(self, danh_muc: DanhMucVanBan):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO van_ban_danh_muc (ten_danh_muc, mo_ta, thu_tu) VALUES (?, ?, ?)",
                       (danh_muc.ten_danh_muc, danh_muc.mo_ta, danh_muc.thu_tu))
        conn.commit()
        last_id = cursor.lastrowid
        conn.close()
        return last_id

    def update_danh_muc(self, danh_muc: DanhMucVanBan):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE van_ban_danh_muc SET ten_danh_muc=?, mo_ta=?, thu_tu=? WHERE id=?",
                       (danh_muc.ten_danh_muc, danh_muc.mo_ta, danh_muc.thu_tu, danh_muc.id))
        conn.commit()
        conn.close()

    def delete_danh_muc(self, danh_muc_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM ban_van_phap_ly WHERE danh_muc_id=?", (danh_muc_id,))
        bv_ids = [row['id'] for row in cursor.fetchall()]
        all_files = []
        for bv_id in bv_ids:
            cursor.execute("SELECT file_name FROM ban_van_hinh_anh WHERE ban_van_id=?", (bv_id,))
            all_files.extend([row['file_name'] for row in cursor.fetchall()])
            cursor.execute("DELETE FROM ban_van_hinh_anh WHERE ban_van_id=?", (bv_id,))
        cursor.execute("DELETE FROM ban_van_phap_ly WHERE danh_muc_id=?", (danh_muc_id,))
        cursor.execute("DELETE FROM van_ban_danh_muc WHERE id=?", (danh_muc_id,))
        conn.commit()
        conn.close()
        return all_files

    # --- BẢN VĂN CRUD ---
    def get_all_ban_van(self, danh_muc_id=None, search_term=""):
        conn = self.get_connection()
        cursor = conn.cursor()

        sql = """
            SELECT b.*, d.ten_danh_muc
            FROM ban_van_phap_ly b
            LEFT JOIN van_ban_danh_muc d ON b.danh_muc_id = d.id
            WHERE 1=1
        """
        params = []
        if danh_muc_id:
            sql += " AND b.danh_muc_id = ?"
            params.append(danh_muc_id)
        if search_term:
            sql += " AND (b.tieu_de LIKE ? OR b.so_hieu LIKE ? OR b.co_quan_ban_hanh LIKE ? OR b.noi_dung LIKE ?)"
            p = f"%{search_term}%"
            params.extend([p, p, p, p])

        sql += " ORDER BY b.is_quan_trong DESC, b.id DESC"
        cursor.execute(sql, params)
        rows = cursor.fetchall()

        results = []
        for row in rows:
            bv_dict = dict(row)
            cursor.execute("SELECT * FROM ban_van_hinh_anh WHERE ban_van_id=? ORDER BY thu_tu ASC, id ASC", (bv_dict['id'],))
            img_rows = cursor.fetchall()
            hinh_anh_list = [HinhAnhBanVan(**dict(img_row)) for img_row in img_rows]
            bv_dict['hinh_anh_list'] = hinh_anh_list
            results.append(BanVanPhapLy(**bv_dict))

        conn.close()
        return results

    def get_ban_van_by_id(self, bv_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT b.*, d.ten_danh_muc
            FROM ban_van_phap_ly b
            LEFT JOIN van_ban_danh_muc d ON b.danh_muc_id = d.id
            WHERE b.id = ?
        """, (bv_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return None
        bv_dict = dict(row)
        cursor.execute("SELECT * FROM ban_van_hinh_anh WHERE ban_van_id=? ORDER BY thu_tu ASC, id ASC", (bv_id,))
        img_rows = cursor.fetchall()
        bv_dict['hinh_anh_list'] = [HinhAnhBanVan(**dict(img_row)) for img_row in img_rows]
        conn.close()
        return BanVanPhapLy(**bv_dict)

    def add_ban_van(self, bv: BanVanPhapLy, images_data=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """
            INSERT INTO ban_van_phap_ly (danh_muc_id, tieu_de, so_hieu, ngay_ban_hanh, co_quan_ban_hanh, noi_dung, ghi_chu, is_quan_trong)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        values = (bv.danh_muc_id, bv.tieu_de, bv.so_hieu, bv.ngay_ban_hanh, bv.co_quan_ban_hanh, bv.noi_dung, bv.ghi_chu, bv.is_quan_trong)
        cursor.execute(query, values)
        bv_id = cursor.lastrowid

        if images_data:
            for idx, img in enumerate(images_data):
                cursor.execute("INSERT INTO ban_van_hinh_anh (ban_van_id, file_name, mo_ta, thu_tu) VALUES (?, ?, ?, ?)",
                               (bv_id, img.get('file_name', ''), img.get('mo_ta', ''), idx))

        conn.commit()
        conn.close()
        return bv_id

    def update_ban_van(self, bv: BanVanPhapLy, images_data=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """
            UPDATE ban_van_phap_ly
            SET danh_muc_id=?, tieu_de=?, so_hieu=?, ngay_ban_hanh=?, co_quan_ban_hanh=?, noi_dung=?, ghi_chu=?, is_quan_trong=?, ngay_cap_nhat=CURRENT_TIMESTAMP
            WHERE id=?
        """
        values = (bv.danh_muc_id, bv.tieu_de, bv.so_hieu, bv.ngay_ban_hanh, bv.co_quan_ban_hanh, bv.noi_dung, bv.ghi_chu, bv.is_quan_trong, bv.id)
        cursor.execute(query, values)

        if images_data is not None:
            cursor.execute("DELETE FROM ban_van_hinh_anh WHERE ban_van_id=?", (bv.id,))
            for idx, img in enumerate(images_data):
                cursor.execute("INSERT INTO ban_van_hinh_anh (ban_van_id, file_name, mo_ta, thu_tu) VALUES (?, ?, ?, ?)",
                               (bv.id, img.get('file_name', ''), img.get('mo_ta', ''), idx))

        conn.commit()
        conn.close()

    def delete_ban_van(self, bv_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT file_name FROM ban_van_hinh_anh WHERE ban_van_id=?", (bv_id,))
        files = [row['file_name'] for row in cursor.fetchall()]
        cursor.execute("DELETE FROM ban_van_hinh_anh WHERE ban_van_id=?", (bv_id,))
        cursor.execute("DELETE FROM ban_van_phap_ly WHERE id=?", (bv_id,))
        conn.commit()
        conn.close()
        return files


class SQLiteLichSuRepository:
    def __init__(self, db_path=None):
        if db_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base_dir, "danvien.db")
        self.db_path = db_path
        self._init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=5.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lich_su_dan_vien (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tieu_de TEXT NOT NULL,
                noi_dung TEXT NOT NULL,
                ngay_su_kien DATE DEFAULT '',
                ngay_tao DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lich_su_hinh_anh (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lich_su_id INTEGER NOT NULL,
                hinh_anh_base64 TEXT NOT NULL,
                thu_tu INTEGER DEFAULT 0,
                FOREIGN KEY (lich_su_id) REFERENCES lich_su_dan_vien(id) ON DELETE CASCADE
            )
        """)
        conn.commit()
        conn.close()

    def get_all(self, search_term=""):
        conn = self.get_connection()
        cursor = conn.cursor()
        if search_term:
            query = "SELECT * FROM lich_su_dan_vien WHERE tieu_de LIKE ? OR noi_dung LIKE ? ORDER BY ngay_su_kien DESC, id DESC"
            p = f"%{search_term}%"
            cursor.execute(query, (p, p))
        else:
            cursor.execute("SELECT * FROM lich_su_dan_vien ORDER BY ngay_su_kien DESC, id DESC")
        rows = cursor.fetchall()
        results = []
        for r in rows:
            item = dict(r)
            cursor.execute("SELECT * FROM lich_su_hinh_anh WHERE lich_su_id=? ORDER BY thu_tu ASC, id ASC", (item['id'],))
            img_rows = cursor.fetchall()
            item['hinh_anh_list'] = [dict(img) for img in img_rows]
            results.append(item)
        conn.close()
        return results

    def add(self, data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO lich_su_dan_vien (tieu_de, noi_dung, ngay_su_kien) VALUES (?, ?, ?)",
            (data.get('tieu_de', ''), data.get('noi_dung', ''), data.get('ngay_su_kien', ''))
        )
        lich_su_id = cursor.lastrowid
        images = data.get('hinh_anh_list', [])
        for idx, img in enumerate(images):
            base64_str = img if isinstance(img, str) else img.get('hinh_anh_base64', '')
            cursor.execute(
                "INSERT INTO lich_su_hinh_anh (lich_su_id, hinh_anh_base64, thu_tu) VALUES (?, ?, ?)",
                (lich_su_id, base64_str, idx)
            )
        conn.commit()
        conn.close()
        return lich_su_id

    def update(self, data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE lich_su_dan_vien SET tieu_de=?, noi_dung=?, ngay_su_kien=? WHERE id=?",
            (data.get('tieu_de', ''), data.get('noi_dung', ''), data.get('ngay_su_kien', ''), data.get('id'))
        )
        lich_su_id = data.get('id')
        if 'hinh_anh_list' in data:
            cursor.execute("DELETE FROM lich_su_hinh_anh WHERE lich_su_id=?", (lich_su_id,))
            for idx, img in enumerate(data['hinh_anh_list']):
                base64_str = img if isinstance(img, str) else img.get('hinh_anh_base64', '')
                cursor.execute(
                    "INSERT INTO lich_su_hinh_anh (lich_su_id, hinh_anh_base64, thu_tu) VALUES (?, ?, ?)",
                    (lich_su_id, base64_str, idx)
                )
        conn.commit()
        conn.close()

    def delete(self, item_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM lich_su_hinh_anh WHERE lich_su_id=?", (item_id,))
        cursor.execute("DELETE FROM lich_su_dan_vien WHERE id=?", (item_id,))
        conn.commit()
        conn.close()


class SQLiteTriAnRepository:
    def __init__(self, db_path=None):
        if db_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base_dir, "danvien.db")
        self.db_path = db_path
        self._init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=5.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tri_an_coi_nguon (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chuc_vi TEXT NOT NULL,
                ten_thanh_ho_ten TEXT NOT NULL,
                nhiem_ky TEXT DEFAULT '',
                tieu_su_mo_ta TEXT DEFAULT '',
                hinh_anh_base64 TEXT DEFAULT '',
                thu_tu INTEGER DEFAULT 0
            )
        """)
        conn.commit()
        conn.close()

    def get_all(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tri_an_coi_nguon ORDER BY thu_tu ASC, id ASC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def add(self, data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO tri_an_coi_nguon (chuc_vi, ten_thanh_ho_ten, nhiem_ky, tieu_su_mo_ta, hinh_anh_base64, thu_tu)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (data.get('chuc_vi', ''), data.get('ten_thanh_ho_ten', ''), data.get('nhiem_ky', ''),
             data.get('tieu_su_mo_ta', ''), data.get('hinh_anh_base64', ''), data.get('thu_tu', 0))
        )
        conn.commit()
        last_id = cursor.lastrowid
        conn.close()
        return last_id

    def update(self, data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE tri_an_coi_nguon 
               SET chuc_vi=?, ten_thanh_ho_ten=?, nhiem_ky=?, tieu_su_mo_ta=?, hinh_anh_base64=?, thu_tu=?
               WHERE id=?""",
            (data.get('chuc_vi', ''), data.get('ten_thanh_ho_ten', ''), data.get('nhiem_ky', ''),
             data.get('tieu_su_mo_ta', ''), data.get('hinh_anh_base64', ''), data.get('thu_tu', 0), data.get('id'))
        )
        conn.commit()
        conn.close()

    def delete(self, item_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tri_an_coi_nguon WHERE id=?", (item_id,))
        conn.commit()
        conn.close()


