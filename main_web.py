"""
Hệ thống Quản lý Nhân sự Đan Viện An Phước
Desktop App with Web Frontend (Eel + Vue 3)
"""
import sys
import os

# Đảm bảo app nhận diện được các module trong thư mục con
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import eel

# Import API bridge - expose Python functions to JavaScript
import api


def bootstrap():
    try:
        print("🔧 Đang khởi động hệ thống...")

        # Khởi tạo Eel với thư mục web chứa frontend
        print("📁 Loading web folder...")
        eel.init('web')
        print("✅ Web folder loaded!")

        # Mở cửa sổ app
        print("🚀 Starting browser window...")
        eel.start(
            'index.html',
            mode='chrome-app',  # Mode chạy như desktop app
            size=(1400, 900),
            position=(100, 50),
            port=0,  # Random port
            host='localhost',
            block=True,
            close_callback=lambda: print("👋 App closed")
        )

    except Exception as e:
        print(f"\n❌ Lỗi khởi động: {e}")
        import traceback
        traceback.print_exc()
        input("\nNhấn Enter để thoát...")


if __name__ == "__main__":
    bootstrap()
