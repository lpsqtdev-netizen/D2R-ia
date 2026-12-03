"""Screenshot-based perception. No game memory or game-file access is used."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np


class VisionEngine:
    """Basic image diagnostics retained from the early observer."""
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
        return {"width": int(w), "height": int(h),
                "brightness_mean": round(float(np.mean(gray)), 2),
                "brightness_std": round(float(np.std(gray)), 2),
                "changed_percent": round(changed_percent, 2)}


@dataclass(frozen=True)
class Detection:
    label: str
    confidence: float
    box: tuple[float, float, float, float]

    @property
    def center(self):
        x1, y1, x2, y2 = self.box
        return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)


class ScreenshotDetector:
    """Optional Ultralytics detector trained exclusively on captured screenshots."""
    def __init__(self, model_path, confidence=0.45, image_size=960):
        path = Path(model_path)
        if not path.is_file():
            raise FileNotFoundError(f"Modèle visuel introuvable : {path}")
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise RuntimeError(
                "Installe les dépendances vision : pip install -r requirements-vision.txt"
            ) from exc
        self.model = YOLO(str(path))
        self.confidence = float(confidence)
        self.image_size = int(image_size)

    def detect(self, frame) -> list[Detection]:
        results = self.model.predict(source=frame, conf=self.confidence,
                                     imgsz=self.image_size, verbose=False)
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue
            for box in boxes:
                cls_id = int(box.cls.item())
                label = result.names[cls_id]
                coords = tuple(float(v) for v in box.xyxy[0].tolist())
                detections.append(Detection(str(label).lower(),
                                            float(box.conf.item()), coords))
        return detections


def detections_summary(detections, frame_shape):
    """Produce cautious tactical hints; no detections is not proof of a safe scene."""
    height, width = frame_shape[:2]
    enemies = [d for d in detections if d.label in {"monster", "boss"}]
    bosses = [d for d in enemies if d.label == "boss"]
    items = [d for d in detections if d.label in {"item", "loot"}]
    center_x, center_y = width / 2.0, height / 2.0
    distances = []
    for detection in enemies:
        x, y = detection.center
        dx = (x - center_x) / max(width, 1)
        dy = (y - center_y) / max(height, 1)
        distances.append((dx * dx + dy * dy) ** 0.5)
    return {
        "enemy_count": len(enemies) if detections else None,
        "nearest_enemy": min(distances) if distances else None,
        "boss_visible": bool(bosses),
        "loot_visible": bool(items),
        # Detection confidence is not item value. Loot valuation needs a separate classifier.
        "loot_score": None,
        "loot_confidence": max((d.confidence for d in items), default=0.0),
        "confidence": min((d.confidence for d in detections), default=0.0),
    }
