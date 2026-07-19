"""
Hệ thống Quản lý Nhân sự Đan Viện An Phước
Desktop App with Web Frontend (Eel + Vue 3)
"""
import sys
import os
import io

# Đảm bảo UTF-8 encoding và tránh crash NoneType stdout trong PyInstaller noconsole
os.environ["PYTHONUTF8"] = "1"
if sys.stdout is None or not hasattr(sys.stdout, 'write'):
    sys.stdout = io.StringIO()
else:
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

if sys.stderr is None or not hasattr(sys.stderr, 'write'):
    sys.stderr = io.StringIO()
else:
    try:
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

import eel
import geventwebsocket.websocket

# =============================================================================
# PATCH TOÀN DIỆN GEVENTWEBSOCKET — Fix lỗi "Could not decode a text frame as
# UTF-8" và "WebSocket CLOSING" khi dùng tiếng Việt trên Windows Python 3
# =============================================================================

# 1. Bypass Utf8Validator — tránh reject byte sequence UTF-8 hợp lệ của Python
def _safe_validate_utf8(self, payload):
    """Không bao giờ raise UnicodeError vì UTF-8 — giữ kết nối ổn định."""
    self.utf8validate_last = (True, True, 0, 0)

geventwebsocket.websocket.WebSocket.validate_utf8 = _safe_validate_utf8

# 2. Decode bytes an toàn — không bao giờ đóng socket vì UnicodeDecodeError
def _safe_decode_bytes(self, bytestring):
    if not bytestring:
        return ''
    if isinstance(bytestring, str):
        return bytestring
    try:
        return bytestring.decode('utf-8')
    except UnicodeDecodeError:
        return bytestring.decode('utf-8', errors='replace')
    except Exception:
        return str(bytestring)

geventwebsocket.websocket.WebSocket._decode_bytes = _safe_decode_bytes

# 3. receive() — bắt UnicodeError mà không đóng kết nối
_original_receive = geventwebsocket.websocket.WebSocket.receive

def _safe_receive(self):
    try:
        return _original_receive(self)
    except UnicodeError:
        # Thay vì đóng socket, bỏ qua frame lỗi và đọc frame kế tiếp
        return None
    except Exception:
        return None

geventwebsocket.websocket.WebSocket.receive = _safe_receive
# =============================================================================

# Đảm bảo app nhận diện được các module trong thư mục con
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import API bridge - expose Python functions to JavaScript
import api

# =============================================================================
# BẢO VỆ CONCURRENT WRITE — tránh interleaved frames gây lỗi UTF-8 ở client
# =============================================================================
from gevent.lock import Semaphore
_ws_locks = {}
_original_repeated_send = eel._repeated_send

def _safe_repeated_send(ws, msg):
    if ws not in _ws_locks:
        _ws_locks[ws] = Semaphore()
    with _ws_locks[ws]:
        _original_repeated_send(ws, msg)

eel._repeated_send = _safe_repeated_send
# ==============================================================================

import subprocess

def cleanup_zombie_processes():
    """Tự động dọn dẹp các tiến trình AnPhuocMS.exe hoặc python/pythonw chạy main.py bị treo trước khi chạy ứng dụng"""
    try:
        current_pid = os.getpid()
        
        # 1. Kill all other AnPhuocMS.exe processes
        subprocess.run(
            f'taskkill /f /fi "PID ne {current_pid}" /im AnPhuocMS.exe',
            shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        
        # 2. Kill all other python/pythonw processes running main.py in this project directory
        # Chúng ta dùng PowerShell để tìm và diệt chính xác các tiến trình python/pythonw chạy dự án này mà không phải PID hiện tại
        cmd = (
            f'powershell -Command "'
            f'Get-CimInstance Win32_Process -Filter \\"Name=\'python.exe\' or Name=\'pythonw.exe\'\\" | '
            f'Where-Object {{ $_.CommandLine -like \'*danvien_management*main.py*\' -and $_.ProcessId -ne {current_pid} }} | '
            f'ForEach-Object {{ Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }}'
            f'"'
        )
        subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

def bootstrap():
    try:
        cleanup_zombie_processes()
        # Khởi tạo Eel với thư mục web chứa frontend
        eel.init('web')

        # Check command line arguments
        port = 8689
        for arg in sys.argv:
            if arg.startswith('--port='):
                port = int(arg.split('=')[1])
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
            close_callback=lambda page, sockets: None,
            cmdline_args=['--start-maximized']
        )
    except Exception as e:
        print(f"Lỗi khởi động hệ thống: {e}")
        input("Nhấn Enter để thoát...")


if __name__ == "__main__":
    bootstrap()