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


def get_game_window_any():
    """Find a visible D2R top-level window even while the test UI has focus.

    This is for pixel observation only. Input safety continues to use
    get_game_window(), which requires D2R to be the foreground window.
    """
    if sys.platform != "win32":
        return None
    try:
        import win32gui
        import win32process
        import psutil

        matches = []
        def visit(hwnd, _):
            if not win32gui.IsWindowVisible(hwnd) or win32gui.IsIconic(hwnd):
                return
            title = win32gui.GetWindowText(hwnd) or ""
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            try:
                process_name = psutil.Process(pid).name().lower()
            except Exception:
                process_name = ""
            title_ok = any(fragment in title.lower() for fragment in CONFIG.target_title_fragments)
            process_ok = process_name in CONFIG.target_process_names
            if title_ok or process_ok:
                left, top, right, bottom = win32gui.GetWindowRect(hwnd)
                if right > left and bottom > top:
                    matches.append({
                        "hwnd": hwnd, "title": title, "process": process_name,
                        "rect": (left, top, right, bottom),
                    })
        win32gui.EnumWindows(visit, None)
        return matches[0] if matches else None
    except Exception:
        return None
