import os
import sys
from datetime import datetime

def get_resource_path(relative_path):
    """ Lấy đường dẫn tuyệt đối đến tài nguyên, hỗ trợ cả khi chạy script và file exe """
    try:
        # PyInstaller tạo ra một thư mục tạm và lưu đường dẫn vào _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def ensure_dir(directory):
    """ Kiểm tra thư mục có tồn tại không, nếu không thì tạo mới """
    if not os.path.exists(directory):
        os.makedirs(directory)

def format_date_to_db(date_str):
    """ Chuyển từ DD-MM-YYYY hoặc DD/MM/YYYY sang YYYY-MM-DD để lưu SQLite """
    if not date_str: return None
    try:
        # Thử format DD-MM-YYYY trước
        dt = datetime.strptime(date_str, "%d-%m-%Y")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        try:
            # Thử format DD/MM/YYYY
            dt = datetime.strptime(date_str, "%d/%m/%Y")
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            # Có thể đã ở format YYYY-MM-DD (từ SQLite)
            try:
                dt = datetime.strptime(date_str, "%Y-%m-%d")
                return date_str
            except ValueError:
                return None

def format_date_from_db(date_obj):
    """ Chuyển từ date object hoặc string sang chuỗi hiển thị DD-MM-YYYY """
    if date_obj:
        if isinstance(date_obj, str):
            # SQLite trả về string (YYYY-MM-DD)
            try:
                dt = datetime.strptime(date_obj, "%Y-%m-%d")
                return dt.strftime("%d-%m-%Y")
            except ValueError:
                return date_obj
        else:
            # MySQL trả về date object
            return date_obj.strftime("%d-%m-%Y")
    return None