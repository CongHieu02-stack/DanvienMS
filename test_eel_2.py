import sys
import os
import io

os.environ["PYTHONUTF8"] = "1"
if sys.stdout is None or not hasattr(sys.stdout, 'write'):
    sys.stdout = io.StringIO()
else:
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

import eel

eel.init('web')

@eel.expose
def ping():
    return "pong"

@eel.expose
def get_nhan_su_list(search=""):
    return []

@eel.expose
def get_danh_muc_van_ban_list():
    return {"success": True, "data": []}

@eel.expose
def get_ban_van_phap_ly_list(danh_muc_id=None, search=""):
    return {"success": True, "data": []}

eel.start('index.html', mode=None, port=8691, block=True)
