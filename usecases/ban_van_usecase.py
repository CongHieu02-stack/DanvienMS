import os
import base64
from entities.ban_van import DanhMucVanBan, BanVanPhapLy, HinhAnhBanVan
from config import DOCUMENTS_DIR


class BanVanUseCase:
    def __init__(self, repository):
        self.repo = repository

    def _parse_int(self, val, default=0):
        try:
            if val is None or val == "":
                return default
            return int(val)
        except (ValueError, TypeError):
            return default

    # --- DANH MỤC ---
    def get_danh_muc_list(self):
        return [dm.to_dict() for dm in self.repo.get_all_danh_muc()]

    def add_danh_muc(self, data):
        ten = (data.get("ten_danh_muc") or "").strip()
        if not ten:
            raise ValueError("Tên danh mục không được để trống")
        dm = DanhMucVanBan(
            ten_danh_muc=ten,
            mo_ta=(data.get("mo_ta") or "").strip(),
            thu_tu=self._parse_int(data.get("thu_tu"), 0)
        )
        return self.repo.add_danh_muc(dm)

    def update_danh_muc(self, dm_id, data):
        ten = (data.get("ten_danh_muc") or "").strip()
        if not ten:
            raise ValueError("Tên danh mục không được để trống")
        dm = DanhMucVanBan(
            id=dm_id,
            ten_danh_muc=ten,
            mo_ta=(data.get("mo_ta") or "").strip(),
            thu_tu=self._parse_int(data.get("thu_tu"), 0)
        )
        self.repo.update_danh_muc(dm)

    def delete_danh_muc(self, dm_id):
        files_to_delete = self.repo.delete_danh_muc(dm_id)
        # Xóa các file ảnh đính kèm khỏi đĩa
        for file_name in files_to_delete:
            if file_name:
                path = os.path.join(DOCUMENTS_DIR, file_name)
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except Exception as e:
                        print(f"Lỗi xóa file {path}: {e}")

    # --- BẢN VĂN PHÁP LÝ ---
    def get_ban_van_list(self, danh_muc_id=None, search_term=""):
        ban_van_objs = self.repo.get_all_ban_van(danh_muc_id, search_term)
        # Chỉ trả về dữ liệu danh sách gọn nhẹ (không nạp Base64 khối lượng lớn)
        return [bv.to_dict() for bv in ban_van_objs]

    def get_ban_van_detail(self, bv_id):
        bv = self.repo.get_ban_van_by_id(bv_id)
        if not bv:
            return None
        bv_dict = bv.to_dict()
        for img in bv_dict.get('hinh_anh_list', []):
            file_name = img.get('file_name', '')
            if file_name:
                path = os.path.join(DOCUMENTS_DIR, file_name)
                if os.path.exists(path):
                    try:
                        with open(path, "rb") as f:
                            encoded = base64.b64encode(f.read()).decode('utf-8')
                            ext = os.path.splitext(file_name)[1].lower()
                            mime = "image/png" if ext == ".png" else "image/jpeg"
                            img['hinh_anh_base64'] = f"data:{mime};base64,{encoded}"
                    except Exception as e:
                        print(f"Lỗi đọc file ảnh {file_name}: {e}")
        return bv_dict

    def add_ban_van(self, data):
        tieu_de = data.get("tieu_de", "").strip()
        if not tieu_de:
            raise ValueError("Tiêu đề bản văn không được để trống")

        bv = BanVanPhapLy(
            danh_muc_id=data.get("danh_muc_id"),
            tieu_de=tieu_de,
            so_hieu=data.get("so_hieu", "").strip(),
            ngay_ban_hanh=data.get("ngay_ban_hanh") or None,
            co_quan_ban_hanh=data.get("co_quan_ban_hanh", "").strip(),
            noi_dung=data.get("noi_dung", "").strip(),
            ghi_chu=data.get("ghi_chu", "").strip(),
            is_quan_trong=1 if data.get("is_quan_trong", True) else 0
        )

        # Xử lý danh sách ảnh (nhiều ảnh)
        images_input = data.get("images", [])
        saved_images_data = []

        import time
        for idx, img_item in enumerate(images_input):
            base64_str = img_item.get("base64", "")
            mo_ta = img_item.get("mo_ta", "").strip()
            if base64_str:
                file_name = f"doc_{int(time.time() * 1000)}_{idx}.jpg"
                try:
                    raw_data = base64.b64decode(base64_str.split(',')[1] if ',' in base64_str else base64_str)
                    file_path = os.path.join(DOCUMENTS_DIR, file_name)
                    with open(file_path, "wb") as f:
                        f.write(raw_data)
                    saved_images_data.append({"file_name": file_name, "mo_ta": mo_ta})
                except Exception as e:
                    print(f"Lỗi lưu file ảnh bản văn: {e}")
            elif img_item.get("file_name"):
                saved_images_data.append({"file_name": img_item.get("file_name"), "mo_ta": mo_ta})

        return self.repo.add_ban_van(bv, saved_images_data)

    def update_ban_van(self, bv_id, data):
        tieu_de = data.get("tieu_de", "").strip()
        if not tieu_de:
            raise ValueError("Tiêu đề bản văn không được để trống")

        bv = BanVanPhapLy(
            id=bv_id,
            danh_muc_id=data.get("danh_muc_id"),
            tieu_de=tieu_de,
            so_hieu=data.get("so_hieu", "").strip(),
            ngay_ban_hanh=data.get("ngay_ban_hanh") or None,
            co_quan_ban_hanh=data.get("co_quan_ban_hanh", "").strip(),
            noi_dung=data.get("noi_dung", "").strip(),
            ghi_chu=data.get("ghi_chu", "").strip(),
            is_quan_trong=1 if data.get("is_quan_trong", True) else 0
        )

        images_input = data.get("images")
        saved_images_data = None

        if images_input is not None:
            import time
            saved_images_data = []
            for idx, img_item in enumerate(images_input):
                base64_str = img_item.get("base64", "")
                mo_ta = img_item.get("mo_ta", "").strip()
                if base64_str:
                    file_name = f"doc_{int(time.time() * 1000)}_{idx}.jpg"
                    try:
                        raw_data = base64.b64decode(base64_str.split(',')[1] if ',' in base64_str else base64_str)
                        file_path = os.path.join(DOCUMENTS_DIR, file_name)
                        with open(file_path, "wb") as f:
                            f.write(raw_data)
                        saved_images_data.append({"file_name": file_name, "mo_ta": mo_ta})
                    except Exception as e:
                        print(f"Lỗi lưu file ảnh bản văn: {e}")
                elif img_item.get("file_name"):
                    saved_images_data.append({"file_name": img_item.get("file_name"), "mo_ta": mo_ta})

        self.repo.update_ban_van(bv, saved_images_data)

    def delete_ban_van(self, bv_id):
        files_to_delete = self.repo.delete_ban_van(bv_id)
        for file_name in files_to_delete:
            if file_name:
                path = os.path.join(DOCUMENTS_DIR, file_name)
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except Exception as e:
                        print(f"Lỗi xóa file {path}: {e}")
