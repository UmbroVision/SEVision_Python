import wx

# 전역 로그 함수 저장용 변수
_log_func = None

def set_log_handler(func):
    global _log_func
    _log_func = func

def log(message, level="INFO"):
    if _log_func:
        # UI 스레드 안전을 위해 wx.CallAfter 사용
        wx.CallAfter(_log_func, message, level)
    else:
        # 로그 패널이 설정되지 않은 경우 콘솔에 출력
        print(f"[{level}] {message}")

VERSION = "1.0.0"
APP_NAME = "SEVision Python"
DEFAULT_ZOOM = 1.0
MAX_ZOOM = 100.0
MIN_ZOOM = 0.01

current_image_path = ""
is_processing = False