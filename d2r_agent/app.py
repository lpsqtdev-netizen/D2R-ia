import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from pathlib import Path
import cv2
import uuid

from .config import CONFIG
from .observer import ScreenObserver
from .vision import VisionEngine
from .storage import ObservationStore
from .input_recorder import GameInputRecorder
from .focus import get_game_window

class AgentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("D2R Local Agent — V0.3")
        self.root.geometry("610x455")
        self.root.minsize(560, 420)
        self.running = False
        self.stop_event = threading.Event()
        self.frames = 0
        self.samples = 0
        self.input_count = 0
        self.status = tk.StringVar(value="En attente — choisis un mode.")
        self.counter = tk.StringVar(value="Images : 0 | Échantillons : 0 | Inputs : 0")

        self._build()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.after(250, self._refresh_stats)

    def _build(self):
        outer = ttk.Frame(self.root, padding=16)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="D2R Local Agent", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(outer, text="V0.3 — observation + apprentissage des inputs",
                  foreground="#555").pack(anchor="w", pady=(0, 12))

        ttk.Label(outer, text="Mode de session", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        buttons = ttk.Frame(outer)
        buttons.pack(fill="x", pady=7)
        self.observe_btn = ttk.Button(buttons, text="Observer seulement",
                                      command=lambda: self.start("observation"))
        self.observe_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))
        self.learn_btn = ttk.Button(buttons, text="Apprendre de mon gameplay",
                                    command=lambda: self.start("apprentissage"))
        self.learn_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))

        ttk.Label(outer, text="Description facultative de la session").pack(anchor="w", pady=(10, 3))
        self.label_entry = ttk.Entry(outer)
        self.label_entry.insert(0, "Ex : Javazon — farming Pits — Lightning Fury")
        self.label_entry.pack(fill="x")

        self.stop_btn = ttk.Button(outer, text="Arrêter la session", command=self.stop, state="disabled")
        self.stop_btn.pack(fill="x", pady=(12, 8))
        ttk.Separator(outer).pack(fill="x", pady=8)
        ttk.Label(outer, textvariable=self.status, wraplength=560).pack(anchor="w")
        ttk.Label(outer, textvariable=self.counter).pack(anchor="w", pady=(5, 0))

        privacy = (
            "Confidentialité : seules les images de la fenêtre Diablo II sont conservées. "
            "Touches, clics et mouvements souris ne sont enregistrés que lorsque le jeu est au premier plan. "
            "Hors du jeu, les événements sont ignorés. Les données restent sur ce PC."
        )
        ttk.Label(outer, text=privacy, wraplength=560, foreground="#555").pack(anchor="w", pady=(12, 5))
        ttk.Label(outer, text="Aucune action n'est envoyée au jeu. Cette version observe et enregistre.",
                  wraplength=560, foreground="#555").pack(anchor="w")

    def start(self, mode):
        if self.running:
            return

        if mode == "apprentissage":
            ok = messagebox.askyesno(
                "Enregistrement des inputs",
                "Pendant cette session, l'agent écoutera les événements clavier/souris, "
                "mais ne les enregistrera que si Diablo II est la fenêtre active. "
                "Les images du jeu seront enregistrées à 4 images/seconde et les mouvements de souris à 20 Hz. Toutes les touches et tous les clics seront enregistrés pendant que le jeu est au premier plan. Continuer ?"
            )
            if not ok:
                return

        try:
            test = ScreenObserver(CONFIG.monitor_index)
            test.close()
        except Exception as exc:
            messagebox.showerror("Capture impossible", str(exc))
            return

        self.mode = mode
        self.running = True
        self.stop_event.clear()
        self.frames = self.samples = self.input_count = 0
        self.observe_btn.configure(state="disabled")
        self.learn_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        label = self.label_entry.get().strip()
        self.status.set(f"Session {mode} active. Mets Diablo II au premier plan.")
        threading.Thread(target=self._capture_loop, args=(mode, label), daemon=True).start()

    def _capture_loop(self, mode, label):
        CONFIG.samples_dir.mkdir(parents=True, exist_ok=True)
        observer = ScreenObserver(CONFIG.monitor_index)
        vision = VisionEngine()
        store = ObservationStore(CONFIG.database_path)
        session_id = str(uuid.uuid4())
        recorder = None

        try:
            if mode == "apprentissage":
                recorder = GameInputRecorder(store, session_id)
                recorder.start()

            last_sample = 0.0
            while not self.stop_event.is_set():
                start = time.perf_counter()
                window = get_game_window()
                if not window:
                    time.sleep(0.10)
                    continue

                screen = observer.capture()
                left, top, right, bottom = window["rect"]
                monitor = observer.monitor
                x1 = max(0, left - monitor["left"])
                y1 = max(0, top - monitor["top"])
                x2 = min(screen.shape[1], right - monitor["left"])
                y2 = min(screen.shape[0], bottom - monitor["top"])
                if x2 <= x1 or y2 <= y1:
                    time.sleep(0.10)
                    continue
                frame = screen[y1:y2, x1:x2].copy()
                metrics = vision.analyze(frame)
                self.frames += 1
                image_path = None

                if mode == "apprentissage" and time.time() - last_sample >= CONFIG.learning_sample_seconds:
                    image_path = CONFIG.samples_dir / f"{session_id}_{self.samples:06d}.jpg"
                    cv2.imwrite(str(image_path), frame, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
                    self.samples += 1
                    last_sample = time.time()

                store.add_observation(
                    session_id, mode, label if mode == "apprentissage" else None,
                    image_path, metrics
                )

                preview = frame.copy()
                cv2.putText(
                    preview,
                    f"D2R {mode} | {metrics['width']}x{metrics['height']} | motion {metrics['changed_percent']}%",
                    (18, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (80, 230, 120), 2
                )
                if CONFIG.preview_scale != 1.0:
                    preview = cv2.resize(
                        preview, None, fx=CONFIG.preview_scale, fy=CONFIG.preview_scale
                    )
                cv2.imshow("D2R Local Agent — Q pour fermer", preview)
                if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                    self.stop_event.set()

                if recorder:
                    self.input_count = recorder.saved_events

                time.sleep(max(0, 1.0 / CONFIG.capture_fps - (time.perf_counter() - start)))
        except Exception as exc:
            self.root.after(0, lambda e=exc: self.status.set(f"Erreur : {e}"))
        finally:
            if recorder:
                recorder.stop()
            observer.close()
            store.close()
            cv2.destroyAllWindows()
            self.root.after(0, self._session_finished)

    def _refresh_stats(self):
        self.counter.set(
            f"Images : {self.frames} | Échantillons : {self.samples} | Inputs : {self.input_count}"
        )
        if self.running:
            self.root.after(250, self._refresh_stats)

    def stop(self):
        if self.running:
            self.stop_event.set()
            self.status.set("Arrêt de la session…")

    def _session_finished(self):
        self.running = False
        self.observe_btn.configure(state="normal")
        self.learn_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.status.set("Session terminée. Observations et inputs enregistrés localement.")
        self._refresh_stats()

    def _on_close(self):
        if self.running:
            self.stop_event.set()
            self.root.after(500, self.root.destroy)
        else:
            self.root.destroy()

def main():
    root = tk.Tk()
    try:
        ttk.Style().theme_use("vista")
    except tk.TclError:
        pass
    AgentApp(root)
    root.mainloop()
