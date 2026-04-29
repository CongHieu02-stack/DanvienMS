import shutil, os, uuid
from datetime import datetime
from utils import get_resource_path, ensure_dir


class NhanSuUseCase:
    def __init__(self, repository):
        self.repo = repository
        # Lưu ảnh vào web/assets/images để frontend có thể truy cập qua Eel
        self.img_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "web", "assets", "images")
        ensure_dir(self.img_dir)

    def update_nhan_su(self, nhan_su, temp_img_path):
        # Kiểm tra nếu temp_img_path là một đường dẫn file mới (không phải tên file trong DB)
        if temp_img_path and (os.sep in temp_img_path or "/" in temp_img_path):
            filename = f"{uuid.uuid4()}{os.path.splitext(temp_img_path)[1]}"
            shutil.copy(temp_img_path, os.path.join(self.img_dir, filename))
            nhan_su.hinh_anh = filename
            nhan_su.ngay_cap_nhat_anh = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.repo.update(nhan_su)

    def delete_nhan_su(self, ns_id):
        self.repo.delete(ns_id)

    def add_nhan_su(self, nhan_su, temp_img_path):
        if temp_img_path and os.path.exists(temp_img_path):
            filename = f"{uuid.uuid4()}{os.path.splitext(temp_img_path)[1]}"
            shutil.copy(temp_img_path, os.path.join(self.img_dir, filename))
            nhan_su.hinh_anh = filename
            nhan_su.ngay_cap_nhat_anh = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.repo.add(nhan_su)

    def get_list(self, search=""):
        return self.repo.get_all(search)