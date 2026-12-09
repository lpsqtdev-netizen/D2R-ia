"""Simple screenshot-only D2R observer.

This first runtime intentionally has no game-control path: it captures only the
foreground D2R window, displays the frame and basic OpenCV diagnostics, and exits
with Q or Escape. No process memory, game files, DLLs, or network access.
"""
from __future__ import annotations

import argparse
import time

import cv2
import numpy as np
from mss import mss

from .focus import get_game_window
from .vision import VisionEngine


def capture_window(sct, rect):
    """Capture the visible client window using desktop pixels only."""
    left, top, right, bottom = rect
    if right <= left or bottom <= top:
        return None
    shot = sct.grab({
        "left": int(left),
        "top": int(top),
        "width": int(right - left),
        "height": int(bottom - top),
    })
    # MSS returns BGRA; OpenCV display and existing vision code use BGR.
    return np.asarray(shot, dtype=np.uint8)[:, :, :3].copy()


def run_observer(fps: float = 8.0, preview_scale: float = 1.0) -> int:
    if fps <= 0:
        raise ValueError("La fréquence doit être supérieure à zéro.")
    if not 0 < preview_scale <= 1.5:
        raise ValueError("preview-scale doit être compris entre 0 et 1.5.")

    vision = VisionEngine()
    delay = 1.0 / fps
    last_frame_at = 0.0
    print("D2R-IA — observation visuelle uniquement")
    print("Place Diablo II: Resurrected au premier plan.")
    print("Q ou Échap : quitter. Aucune touche n'est envoyée au jeu.")

    with mss() as sct:
        try:
            while True:
                started = time.perf_counter()
                window = get_game_window()
                if window is None:
                    frame = np.zeros((360, 640, 3), dtype=np.uint8)
                    cv2.putText(frame, "En attente de la fenetre D2R au premier plan",
                                (18, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                                (230, 230, 230), 1, cv2.LINE_AA)
                else:
                    frame = capture_window(sct, window["rect"])
                    if frame is None or frame.size == 0:
                        time.sleep(0.1)
                        continue
                    metrics = vision.analyze(frame)
                    elapsed = time.perf_counter() - last_frame_at if last_frame_at else 0.0
                    actual_fps = 1.0 / elapsed if elapsed > 0 else 0.0
                    label = (f'{window["title"][:48]} | '
                             f'{metrics["width"]}x{metrics["height"]} | '
                             f'{actual_fps:.1f} FPS | '
                             f'mouv. {metrics["changed_percent"]:.1f}%')
                    cv2.putText(frame, label, (12, 26),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                                (255, 255, 255), 2, cv2.LINE_AA)
                    last_frame_at = time.perf_counter()

                if preview_scale != 1.0:
                    frame = cv2.resize(frame, None, fx=preview_scale,
                                       fy=preview_scale,
                                       interpolation=cv2.INTER_AREA)
                cv2.imshow("D2R-IA | Observation (Q pour quitter)", frame)
                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), 27):
                    return 0
                remaining = delay - (time.perf_counter() - started)
                if remaining > 0:
                    time.sleep(remaining)
        except KeyboardInterrupt:
            return 0
        finally:
            cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(
        description="Observer D2R depuis les pixels de la fenêtre active."
    )
    parser.add_argument("--fps", type=float, default=8.0,
                        help="Fréquence de capture (défaut : 8 FPS).")
    parser.add_argument("--preview-scale", type=float, default=1.0,
                        help="Échelle de la fenêtre de prévisualisation.")
    args = parser.parse_args()
    raise SystemExit(run_observer(args.fps, args.preview_scale))


if __name__ == "__main__":
    main()
