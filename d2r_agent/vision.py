import cv2
import numpy as np

class VisionEngine:
    """Mesures visuelles générales; la reconnaissance du jeu viendra ensuite."""
    def __init__(self):
        self.previous_gray = None

    def analyze(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        changed_percent = 0.0
        if self.previous_gray is not None and self.previous_gray.shape == gray.shape:
            diff = cv2.absdiff(gray, self.previous_gray)
            _, mask = cv2.threshold(diff, 18, 255, cv2.THRESH_BINARY)
            changed_percent = float(np.count_nonzero(mask) / mask.size * 100.0)
        self.previous_gray = gray
        h, w = gray.shape
        return {
            "width": int(w),
            "height": int(h),
            "brightness_mean": round(float(np.mean(gray)), 2),
            "brightness_std": round(float(np.std(gray)), 2),
            "changed_percent": round(changed_percent, 2),
        }
