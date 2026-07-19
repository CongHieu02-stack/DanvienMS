"""
API Bridge - Expose Python UseCase to JavaScript via Eel
Chạy cục bộ hoàn toàn với SQLite (không cần MySQL/Internet)
"""
import eel
import os
import base64
import gevent
from repositories.sqlite_repository import (
    SQLiteNhanSuRepository, SQLiteBanVanRepository,
    SQLiteLichSuRepository, SQLiteTriAnRepository
)
from usecases.nhan_su_usecase import NhanSuUseCase
from usecases.ban_van_usecase import BanVanUseCase
from entities.nhan_su import NhanSu
from utils import format_date_from_db, format_date_to_db
from config import DB_PATH, IMAGES_DIR, DOCUMENTS_DIR

# Khởi tạo Repository (SQLite offline) và UseCase
repo = SQLiteNhanSuRepository(DB_PATH)
usecase = NhanSuUseCase(repo)

bv_repo = SQLiteBanVanRepository(DB_PATH)
bv_usecase = BanVanUseCase(bv_repo)

ls_repo = SQLiteLichSuRepository(DB_PATH)
ta_repo = SQLiteTriAnRepository(DB_PATH)


@eel.expose
def ping():
    """Heartbeat: Frontend gọi định kỳ để kiểm tra kết nối WebSocket còn sống"""
    return "pong"


@eel.expose
def get_nhan_su_list(search=""):
    """
    Lấy danh sách nhân sự từ UseCase
    Returns: List[dict] - dữ liệu JSON cho Vue
    """
    try:
        search = search.strip() if search else ""
        data = usecase.get_list(search)
        
        result = []
        for ns in data:
            # Chuyển ảnh lưu cục bộ thành Base64 để hiển thị offline
            img_base64 = ""
            if ns.hinh_anh and ns.hinh_anh != "default.png":
                img_path = os.path.join(IMAGES_DIR, ns.hinh_anh)
                if os.path.exists(img_path):
                    try:
                        with open(img_path, "rb") as f:
                            encoded = base64.b64encode(f.read()).decode('utf-8')
                            ext = os.path.splitext(ns.hinh_anh)[1].lower()
                            mime = "image/png" if ext == ".png" else "image/jpeg"
                            img_base64 = f"data:{mime};base64,{encoded}"
                    except Exception as e:
                        print(f"Lỗi đọc file ảnh {ns.hinh_anh}: {e}")

            result.append({
                "id": ns.id,
                "ten_thanh": ns.ten_thanh,
                "ho": ns.ho,
                "ten": ns.ten,
                "chuc_vu": ns.chuc_vu,
                "ngay_sinh": format_date_from_db(ns.ngay_sinh),
                "ngay_thinh_sinh": format_date_from_db(ns.ngay_thinh_sinh),
                "ngay_tap_sinh": format_date_from_db(ns.ngay_tap_sinh),
                "ngay_khan_tam": format_date_from_db(ns.ngay_khan_tam),
                "ngay_khan_trong": format_date_from_db(ns.ngay_khan_trong),
                "ngay_chuc_nam": format_date_from_db(ns.ngay_chuc_nam),
                "ngay_pho_te": format_date_from_db(ns.ngay_pho_te),
                "ngay_linh_muc": format_date_from_db(ns.ngay_linh_muc),
                "khan_tam": format_date_from_db(ns.ngay_khan_tam),
                "khan_tron": format_date_from_db(ns.ngay_khan_trong),
                "is_da_mat": getattr(ns, 'is_da_mat', 0),
                "ngay_qua_doi": format_date_from_db(getattr(ns, 'ngay_qua_doi', '')),
                "ghi_chu_qua_doi": getattr(ns, 'ghi_chu_qua_doi', ''),
                "hinh_anh": ns.hinh_anh,
                "hinh_anh_base64": img_base64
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
            ngay_tap_sinh=format_date_to_db(data.get("ngay_tap_sinh")),
            ngay_khan_tam=format_date_to_db(data.get("ngay_khan_tam")),
            ngay_khan_trong=format_date_to_db(data.get("ngay_khan_trong")),
            ngay_chuc_nam=format_date_to_db(data.get("ngay_chuc_nam")),
            ngay_pho_te=format_date_to_db(data.get("ngay_pho_te")),
            ngay_linh_muc=format_date_to_db(data.get("ngay_linh_muc")),
            khan_tam=format_date_to_db(data.get("ngay_khan_tam") or data.get("khan_tam")),
            khan_tron=format_date_to_db(data.get("ngay_khan_trong") or data.get("khan_tron")),
            chuc_vu=data.get("chuc_vu", ""),
            is_da_mat=1 if data.get("is_da_mat") else 0,
            ngay_qua_doi=format_date_to_db(data.get("ngay_qua_doi")),
            ghi_chu_qua_doi=data.get("ghi_chu_qua_doi", "")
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
        ns.ngay_thinh_sinh = format_date_to_db(data.get("ngay_thinh_sinh"))
        ns.ngay_tap_sinh = format_date_to_db(data.get("ngay_tap_sinh"))
        ns.ngay_khan_tam = format_date_to_db(data.get("ngay_khan_tam"))
        ns.ngay_khan_trong = format_date_to_db(data.get("ngay_khan_trong"))
        ns.ngay_chuc_nam = format_date_to_db(data.get("ngay_chuc_nam"))
        ns.ngay_pho_te = format_date_to_db(data.get("ngay_pho_te"))
        ns.ngay_linh_muc = format_date_to_db(data.get("ngay_linh_muc"))
        ns.is_da_mat = 1 if data.get("is_da_mat") else 0
        ns.ngay_qua_doi = format_date_to_db(data.get("ngay_qua_doi"))
        ns.ghi_chu_qua_doi = data.get("ghi_chu_qua_doi", "")
        
        # Legacy mappings
        ns.khan_tam = ns.ngay_khan_tam
        ns.khan_tron = ns.ngay_khan_trong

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
    Lưu ảnh base64 từ frontend vào thư mục temp
    Returns: đường dẫn file tạm
    """
    try:
        import tempfile

        # Decode base64
        img_data = base64.b64decode(base64_data.split(',')[1] if ',' in base64_data else base64_data)

        # Lưu vào temp file
        temp_path = os.path.join(tempfile.gettempdir(), filename)
        with open(temp_path, 'wb') as f:
            f.write(img_data)

        return {"success": True, "path": temp_path}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def save_doc_image_base64(base64_data, filename):
    """
    Lưu trực tiếp ảnh bản văn pháp lý vào DOCUMENTS_DIR
    """
    try:
        img_data = base64.b64decode(base64_data.split(',')[1] if ',' in base64_data else base64_data)
        file_path = os.path.join(DOCUMENTS_DIR, filename)
        with open(file_path, 'wb') as f:
            f.write(img_data)
        return {"success": True, "file_name": filename}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==================== DANH MỤC & BẢN VĂN PHÁP LÝ ====================

@eel.expose
def get_danh_muc_van_ban_list():
    try:
        data = bv_usecase.get_danh_muc_list()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def add_danh_muc_van_ban(data):
    try:
        result_box = [None]
        error_box = [None]

        def _run():
            try:
                result_box[0] = bv_usecase.add_danh_muc(data)
            except Exception as ex:
                error_box[0] = ex

        g = gevent.spawn(_run)
        g.join(timeout=10)

        if error_box[0] is not None:
            return {"success": False, "error": str(error_box[0])}
        if result_box[0] is None:
            return {"success": False, "error": "Thời gian xử lý quá hạn, vui lòng thử lại"}
        return {"success": True, "id": result_box[0], "message": "Đã thêm thư mục mới thành công!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def update_danh_muc_van_ban(dm_id, data):
    try:
        result_box = [False]
        error_box = [None]

        def _run():
            try:
                bv_usecase.update_danh_muc(dm_id, data)
                result_box[0] = True
            except Exception as ex:
                error_box[0] = ex

        g = gevent.spawn(_run)
        g.join(timeout=10)

        if error_box[0] is not None:
            return {"success": False, "error": str(error_box[0])}
        if not result_box[0]:
            return {"success": False, "error": "Thời gian xử lý quá hạn, vui lòng thử lại"}
        return {"success": True, "message": "Đã cập nhật thư mục thành công!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def delete_danh_muc_van_ban(dm_id):
    try:
        bv_usecase.delete_danh_muc(dm_id)
        return {"success": True, "message": "Đã xóa thư mục và các văn bản liên quan!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def get_ban_van_phap_ly_list(danh_muc_id=None, search=""):
    try:
        data = bv_usecase.get_ban_van_list(danh_muc_id, search)
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def get_ban_van_phap_ly_detail(bv_id):
    try:
        detail = bv_usecase.get_ban_van_detail(bv_id)
        return {"success": True, "data": detail}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def add_ban_van_phap_ly(data):
    try:
        new_id = bv_usecase.add_ban_van(data)
        return {"success": True, "id": new_id, "message": "Đã thêm bản văn pháp lý mới!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def update_ban_van_phap_ly(bv_id, data):
    try:
        bv_usecase.update_ban_van(bv_id, data)
        return {"success": True, "message": "Đã cập nhật bản văn pháp lý!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def delete_ban_van_phap_ly(bv_id):
    try:
        bv_usecase.delete_ban_van(bv_id)
        return {"success": True, "message": "Đã xóa bản văn pháp lý!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==================== LỊCH SỬ ĐAN VIỆN ====================

@eel.expose
def get_lich_su_list(search=""):
    try:
        data = ls_repo.get_all(search)
        for item in data:
            item['ngay_su_kien_fmt'] = format_date_from_db(item.get('ngay_su_kien'))
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def add_lich_su(data):
    try:
        if 'ngay_su_kien' in data:
            data['ngay_su_kien'] = format_date_to_db(data['ngay_su_kien'])
        new_id = ls_repo.add(data)
        return {"success": True, "id": new_id, "message": "Đã thêm bài viết lịch sử thành công!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def update_lich_su(ls_id, data):
    try:
        data['id'] = ls_id
        if 'ngay_su_kien' in data:
            data['ngay_su_kien'] = format_date_to_db(data['ngay_su_kien'])
        ls_repo.update(data)
        return {"success": True, "message": "Đã cập nhật bài viết lịch sử!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def delete_lich_su(ls_id):
    try:
        ls_repo.delete(ls_id)
        return {"success": True, "message": "Đã xóa bài viết lịch sử!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==================== TRI ÂN CỘI NGUỒN ====================

@eel.expose
def get_tri_an_list():
    try:
        data = ta_repo.get_all()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def add_tri_an(data):
    try:
        new_id = ta_repo.add(data)
        return {"success": True, "id": new_id, "message": "Đã thêm Bề trên tri ân thành công!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def update_tri_an(ta_id, data):
    try:
        data['id'] = ta_id
        ta_repo.update(data)
        return {"success": True, "message": "Đã cập nhật thông tin Bề trên!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@eel.expose
def delete_tri_an(ta_id):
    try:
        ta_repo.delete(ta_id)
        return {"success": True, "message": "Đã xóa thông tin Bề trên!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


