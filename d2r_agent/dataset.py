"""Collect game screenshots for visual training; never reads game files."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
from queue import Empty, Queue

import cv2
from pynput import keyboard

from .focus import get_game_window
from .observer import ScreenObserver


def capture_dataset(output_dir="data/dataset", monitor_index=1):
    root = Path(output_dir)
    images = root / "images" / "train"
    images.mkdir(parents=True, exist_ok=True)
    metadata_path = root / "captures.csv"
    events = Queue()

    def on_press(key):
        if key == keyboard.Key.f8:
            events.put("capture")
        elif key == keyboard.Key.esc:
            events.put("stop")

    observer = ScreenObserver(monitor_index)
    listener = keyboard.Listener(on_press=on_press)
    listener.start()
    print("Capture D2R : F8 = enregistrer une image | Echap = quitter")
    print("Les captures ne sont faites que si Diablo II est au premier plan.")
    try:
        with metadata_path.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            if handle.tell() == 0:
                writer.writerow(["filename", "captured_at_utc", "width", "height"])
            while True:
                try:
                    event = events.get(timeout=0.25)
                except Empty:
                    continue
                if event == "stop":
                    break
                if not get_game_window():
                    print("Capture ignorée : Diablo II n'est pas au premier plan.")
                    continue
                frame = observer.capture()
                stamp = datetime.now(timezone.utc)
                filename = stamp.strftime("d2r_%Y%m%dT%H%M%S_%fZ.png")
                path = images / filename
                if not cv2.imwrite(str(path), frame):
                    print("Erreur : image non enregistrée.")
                    continue
                height, width = frame.shape[:2]
                writer.writerow([filename, stamp.isoformat(), width, height])
                handle.flush()
                print(f"Capture enregistrée : {path}")
    finally:
        listener.stop()
        observer.close()


def main():
    parser = argparse.ArgumentParser(description="Capture des screenshots D2R pour entraîner la vision.")
    parser.add_argument("--output", default="data/dataset")
    parser.add_argument("--monitor", type=int, default=1)
    args = parser.parse_args()
    capture_dataset(args.output, args.monitor)


if __name__ == "__main__":
    main()
