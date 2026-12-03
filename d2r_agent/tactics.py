"""Simple, testable combat brain for a Lightning Fury Javazon.

This module deliberately separates decisions from screen recognition and inputs.
A perception module supplies a CombatSnapshot; the policy chooses one next action.
Unknown or low-confidence observations always result in no action.
"""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class CombatSnapshot:
    health: Optional[float] = None
    mana: Optional[float] = None
    enemy_count: Optional[int] = None
    nearest_enemy: Optional[float] = None  # normalized screen distance: 0..1
    boss_visible: bool = False
    lightning_immune_visible: bool = False
    under_attack: bool = False
    loot_visible: bool = False
    loot_score: Optional[float] = None
    confidence: float = 0.0


@dataclass(frozen=True)
class TacticalDecision:
    action: str
    skill: Optional[str] = None
    reason: str = ""
    requires_target: bool = False


class JavazonTactics:
    """Priority-based, readable combat policy; thresholds are configurable."""

    def __init__(self, config=None):
        config = config or {}
        self.health_potion_at = float(config.get("health_potion_at", 0.35))
        self.mana_potion_at = float(config.get("mana_potion_at", 0.20))
        self.retreat_at = float(config.get("retreat_at", 0.22))
        self.group_size = int(config.get("group_size", 3))
        self.close_distance = float(config.get("close_distance", 0.12))
        self.loot_min_score = float(config.get("loot_min_score", 0.7))
        self.min_confidence = float(config.get("min_confidence", 0.75))

    def decide(self, scene: CombatSnapshot) -> TacticalDecision:
        if scene.confidence < self.min_confidence:
            return TacticalDecision("wait", reason="Observation trop incertaine")
        if scene.health is None or not 0 <= scene.health <= 1:
            return TacticalDecision("wait", reason="Vie non reconnue")
        if scene.mana is None or not 0 <= scene.mana <= 1:
            return TacticalDecision("wait", reason="Mana non reconnu")

        # Survival has priority over damage and loot.
        if scene.health <= self.retreat_at and scene.under_attack:
            return TacticalDecision("retreat", reason="Danger critique : décrocher")
        if scene.health <= self.health_potion_at:
            return TacticalDecision("health_potion", reason="Vie basse")
        if scene.mana <= self.mana_potion_at and scene.enemy_count:
            return TacticalDecision("mana_potion", reason="Mana bas pendant le combat")

        enemies = scene.enemy_count
        if enemies is None or enemies < 0:
            return TacticalDecision("wait", reason="Ennemis non reconnus")

        if enemies:
            if scene.nearest_enemy is not None and scene.nearest_enemy <= self.close_distance and scene.under_attack:
                return TacticalDecision("reposition", reason="Ennemis trop proches : Hit and Run")
            if scene.boss_visible or enemies == 1:
                return TacticalDecision("attack", skill="charged_strike",
                                        reason="Cible isolée ou boss", requires_target=True)
            if enemies >= self.group_size and not scene.lightning_immune_visible:
                return TacticalDecision("attack", skill="lightning_fury",
                                        reason="Groupe : Lightning Fury", requires_target=True)
            if scene.lightning_immune_visible:
                return TacticalDecision("reposition", reason="Immunité foudre détectée : éviter l'engagement")
            return TacticalDecision("attack", skill="lightning_fury",
                                    reason="Éliminer les ennemis à distance", requires_target=True)

        if scene.loot_visible and scene.loot_score is not None and scene.loot_score >= self.loot_min_score:
            return TacticalDecision("loot", reason="Butin jugé intéressant", requires_target=True)
        return TacticalDecision("explore", reason="Zone calme : poursuivre l'exploration")


def snapshot_from_dict(data):
    """Build a snapshot from a plain dict (useful for perception adapters and tests)."""
    return CombatSnapshot(**data)
