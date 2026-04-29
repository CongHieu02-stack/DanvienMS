class NhanSu:
    def __init__(self, id=None, ten_thanh="", ho="", ten="", ngay_sinh=None, ngay_thinh_sinh=None,
                 khan_tam=None, khan_tron=None, chuc_vu="", hinh_anh="default.png",
                 ngay_cap_nhat_anh=None, note=""):
        self.id = id
        self.ten_thanh = ten_thanh
        self.ho = ho
        self.ten = ten
        self.ngay_sinh = ngay_sinh
        self.ngay_thinh_sinh = ngay_thinh_sinh
        self.khan_tam = khan_tam
        self.khan_tron = khan_tron
        self.chuc_vu = chuc_vu
        self.hinh_anh = hinh_anh
        self.ngay_cap_nhat_anh = ngay_cap_nhat_anh
        self.note = note