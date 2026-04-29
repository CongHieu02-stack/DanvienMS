"""
API Bridge - Expose Python UseCase to JavaScript via Eel
"""
import eel
from repositories.mysql_repository import MySQLNhanSuRepository
from usecases.nhan_su_usecase import NhanSuUseCase
from entities.nhan_su import NhanSu
from utils import format_date_from_db, format_date_to_db

# Khởi tạo Repository và UseCase (giữ nguyên logic cũ)
repo = MySQLNhanSuRepository()
usecase = NhanSuUseCase(repo)


@eel.expose
def get_nhan_su_list(search=""):
    """
    Lấy danh sách nhân sự từ UseCase
    Returns: List[dict] - dữ liệu JSON cho Vue
    """
    try:
        search = search.strip() if search else ""
        data = usecase.get_list(search)
        # Convert entity objects sang dict để JSON serialize
        result = []
        for ns in data:
            result.append({
                "id": ns.id,
                "ten_thanh": ns.ten_thanh,
                "ho": ns.ho,
                "ten": ns.ten,
                "chuc_vu": ns.chuc_vu,
                "ngay_sinh": format_date_from_db(ns.ngay_sinh),
                "ngay_thinh_sinh": format_date_from_db(ns.ngay_thinh_sinh),
                "khan_tam": format_date_from_db(ns.khan_tam),
                "khan_tron": format_date_from_db(ns.khan_tron),
                "hinh_anh": ns.hinh_anh
            })
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def add_nhan_su(data):
    """
    Thêm nhân sự mới
    data: dict từ Vue frontend
    """
    try:
        new_ns = NhanSu(
            ten_thanh=data.get("ten_thanh", ""),
            ho=data.get("ho", ""),
            ten=data.get("ten", ""),
            ngay_sinh=format_date_to_db(data.get("ngay_sinh")),
            ngay_thinh_sinh=format_date_to_db(data.get("ngay_thinh_sinh")),
            khan_tam=format_date_to_db(data.get("khan_tam")),
            khan_tron=format_date_to_db(data.get("khan_tron")),
            chuc_vu=data.get("chuc_vu", "")
        )

        # Xử lý ảnh nếu có
        temp_img = data.get("temp_img_path")
        usecase.add_nhan_su(new_ns, temp_img)

        return {"success": True, "message": "Đã thêm nhân sự thành công!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def update_nhan_su(ns_id, data):
    """
    Cập nhật nhân sự
    """
    try:
        # Lấy dữ liệu cũ
        all_data = usecase.get_list()
        ns = next((x for x in all_data if x.id == ns_id), None)
        if not ns:
            return {"success": False, "error": "Không tìm thấy nhân sự"}

        # Cập nhật thông tin
        ns.ten_thanh = data.get("ten_thanh", ns.ten_thanh)
        ns.ho = data.get("ho", ns.ho)
        ns.ten = data.get("ten", ns.ten)
        ns.chuc_vu = data.get("chuc_vu", ns.chuc_vu)
        ns.ngay_sinh = format_date_to_db(data.get("ngay_sinh")) or ns.ngay_sinh
        ns.ngay_thinh_sinh = format_date_to_db(data.get("ngay_thinh_sinh")) or ns.ngay_thinh_sinh
        ns.khan_tam = format_date_to_db(data.get("khan_tam")) or ns.khan_tam
        ns.khan_tron = format_date_to_db(data.get("khan_tron")) or ns.khan_tron

        temp_img = data.get("temp_img_path")
        usecase.update_nhan_su(ns, temp_img)

        return {"success": True, "message": "Đã cập nhật thành công!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def delete_nhan_su(ns_id):
    """
    Xóa nhân sự
    """
    try:
        usecase.delete_nhan_su(ns_id)
        return {"success": True, "message": "Đã xóa nhân sự!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def save_image_base64(base64_data, filename):
    """
    Lưu ảnh base64 từ frontend vào thư mục assets
    Returns: đường dẫn file tạm
    """
    try:
        import base64
        import tempfile
        import os

        # Decode base64
        img_data = base64.b64decode(base64_data.split(',')[1] if ',' in base64_data else base64_data)

        # Lưu vào temp file
        temp_path = os.path.join(tempfile.gettempdir(), filename)
        with open(temp_path, 'wb') as f:
            f.write(img_data)

        return {"success": True, "path": temp_path}
    except Exception as e:
        return {"success": False, "error": str(e)}
