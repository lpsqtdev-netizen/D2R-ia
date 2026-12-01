"""HUD color-based perception. ROIs are normalized to the captured monitor."""
from dataclasses import dataclass
from typing import Optional
import cv2
import numpy as np

@dataclass(frozen=True)
class ROI:
    x: float
    y: float
    width: float
    height: float

    @classmethod
    def from_dict(cls, value):
        if not isinstance(value, dict):
            return None
        roi = cls(*(float(value[k]) for k in ("x", "y", "width", "height")))
        if not (0 <= roi.x < 1 and 0 <= roi.y < 1 and 0 < roi.width <= 1 and 0 < roi.height <= 1
                and roi.x + roi.width <= 1 and roi.y + roi.height <= 1):
            raise ValueError("ROI invalide : coordonnées normalisées entre 0 et 1 requises")
        return roi

class HUDPerception:
    """Estime la présence de rouge/bleu dans des zones HUD calibrées par l'utilisateur.

    Ce détecteur ne prétend pas lire les valeurs exactes des orbes : il fournit une
    estimation visuelle relative. Sans ROI configurée, aucune décision d'action n'est permise.
    """
    def __init__(self, config):
        self.health_roi = ROI.from_dict(config.get("health_roi"))
        self.mana_roi = ROI.from_dict(config.get("mana_roi"))
        self.min_pixels = int(config.get("min_color_pixels", 80))

    @staticmethod
    def _crop(frame, roi: Optional[ROI]):
        if roi is None:
            return None
        h, w = frame.shape[:2]
        x1, y1 = int(roi.x*w), int(roi.y*h)
        x2, y2 = max(x1+1, int((roi.x+roi.width)*w)), max(y1+1, int((roi.y+roi.height)*h))
        return frame[y1:y2, x1:x2]

    def _ratio(self, frame, roi, kind):
        crop = self._crop(frame, roi)
        if crop is None or crop.size == 0:
            return {"ratio": None, "pixels": 0, "valid": False}
        hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
        if kind == "health":
            mask1 = cv2.inRange(hsv, np.array([0, 65, 45]), np.array([12, 255, 255]))
            mask2 = cv2.inRange(hsv, np.array([165, 65, 45]), np.array([180, 255, 255]))
            mask = cv2.bitwise_or(mask1, mask2)
        else:
            mask = cv2.inRange(hsv, np.array([88, 55, 45]), np.array([135, 255, 255]))
        pixels = int(cv2.countNonZero(mask))
        total = int(mask.size)
        valid = pixels >= self.min_pixels
        return {"ratio": round(pixels / total, 4) if valid else None,
                "pixels": pixels, "valid": valid}

    def analyze(self, frame):
        return {
            "health": self._ratio(frame, self.health_roi, "health"),
            "mana": self._ratio(frame, self.mana_roi, "mana"),
            "calibrated": self.health_roi is not None and self.mana_roi is not None,
        }
