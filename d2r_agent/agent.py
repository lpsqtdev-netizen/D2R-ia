"""Supervised D2R agent: python -m d2r_agent.agent"""
import argparse
import json
import time
from pathlib import Path

import cv2

from .observer import ScreenObserver
from .focus import get_game_window
from .hud import HUDPerception
from .decision import PotionPolicy
from .controller import SafeController

DEFAULT_CONFIG = {
    "monitor_index": 1,
    "capture_fps": 4,
    "hud": {"health_roi": None, "mana_roi": None, "min_color_pixels": 80},
    "actions": {
        "enabled": False, "health_threshold": 0.30, "mana_threshold": 0.18,
        "health_key": "1", "mana_key": "2", "cooldown_seconds": 2.0,
        "allowed_keys": ["1", "2"]
    }
}


def load_config(path):
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(DEFAULT_CONFIG, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Configuration créée : {path}. Calibre les orbes avec --calibrate.")
        return DEFAULT_CONFIG
    data = json.loads(path.read_text(encoding="utf-8"))
    merged = json.loads(json.dumps(DEFAULT_CONFIG))
    for key in ("monitor_index", "capture_fps"):
        if key in data:
            merged[key] = data[key]
    for section in ("hud", "actions"):
        if isinstance(data.get(section), dict):
            merged[section].update(data[section])
    return merged


def save_config(path, cfg):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def calibrate_hud(observer, cfg, config_path):
    """Let the user select the visible filled-orb area in the game window."""
    window = get_game_window()
    if window is None:
        raise RuntimeError("Place Diablo II: Resurrected au premier plan avant la calibration.")
    frame = observer.capture(window["rect"])
    height, width = frame.shape[:2]
    print("Sélectionne à la souris la partie colorée de l'orbe de VIE, puis Entrée.")
    health = cv2.selectROI("Calibration D2R — orbe de vie", frame,
                           showCrosshair=True, fromCenter=False)
    cv2.destroyWindow("Calibration D2R — orbe de vie")
    if health[2] <= 0 or health[3] <= 0:
        raise RuntimeError("Calibration annulée : zone de vie non sélectionnée.")
    print("Sélectionne la partie colorée de l'orbe de MANA, puis Entrée.")
    mana = cv2.selectROI("Calibration D2R — orbe de mana", frame,
                         showCrosshair=True, fromCenter=False)
    cv2.destroyWindow("Calibration D2R — orbe de mana")
    if mana[2] <= 0 or mana[3] <= 0:
        raise RuntimeError("Calibration annulée : zone de mana non sélectionnée.")

    def normalized(rect):
        x, y, w, h = rect
        return {"x": round(x / width, 6), "y": round(y / height, 6),
                "width": round(w / width, 6), "height": round(h / height, 6)}

    cfg["hud"]["health_roi"] = normalized(health)
    cfg["hud"]["mana_roi"] = normalized(mana)
    save_config(config_path, cfg)
    print(f"Calibration enregistrée dans {config_path}.")
    print("Important : sélectionne les zones colorées des orbes, pas leur contour complet.")


def main():
    parser = argparse.ArgumentParser(description="D2R-IA V1 — agent local supervisé")
    parser.add_argument("--config", default="data/agent_config.json")
    parser.add_argument("--calibrate", action="store_true",
                        help="sélectionner visuellement les orbes de vie et de mana")
    parser.add_argument("--arm", action="store_true",
                        help="demande une confirmation interactive avant les inputs")
    args = parser.parse_args()
    cfg = load_config(args.config)
    observer = ScreenObserver(int(cfg["monitor_index"]))
    try:
        if args.calibrate:
            calibrate_hud(observer, cfg, args.config)
            return
        policy = PotionPolicy(cfg["actions"])
        armed = False
        if args.arm and policy.enabled:
            print("ATTENTION : seules les touches de potion configurées pourront être envoyées.")
            print("Vérifie les raccourcis et les seuils avant de continuer.")
            armed = input("Tape exactement ARM pour autoriser les inputs, ou Entrée pour observer : ").strip() == "ARM"
        if not armed:
            print("Mode observation : aucune touche ne sera envoyée.")
        controller = SafeController(cfg["actions"].get("allowed_keys", [])) if armed else None
        perception = HUDPerception(cfg["hud"])
        fps = max(1, min(10, int(cfg["capture_fps"])))
        print("D2R-IA V1 actif. Ctrl+C pour arrêter. Capture limitée à la fenêtre D2R active.")
        while True:
            started = time.perf_counter()
            window = get_game_window()
            if window:
                frame = observer.capture(window["rect"])
                hud = perception.analyze(frame)
                decision = policy.decide(hud)
                if decision.action != "none" and armed and get_game_window():
                    controller.tap(decision.key)
                    status = f"INPUT {decision.action} [{decision.key}]"
                else:
                    status = decision.reason
                h = hud["health"]["ratio"]
                m = hud["mana"]["ratio"]
                h_text = f"{h:.0%}" if h is not None else "n/a"
                m_text = f"{m:.0%}" if m is not None else "n/a"
                print(f"Vie={h_text} Mana={m_text} | {status}", flush=True)
            else:
                print("En attente de Diablo II au premier plan…", flush=True)
            time.sleep(max(0, 1.0 / fps - (time.perf_counter() - started)))
    except KeyboardInterrupt:
        print("\nArrêt demandé.")
    finally:
        observer.close()


if __name__ == "__main__":
    main()
