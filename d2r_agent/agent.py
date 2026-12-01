"""Command-line supervised agent entry point: python -m d2r_agent.agent"""
import argparse
import json
import time
from pathlib import Path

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
        print(f"Configuration créée : {path}. Calibre les ROI HUD avant toute action.")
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

def main():
    parser = argparse.ArgumentParser(description="D2R-IA V1 — agent local supervisé")
    parser.add_argument("--config", default="data/agent_config.json")
    parser.add_argument("--arm", action="store_true", help="demande une confirmation interactive avant les inputs")
    args = parser.parse_args()
    cfg = load_config(args.config)
    policy = PotionPolicy(cfg["actions"])
    armed = False
    if args.arm and policy.enabled:
        print("ATTENTION : seules les touches de potion configurées pourront être envoyées.")
        print("Vérifie que Diablo II est au premier plan et que les touches sont correctes.")
        armed = input("Tape exactement ARM pour autoriser les inputs, ou Entrée pour observer : ").strip() == "ARM"
    if not armed:
        print("Mode observation : aucune touche ne sera envoyée.")
    controller = SafeController(cfg["actions"].get("allowed_keys", [])) if armed else None
    perception = HUDPerception(cfg["hud"])
    observer = ScreenObserver(int(cfg["monitor_index"]))
    fps = max(1, min(10, int(cfg["capture_fps"])))
    print("D2R-IA V1 actif. Ctrl+C pour arrêter. Les actions exigent le jeu au premier plan.")
    try:
        while True:
            started = time.perf_counter()
            if get_game_window():
                frame = observer.capture()
                hud = perception.analyze(frame)
                decision = policy.decide(hud)
                if decision.action != "none" and armed and get_game_window():
                    controller.tap(decision.key)
                    status = f"INPUT {decision.action} [{decision.key}]"
                else:
                    status = decision.reason
                h, m = hud["health"]["ratio"], hud["mana"]["ratio"]
                print(f"Vie={h if h is not None else 'n/a'} Mana={m if m is not None else 'n/a'} | {status}", flush=True)
            else:
                print("En attente de Diablo II au premier plan…", flush=True)
            time.sleep(max(0, 1.0/fps-(time.perf_counter()-started)))
    except KeyboardInterrupt:
        print("\nArrêt demandé.")
    finally:
        observer.close()

if __name__ == "__main__":
    main()
