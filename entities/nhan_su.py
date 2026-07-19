class NhanSu:
    def __init__(self, id=None, ten_thanh="", ho="", ten="", ngay_sinh=None, ngay_thinh_sinh=None,
                 khan_tam=None, khan_tron=None, chuc_vu="", hinh_anh="default.png",
                 ngay_cap_nhat_anh=None, note="", ngay_tap_sinh=None, ngay_khan_tam=None,
                 ngay_khan_trong=None, ngay_chuc_nam=None, ngay_pho_te=None, ngay_linh_muc=None,
                 is_da_mat=0, ngay_qua_doi=None, ghi_chu_qua_doi="", **kwargs):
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
        
        # New progress fields
        self.ngay_tap_sinh = ngay_tap_sinh
        self.ngay_khan_tam = ngay_khan_tam if ngay_khan_tam is not None else khan_tam
        self.ngay_khan_trong = ngay_khan_trong if ngay_khan_trong is not None else khan_tron
        self.ngay_chuc_nam = ngay_chuc_nam
        self.ngay_pho_te = ngay_pho_te
        self.ngay_linh_muc = ngay_linh_muc

        # Memorial fields
        self.is_da_mat = int(is_da_mat) if is_da_mat is not None else 0
        self.ngay_qua_doi = ngay_qua_doi
        self.ghi_chu_qua_doi = ghi_chu_qua_doi