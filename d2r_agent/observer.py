import numpy as np
from mss import mss

class ScreenObserver:
    def __init__(self, monitor_index=1):
        self.sct = mss()
        self.monitor_index = monitor_index
        if monitor_index >= len(self.sct.monitors):
            raise ValueError(
                f"Écran {monitor_index} indisponible. "
                f"Écrans détectés : {len(self.sct.monitors)-1}"
            )
        self.monitor = self.sct.monitors[monitor_index]

    def capture(self):
        shot = self.sct.grab(self.monitor)
        return np.asarray(shot)[:, :, :3].copy()

    def close(self):
        self.sct.close()
