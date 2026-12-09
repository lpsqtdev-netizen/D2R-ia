"""MSS screenshot capture, optionally restricted to the foreground game window."""
import numpy as np
from mss import mss


class ScreenObserver:
    def __init__(self, monitor_index=1):
        self.sct = mss()
        if monitor_index < 0 or monitor_index >= len(self.sct.monitors):
            raise ValueError(
                f"Écran {monitor_index} indisponible. "
                f"Écrans détectés : {len(self.sct.monitors)-1}"
            )
        self.monitor = self.sct.monitors[monitor_index]

    def capture(self, rect=None):
        """Return BGR pixels from the selected monitor or desktop rectangle.

        rect is (left, top, right, bottom), as returned by get_game_window().
        """
        if rect is None:
            region = self.monitor
        else:
            left, top, right, bottom = map(int, rect)
            if right <= left or bottom <= top:
                raise ValueError("Rectangle de capture invalide")
            region = {"left": left, "top": top,
                      "width": right-left, "height": bottom-top}
        shot = self.sct.grab(region)
        return np.asarray(shot, dtype=np.uint8)[:, :, :3].copy()

    def close(self):
        self.sct.close()
