import sys
from .config import CONFIG

def get_game_window():
    """Retourne les informations de la fenêtre uniquement si Diablo II est au premier plan."""
    if sys.platform != "win32":
        return None
    try:
        import win32gui
        import win32process
        import psutil

        hwnd = win32gui.GetForegroundWindow()
        if not hwnd:
            return None

        title = win32gui.GetWindowText(hwnd) or ""
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        try:
            process_name = psutil.Process(pid).name().lower()
        except Exception:
            process_name = ""

        title_ok = any(fragment in title.lower() for fragment in CONFIG.target_title_fragments)
        process_ok = process_name in CONFIG.target_process_names
        if not (title_ok or process_ok):
            return None

        left, top, right, bottom = win32gui.GetWindowRect(hwnd)
        return {
            "hwnd": hwnd,
            "title": title,
            "process": process_name,
            "rect": (left, top, right, bottom),
        }
    except Exception:
        return None

def screen_to_client(hwnd, x, y):
    import win32gui
    return win32gui.ScreenToClient(hwnd, (int(x), int(y)))
