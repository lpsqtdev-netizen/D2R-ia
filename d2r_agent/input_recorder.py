import time
import threading
from pynput import keyboard, mouse
from .focus import get_game_window, screen_to_client
from .config import CONFIG

class GameInputRecorder:
    """
    Les hooks clavier/souris sont actifs pendant la session d'apprentissage.
    Les événements ne sont écrits que lorsque la fenêtre/processus D2R est au premier plan.
    Aucun événement hors du jeu n'est conservé.
    """
    def __init__(self, store, session_id):
        self.store = store
        self.session_id = session_id
        self.keyboard_listener = None
        self.mouse_listener = None
        self.last_move_time = 0.0
        self.saved_events = 0
        self._lock = threading.Lock()

    def _save(self, event_type, value=None, sx=None, sy=None):
        info = get_game_window()
        if not info:
            return

        x = y = None
        if sx is not None and sy is not None:
            try:
                x, y = screen_to_client(info["hwnd"], sx, sy)
            except Exception:
                return

        self.store.add_input(
            self.session_id, event_type, value, x, y, info["title"]
        )
        with self._lock:
            self.saved_events += 1

    @staticmethod
    def _key_name(key):
        try:
            return key.char if key.char is not None else str(key).replace("Key.", "")
        except Exception:
            return str(key)

    def start(self):
        self.keyboard_listener = keyboard.Listener(
            on_press=lambda key: self._save("key_down", self._key_name(key)),
            on_release=lambda key: self._save("key_up", self._key_name(key))
        )
        self.mouse_listener = mouse.Listener(
            on_click=self._on_click,
            on_scroll=self._on_scroll,
            on_move=self._on_move
        )
        self.keyboard_listener.start()
        self.mouse_listener.start()

    def _on_click(self, x, y, button, pressed):
        self._save("mouse_down" if pressed else "mouse_up", str(button), x, y)

    def _on_scroll(self, x, y, dx, dy):
        self._save("mouse_scroll", f"{dx},{dy}", x, y)

    def _on_move(self, x, y):
        now = time.monotonic()
        if now - self.last_move_time < CONFIG.mouse_move_sample_seconds:
            return
        self.last_move_time = now
        self._save("mouse_move", None, x, y)

    def stop(self):
        for listener in (self.keyboard_listener, self.mouse_listener):
            if listener:
                listener.stop()
