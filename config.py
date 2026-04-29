import os

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Hieu2005!", # Thay bằng pass của bạn
    "database": "danvien",
    "port": 3306
}

CHUC_VU_LIST = ["Linh mục", "Đan sĩ", "Viện phó", "Viện phụ", "Thỉnh sinh", "Tập sinh"]

# Màu sắc chủ đạo (UI Palette)
COLORS = {
    "primary": "#2c3e50",    # Xanh đậm đan viện
    "secondary": "#34495e",
    "accent": "#27ae60",     # Xanh lá cho nút Lưu
    "danger": "#e74c3c",     # Đỏ cho nút Xóa
    "text_light": "#ecf0f1",
    "bg_light": "#f5f6fa"
}