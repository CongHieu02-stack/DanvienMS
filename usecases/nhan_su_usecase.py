import shutil
import os
import uuid
from datetime import datetime
from config import IMAGES_DIR


class NhanSuUseCase:
    def __init__(self, repository):
        self.repo = repository
        self.img_dir = IMAGES_DIR

    def update_nhan_su(self, nhan_su, temp_img_path):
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