"""D2R-IA desktop interface. Safe visual testing only; no game inputs are sent."""
from __future__ import annotations

import json
import threading
import time
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

import cv2
from PIL import Image, ImageTk

from .observer import ScreenObserver
from .focus import get_game_window_any
from .hud import HUDPerception
from .agent import DEFAULT_CONFIG

CONFIG_PATH = Path("data/agent_config.json")


def load_ui_config():
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if CONFIG_PATH.exists():
        saved = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        for key in ("monitor_index", "capture_fps"):
            if key in saved:
                cfg[key] = saved[key]
        for section in ("hud", "actions"):
            if isinstance(saved.get(section), dict):
                cfg[section].update(saved[section])
    return cfg


def save_ui_config(cfg):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n",
                           encoding="utf-8")


class AgentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("D2R-IA | Assistant de test")
        self.root.geometry("800x560+30+30")
        self.root.minsize(700, 500)
        self.cfg = load_ui_config()
        self.stop_event = threading.Event()
        self.worker = None
        self.lock = threading.Lock()
        self.latest_frame = None
        self.latest_hud = None
        self.latest_title = ""
        self.latest_error = None
        self.photo = None
        self.display_size = (0, 0)
        self.frame_size = (0, 0)
        self.calibration_kind = None
        self.drag_start = None
        self.selection_id = None
        self.frames = 0
        self.last_status = "Prêt — démarre Diablo II puis lance le test."
        self.status_var = tk.StringVar(value=self.last_status)
        self.health_var = tk.StringVar(value="Vie : —")
        self.mana_var = tk.StringVar(value="Mana : —")
        self.window_var = tk.StringVar(value="Jeu : non détecté")
        self.counter_var = tk.StringVar(value="Images analysées : 0")
        self._build()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.after(120, self.refresh_ui)

    def _build(self):
        style = ttk.Style()
        for theme in ("vista", "clam"):
            try:
                style.theme_use(theme)
                break
            except tk.TclError:
                pass
        style.configure("Header.TLabel", font=("Segoe UI", 19, "bold"))
        style.configure("Sub.TLabel", font=("Segoe UI", 10))
        style.configure("Metric.TLabel", font=("Segoe UI", 15, "bold"))
        style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), padding=8)

        outer = ttk.Frame(self.root, padding=16)
        outer.pack(fill="both", expand=True)
        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="D2R-IA", style="Header.TLabel").pack(anchor="w")
        ttk.Label(header, text="Centre de test visuel — Javazon", style="Sub.TLabel").pack(anchor="w")
        ttk.Label(header, text="MODE SÉCURISÉ : observation uniquement, aucune touche ni aucun clic envoyé.",
                  foreground="#16834a").pack(anchor="w", pady=(5, 0))

        self.tabs = ttk.Notebook(outer)
        self.tabs.pack(fill="both", expand=True)
        self.home = ttk.Frame(self.tabs, padding=12)
        self.calibration = ttk.Frame(self.tabs, padding=12)
        self.info = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(self.home, text="  Tableau de bord  ")
        self.tabs.add(self.calibration, text="  Calibration HUD  ")
        self.tabs.add(self.info, text="  Aide & diagnostic  ")
        self._build_home()
        self._build_calibration()
        self._build_info()

        footer = ttk.Frame(outer)
        footer.pack(fill="x", pady=(10, 0))
        ttk.Label(footer, textvariable=self.status_var).pack(side="left", fill="x", expand=True)
        ttk.Label(footer, textvariable=self.counter_var).pack(side="right")

    def _build_home(self):
        controls = ttk.Frame(self.home)
        controls.pack(fill="x", pady=(0, 10))
        self.start_btn = ttk.Button(controls, text="▶  Démarrer l'observation",
                                    style="Action.TButton", command=self.start)
        self.start_btn.pack(side="left", padx=(0, 8))
        self.stop_btn = ttk.Button(controls, text="■  Arrêter", command=self.stop, state="disabled")
        self.stop_btn.pack(side="left")
        ttk.Button(controls, text="Ouvrir la calibration", command=lambda: self.tabs.select(self.calibration)).pack(side="right")

        metrics = ttk.Frame(self.home)
        metrics.pack(fill="x", pady=(0, 10))
        ttk.Label(metrics, textvariable=self.health_var, style="Metric.TLabel").pack(side="left", padx=(0, 30))
        ttk.Label(metrics, textvariable=self.mana_var, style="Metric.TLabel").pack(side="left", padx=(0, 30))
        ttk.Label(metrics, textvariable=self.window_var).pack(side="right")

        preview_box = ttk.LabelFrame(self.home, text="Capture de la fenêtre Diablo II: Resurrected", padding=8)
        preview_box.pack(fill="both", expand=True)
        self.preview = tk.Canvas(preview_box, bg="#17191d", highlightthickness=0)
        self.preview.pack(fill="both", expand=True)
        ttk.Label(self.home, text="Astuce : laisse D2R visible en mode fenêtré ou sans bordure et place cette interface dans un coin qui ne masque pas les orbes.",
                  foreground="#666").pack(anchor="w", pady=(8, 0))

    def _build_calibration(self):
        ttk.Label(self.calibration, text="Calibrer les orbes de vie et de mana",
                  font=("Segoe UI", 15, "bold")).pack(anchor="w")
        ttk.Label(self.calibration,
                  text="Démarre l'observation, puis choisis une zone ci-dessous et dessine un rectangle autour de la partie colorée de l'orbe sur l'aperçu.",
                  wraplength=950).pack(anchor="w", pady=(5, 10))
        row = ttk.Frame(self.calibration)
        row.pack(fill="x", pady=(0, 8))
        self.health_cal_btn = ttk.Button(row, text="① Sélectionner l'orbe de vie",
                                         command=lambda: self.begin_calibration("health"))
        self.health_cal_btn.pack(side="left", padx=(0, 8))
        self.mana_cal_btn = ttk.Button(row, text="② Sélectionner l'orbe de mana",
                                       command=lambda: self.begin_calibration("mana"))
        self.mana_cal_btn.pack(side="left", padx=(0, 8))
        ttk.Button(row, text="Effacer la calibration", command=self.clear_calibration).pack(side="right")
        self.cal_preview = tk.Canvas(self.calibration, bg="#17191d", highlightthickness=0,
                                     cursor="crosshair")
        self.cal_preview.pack(fill="both", expand=True)
        self.cal_preview.bind("<ButtonPress-1>", self.drag_begin)
        self.cal_preview.bind("<B1-Motion>", self.drag_move)
        self.cal_preview.bind("<ButtonRelease-1>", self.drag_end)
        self.cal_note = tk.StringVar(value="Aucune sélection en cours.")
        ttk.Label(self.calibration, textvariable=self.cal_note).pack(anchor="w", pady=(8, 0))

    def _build_info(self):
        text = (
            "PARCOURS DE TEST\n\n"
            "1. Lance Diablo II: Resurrected en mode fenêtré ou sans bordure.\n"
            "2. Clique sur « Démarrer l'observation ». Le jeu doit être visible à l'écran ; tu peux garder l'interface dans un coin.\n"
            "3. Ouvre « Calibration HUD », puis sélectionne l'intérieur coloré de l'orbe de vie et de mana.\n"
            "4. Reviens au tableau de bord : les estimations s'affichent en direct. Fais varier les orbes et vérifie les valeurs.\n"
            "5. Clique sur « Arrêter » pour terminer.\n\n"
            "DÉPANNAGE\n"
            "• « Jeu non détecté » : vérifie que D2R est ouvert, visible et que son titre contient Diablo II.\n"
            "• Vie/Mana « n/a » : recommence la calibration en visant uniquement la zone colorée de l'orbe.\n"
            "• Image noire : désactive le plein écran exclusif et utilise le mode fenêtré/sans bordure.\n\n"
            "LIMITES ACTUELLES\n"
            "Cette interface teste la capture et l'estimation colorimétrique des orbes. Elle ne reconnaît pas encore les monstres, "
            "les objets ou les chemins. Elle n'attaque pas, ne se déplace pas et ne ramasse rien. Les actions de jeu restent désactivées.\n\n"
            "DONNÉES LOCALES\n"
            "La calibration est stockée dans data/agent_config.json. Les captures ne sont pas enregistrées par ce mode."
        )
        ttk.Label(self.info, text=text, justify="left", wraplength=980).pack(anchor="nw")

    def start(self):
        if self.worker and self.worker.is_alive():
            return
        try:
            test = ScreenObserver(int(self.cfg.get("monitor_index", 1)))
            test.close()
        except Exception as exc:
            messagebox.showerror("Capture indisponible", str(exc))
            return
        self.stop_event.clear()
        self.latest_error = None
        self.frames = 0
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.status_var.set("Observation active — place D2R au premier plan.")
        self.worker = threading.Thread(target=self.capture_loop, daemon=True)
        self.worker.start()

    def capture_loop(self):
        observer = None
        try:
            observer = ScreenObserver(int(self.cfg.get("monitor_index", 1)))
            fps = max(1, min(10, int(self.cfg.get("capture_fps", 4))))
            while not self.stop_event.is_set():
                started = time.perf_counter()
                window = get_game_window_any()
                if window:
                    frame = observer.capture(window["rect"])
                    hud = HUDPerception(self.cfg["hud"]).analyze(frame)
                    with self.lock:
                        self.latest_frame = frame
                        self.latest_hud = hud
                        self.latest_title = window.get("title", "Diablo II")
                        self.frames += 1
                else:
                    with self.lock:
                        self.latest_title = ""
                        self.latest_hud = None
                self.stop_event.wait(max(0, 1.0 / fps - (time.perf_counter() - started)))
        except Exception as exc:
            with self.lock:
                self.latest_error = str(exc)
        finally:
            if observer:
                observer.close()

    def stop(self):
        self.stop_event.set()
        self.status_var.set("Arrêt demandé…")
        self.stop_btn.configure(state="disabled")
        self.root.after(250, self.check_stopped)

    def check_stopped(self):
        if self.worker and self.worker.is_alive():
            self.root.after(150, self.check_stopped)
        else:
            self.start_btn.configure(state="normal")
            self.stop_btn.configure(state="disabled")
            self.status_var.set("Observation arrêtée.")

    def refresh_ui(self):
        with self.lock:
            frame = None if self.latest_frame is None else self.latest_frame.copy()
            hud = self.latest_hud
            title = self.latest_title
            error = self.latest_error
            count = self.frames
        self.counter_var.set(f"Images analysées : {count}")
        self.window_var.set("Jeu : détecté" if title else "Jeu : non détecté / pas au premier plan")
        if hud:
            self.health_var.set(self.metric_text("Vie", hud["health"]))
            self.mana_var.set(self.metric_text("Mana", hud["mana"]))
        else:
            self.health_var.set("Vie : —")
            self.mana_var.set("Mana : —")
        if frame is not None:
            self.draw_frame(frame, self.preview, calibration=False)
            if not self.calibration_kind:
                self.draw_frame(frame, self.cal_preview, calibration=True)
        if error:
            self.status_var.set("Erreur : " + error)
            self.stop_event.set()
            self.start_btn.configure(state="normal")
            self.stop_btn.configure(state="disabled")
        self.root.after(120, self.refresh_ui)

    @staticmethod
    def metric_text(name, data):
        ratio = data.get("ratio")
        return f"{name} : {ratio:.0%}" if data.get("valid") and ratio is not None else f"{name} : n/a"

    def draw_frame(self, frame, canvas, calibration):
        h, w = frame.shape[:2]
        max_w = max(320, canvas.winfo_width() - 12)
        max_h = max(220, canvas.winfo_height() - 12)
        scale = min(max_w / w, max_h / h, 1.0)
        dw, dh = max(1, int(w * scale)), max(1, int(h * scale))
        resized = cv2.resize(frame, (dw, dh), interpolation=cv2.INTER_AREA) if scale != 1 else frame
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        image = ImageTk.PhotoImage(Image.fromarray(rgb))
        canvas.delete("all")
        canvas.create_image(6, 6, anchor="nw", image=image)
        if calibration:
            self.cal_photo = image
            self.cal_display_size = (dw, dh)
            self.cal_frame_size = (w, h)
            canvas.configure(scrollregion=(0, 0, dw + 12, dh + 12))
            if self.calibration_kind:
                canvas.create_text(12, dh + 8, anchor="sw",
                                   text=f"Sélection en cours : {self.calibration_kind.upper()}",
                                   fill="#ffffff")
        else:
            self.home_photo = image
        self.photo = image

    def begin_calibration(self, kind):
        with self.lock:
            ready = self.latest_frame is not None
        if not ready:
            messagebox.showinfo("Capture nécessaire", "Démarre d'abord l'observation et place D2R au premier plan.")
            return
        self.calibration_kind = kind
        self.drag_start = None
        with self.lock:
            calibration_frame = None if self.latest_frame is None else self.latest_frame.copy()
        if calibration_frame is not None:
            self.draw_frame(calibration_frame, self.cal_preview, calibration=True)
        self.cal_note.set(f"Trace un rectangle autour de l'intérieur coloré de l'orbe de {kind}.")
        self.tabs.select(self.calibration)

    def drag_begin(self, event):
        if not self.calibration_kind or not self.cal_display_size[0]:
            return
        self.drag_start = (max(6, min(event.x, self.cal_display_size[0] + 6)),
                           max(6, min(event.y, self.cal_display_size[1] + 6)))
        if self.selection_id:
            self.cal_preview.delete(self.selection_id)
        self.selection_id = self.cal_preview.create_rectangle(
            *self.drag_start, *self.drag_start, outline="#00ff80", width=2)

    def drag_move(self, event):
        if self.drag_start and self.selection_id:
            x = max(6, min(event.x, self.cal_display_size[0] + 6))
            y = max(6, min(event.y, self.cal_display_size[1] + 6))
            self.cal_preview.coords(self.selection_id, *self.drag_start, x, y)

    def drag_end(self, event):
        if not self.drag_start or not self.calibration_kind:
            return
        x1, y1 = self.drag_start
        x2 = max(6, min(event.x, self.cal_display_size[0] + 6))
        y2 = max(6, min(event.y, self.cal_display_size[1] + 6))
        left, top = sorted((x1, x2))
        right, bottom = sorted((x1, x2))[1], sorted((y1, y2))[1]
        left, right = left - 6, right - 6
        top, bottom = top - 6, bottom - 6
        dw, dh = self.cal_display_size
        fw, fh = self.cal_frame_size
        if right - left < 8 or bottom - top < 8:
            self.cal_note.set("Zone trop petite : recommence la sélection.")
            self.calibration_kind = None
            return
        roi = {"x": round(left / dw, 6), "y": round(top / dh, 6),
               "width": round((right-left) / dw, 6), "height": round((bottom-top) / dh, 6)}
        self.cfg["hud"][f"{self.calibration_kind}_roi"] = roi
        save_ui_config(self.cfg)
        kind = self.calibration_kind
        self.calibration_kind = None
        self.cal_note.set(f"Orbe de {kind} enregistré. " +
                          ("Sélectionne maintenant le mana." if kind == "health" else "Calibration terminée."))
        if self.selection_id:
            self.cal_preview.delete(self.selection_id)
            self.selection_id = None
        with self.lock:
            current = None if self.latest_frame is None else self.latest_frame.copy()
        if current is not None:
            self.draw_frame(current, self.cal_preview, calibration=True)

    def clear_calibration(self):
        self.cfg["hud"]["health_roi"] = None
        self.cfg["hud"]["mana_roi"] = None
        save_ui_config(self.cfg)
        self.cal_note.set("Calibration effacée. Sélectionne à nouveau les deux orbes.")
        messagebox.showinfo("Calibration", "Les deux zones ont été effacées.")

    def close(self):
        self.stop_event.set()
        self.root.after(250, self._finish_close)

    def _finish_close(self):
        if self.worker and self.worker.is_alive():
            self.root.after(150, self._finish_close)
        else:
            self.root.destroy()


def main():
    root = tk.Tk()
    AgentApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
