class DanhMucVanBan:
    def __init__(self, id=None, ten_danh_muc="", mo_ta="", thu_tu=0, ngay_tao=None, count_ban_van=0):
        self.id = id
        self.ten_danh_muc = ten_danh_muc
        self.mo_ta = mo_ta
        self.thu_tu = thu_tu
        self.ngay_tao = ngay_tao
        self.count_ban_van = count_ban_van

    def to_dict(self):
        return {
            "id": self.id,
            "ten_danh_muc": self.ten_danh_muc,
            "mo_ta": self.mo_ta,
            "thu_tu": self.thu_tu,
            "ngay_tao": self.ngay_tao,
            "count_ban_van": self.count_ban_van
        }


class HinhAnhBanVan:
    def __init__(self, id=None, ban_van_id=None, file_name="", mo_ta="", thu_tu=0, hinh_anh_base64=""):
        self.id = id
        self.ban_van_id = ban_van_id
        self.file_name = file_name
        self.mo_ta = mo_ta
        self.thu_tu = thu_tu
        self.hinh_anh_base64 = hinh_anh_base64

    def to_dict(self):
        return {
            "id": self.id,
            "ban_van_id": self.ban_van_id,
            "file_name": self.file_name,
            "mo_ta": self.mo_ta,
            "thu_tu": self.thu_tu,
            "hinh_anh_base64": self.hinh_anh_base64
        }


class BanVanPhapLy:
    def __init__(self, id=None, danh_muc_id=None, tieu_de="", so_hieu="", ngay_ban_hanh=None,
                 co_quan_ban_hanh="", noi_dung="", ghi_chu="", is_quan_trong=1,
                 ngay_tao=None, ngay_cap_nhat=None, hinh_anh_list=None, ten_danh_muc=""):
        self.id = id
        self.danh_muc_id = danh_muc_id
        self.tieu_de = tieu_de
        self.so_hieu = so_hieu
        self.ngay_ban_hanh = ngay_ban_hanh
        self.co_quan_ban_hanh = co_quan_ban_hanh
        self.noi_dung = noi_dung
        self.ghi_chu = ghi_chu
        self.is_quan_trong = is_quan_trong
        self.ngay_tao = ngay_tao
        self.ngay_cap_nhat = ngay_cap_nhat
        self.hinh_anh_list = hinh_anh_list if hinh_anh_list is not None else []
        self.ten_danh_muc = ten_danh_muc

    def to_dict(self):
        return {
            "id": self.id,
            "danh_muc_id": self.danh_muc_id,
            "ten_danh_muc": self.ten_danh_muc,
            "tieu_de": self.tieu_de,
            "so_hieu": self.so_hieu,
            "ngay_ban_hanh": self.ngay_ban_hanh,
            "co_quan_ban_hanh": self.co_quan_ban_hanh,
            "noi_dung": self.noi_dung,
            "ghi_chu": self.ghi_chu,
            "is_quan_trong": self.is_quan_trong,
            "ngay_tao": self.ngay_tao,
            "ngay_cap_nhat": self.ngay_cap_nhat,
            "hinh_anh_list": [img.to_dict() if hasattr(img, 'to_dict') else img for img in self.hinh_anh_list]
        }
