import shutil
import os
import uuid
from datetime import datetime
from config import IMAGES_DIR


class NhanSuUseCase:
    def __init__(self, repository):
        self.repo = repository
        self.img_dir = IMAGES_DIR

    def validate_dates(self, ns):
        # Hàm hỗ trợ parse date về đối tượng date để so sánh
        def to_date(val):
            if not val:
                return None
            if isinstance(val, datetime):
                return val.date()
            if isinstance(val, str):
                val = val.strip()
                if not val:
                    return None
                for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
                    try:
                        return datetime.strptime(val, fmt).date()
                    except ValueError:
                        continue
            try:
                if hasattr(val, "date"):
                    return val.date()
                return val
            except Exception:
                return val

        dates = {
            "ngay_sinh": to_date(ns.ngay_sinh),
            "ngay_vao_dong": to_date(getattr(ns, "ngay_vao_dong", None)),
            "ngay_thinh_sinh": to_date(ns.ngay_thinh_sinh),
            "ngay_tap_sinh": to_date(ns.ngay_tap_sinh),
            "ngay_khan_tam": to_date(ns.ngay_khan_tam),
            "ngay_khan_trong": to_date(ns.ngay_khan_trong),
            "ngay_chuc_nam": to_date(ns.ngay_chuc_nam),
            "ngay_pho_te": to_date(ns.ngay_pho_te),
            "ngay_linh_muc": to_date(ns.ngay_linh_muc)
        }

        # Định nghĩa thứ tự tuyến tính
        sequence = [
            ("ngay_sinh", "Ngày sinh"),
            ("ngay_vao_dong", "Ngày vào dòng"),
            ("ngay_thinh_sinh", "Ngày thỉnh sinh"),
            ("ngay_tap_sinh", "Ngày tập sinh"),
            ("ngay_khan_tam", "Ngày khấn tạm"),
            ("ngay_khan_trong", "Ngày khấn trọng"),
            ("ngay_chuc_nam", "Ngày chức năm"),
            ("ngay_pho_te", "Ngày phó tế"),
            ("ngay_linh_muc", "Ngày linh mục")
        ]

        # Lọc ra các mốc thời gian có dữ liệu
        active_dates = [(key, label, dates[key]) for key, label in sequence if dates[key] is not None]

        for i in range(len(active_dates) - 1):
            key_curr, label_curr, val_curr = active_dates[i]
            key_next, label_next, val_next = active_dates[i+1]
            if val_curr >= val_next:
                raise Exception(f"Lỗi trật tự thời gian: {label_curr} ({val_curr.strftime('%d-%m-%Y')}) phải xảy ra trước {label_next} ({val_next.strftime('%d-%m-%Y')}).")

    def update_nhan_su(self, nhan_su, temp_img_path):
        # Validate dates logic
        self.validate_dates(nhan_su)

        # Kiểm tra nếu temp_img_path là một đường dẫn file mới (không phải tên file trong DB)
        if temp_img_path and (os.sep in temp_img_path or "/" in temp_img_path) and os.path.exists(temp_img_path):
            # Xóa ảnh cũ nếu có
            if nhan_su.hinh_anh and nhan_su.hinh_anh != "default.png":
                old_path = os.path.join(self.img_dir, nhan_su.hinh_anh)
                if os.path.exists(old_path):
                    try:
                        os.remove(old_path)
                    except Exception as e:
                        print(f"Không thể xóa ảnh cũ: {e}")

            # Lưu ảnh mới
            filename = f"{uuid.uuid4()}{os.path.splitext(temp_img_path)[1]}"
            shutil.copy(temp_img_path, os.path.join(self.img_dir, filename))
            nhan_su.hinh_anh = filename
            nhan_su.ngay_cap_nhat_anh = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.repo.update(nhan_su)

    def delete_nhan_su(self, ns_id):
        # Lấy thông tin nhân sự để xóa ảnh chân dung
        all_data = self.repo.get_all()
        ns = next((x for x in all_data if x.id == ns_id), None)
        if ns and ns.hinh_anh and ns.hinh_anh != "default.png":
            img_path = os.path.join(self.img_dir, ns.hinh_anh)
            if os.path.exists(img_path):
                try:
                    os.remove(img_path)
                except Exception as e:
                    print(f"Không thể xóa ảnh chân dung: {e}")

        self.repo.delete(ns_id)

    def add_nhan_su(self, nhan_su, temp_img_path):
        # Validate dates logic
        self.validate_dates(nhan_su)

        if temp_img_path and os.path.exists(temp_img_path):
            filename = f"{uuid.uuid4()}{os.path.splitext(temp_img_path)[1]}"
            shutil.copy(temp_img_path, os.path.join(self.img_dir, filename))
            nhan_su.hinh_anh = filename
            nhan_su.ngay_cap_nhat_anh = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        else:
            nhan_su.hinh_anh = "default.png"
        self.repo.add(nhan_su)

    def get_list(self, search=""):
        return self.repo.get_all(search)