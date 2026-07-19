import os
import sys

def get_app_dir():
    """Lấy thư mục gốc của app (hỗ trợ cả dev và PyInstaller)"""
    if getattr(sys, 'frozen', False):
        # Đang chạy từ file .exe (PyInstaller)
        return os.path.dirname(sys.executable)
    else:
        # Đang chạy từ script Python
        return os.path.dirname(os.path.abspath(__file__))

# Thư mục chứa dữ liệu người dùng (SQLite, Ảnh chân dung, Ảnh văn bản pháp lý) persistent
DATA_DIR = os.path.join(get_app_dir(), "data")
IMAGES_DIR = os.path.join(DATA_DIR, "images")
DOCUMENTS_DIR = os.path.join(DATA_DIR, "documents")

# Tạo các thư mục dữ liệu nếu chưa tồn tại
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(DOCUMENTS_DIR, exist_ok=True)

# Database SQLite - chạy offline hoàn toàn
DB_PATH = os.path.join(DATA_DIR, "danvien.db")

CHUC_VU_LIST = ["Linh mục", "Đan sĩ", "Viện phó", "Viện phụ", "Thỉnh sinh", "Tập sinh"]

COLORS = {
    "primary": "#203354",      # Navy chủ đạo (sáng hơn để tránh nhầm với màu đen)
    "secondary": "#2d4673",    # Navy trung bình (hover/phụ)
    "accent": "#23395d",       # Navy sáng
    "danger": "#ef4444"        # Màu đỏ cảnh báo/xóa
}

# App Info
APP_NAME = "An Phước MS"
APP_VERSION = "2.0.0"