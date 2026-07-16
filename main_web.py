"""
Hệ thống Quản lý Nhân sự Đan Viện An Phước
Desktop App with Web Frontend (Eel + Vue 3)
"""
import sys
import os

# Đảm bảo app nhận diện được các module trong thư mục con
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import eel
import api

def bootstrap():
    try:
        print("Starting system...")

        # Khởi tạo Eel với thư mục web chứa frontend
        print("Loading web folder...")
        _project_dir = os.path.dirname(os.path.abspath(__file__))
        eel.init(os.path.join(_project_dir, 'web'))
        print("Web folder loaded!")

        # Mở cửa sổ app như desktop app
        print("Starting desktop app window...")
        eel.start(
            'index.html',
            mode='chrome-app',  # Mode chạy như desktop app (Chrome App Window)
            size=(1400, 900),
            position=(100, 50),
            port=0,             # Random port để tránh xung đột
            host='localhost',
            block=True,
            close_callback=lambda: print("App closed")
        )

    except Exception as e:
        print(f"Error starting: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    bootstrap()
