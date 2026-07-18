"""
Hệ thống Quản lý Nhân sự Đan Viện An Phước
Desktop App with Web Frontend (Eel + Vue 3)
"""
import sys
import os
import eel

# Đảm bảo app nhận diện được các module trong thư mục con
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import API bridge - expose Python functions to JavaScript
import api


def bootstrap():
    try:
        # Khởi tạo Eel với thư mục web chứa frontend
        eel.init('web')

        # Check command line arguments
        port = 8686
        mode = 'chrome'
        if '--no-browser' in sys.argv:
            mode = False

        # Mở cửa sổ app với PyWebView
        eel.start(
            'index.html',
            mode=mode,
            size=(1400, 900),
            position=(100, 50),
            port=port,
            host='localhost',
            block=True,
            cmdline_args=['--start-maximized']
        )
    except Exception as e:
        print(f"Lỗi khởi động hệ thống: {e}")
        input("Nhấn Enter để thoát...")


if __name__ == "__main__":
    bootstrap()