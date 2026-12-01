"""Conservative, explainable potion policy. No movement or attack decisions."""
from dataclasses import dataclass
from time import monotonic

@dataclass
class Decision:
    action: str
    key: str | None
    reason: str
    confidence: str = "high"

class PotionPolicy:
    def __init__(self, config):
        self.enabled = bool(config.get("enabled", False))
        self.health_threshold = float(config.get("health_threshold", 0.30))
        self.mana_threshold = float(config.get("mana_threshold", 0.18))
        self.health_key = str(config.get("health_key", "1"))
        self.mana_key = str(config.get("mana_key", "2"))
        self.cooldown = float(config.get("cooldown_seconds", 2.0))
        self._last = {"health_potion": 0.0, "mana_potion": 0.0}
        if not 0 < self.health_threshold < 1 or not 0 < self.mana_threshold < 1:
            raise ValueError("Les seuils doivent être compris entre 0 et 1")
        if self.cooldown < 0:
            raise ValueError("Le cooldown ne peut pas être négatif")

    def decide(self, hud, now=None):
        now = monotonic() if now is None else now
        if not self.enabled:
            return Decision("none", None, "Actions désactivées dans la configuration")
        if not hud.get("calibrated"):
            return Decision("none", None, "HUD non calibré : aucune action autorisée")
        health, mana = hud["health"], hud["mana"]
        if not health.get("valid") or not mana.get("valid"):
            return Decision("none", None, "Mesure HUD incertaine : attente")
        if health["ratio"] < self.health_threshold and now-self._last["health_potion"] >= self.cooldown:
            self._last["health_potion"] = now
            return Decision("health_potion", self.health_key,
                            f"Vie estimée basse ({health['ratio']:.0%})")
        if mana["ratio"] < self.mana_threshold and now-self._last["mana_potion"] >= self.cooldown:
            self._last["mana_potion"] = now
            return Decision("mana_potion", self.mana_key,
                            f"Mana estimé bas ({mana['ratio']:.0%})")
        return Decision("none", None, "Aucune action nécessaire")
