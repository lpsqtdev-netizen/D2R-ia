import unittest
from d2r_agent.tactics import CombatSnapshot, JavazonTactics


class TacticsTests(unittest.TestCase):
    def setUp(self):
        self.policy = JavazonTactics()
        self.base = dict(health=0.9, mana=0.8, enemy_count=0, confidence=0.95)

    def decide(self, **changes):
        return self.policy.decide(CombatSnapshot(**(self.base | changes)))

    def test_uncertain_scene_never_acts(self):
        result = self.decide(confidence=0.2, enemy_count=5)
        self.assertEqual(result.action, "wait")

    def test_critical_health_retreats_before_potion_or_attack(self):
        result = self.decide(health=0.1, under_attack=True, enemy_count=6)
        self.assertEqual(result.action, "retreat")

    def test_low_health_uses_potion_before_attack(self):
        result = self.decide(health=0.3, enemy_count=5)
        self.assertEqual(result.action, "health_potion")

    def test_group_uses_lightning_fury(self):
        result = self.decide(enemy_count=5)
        self.assertEqual((result.action, result.skill), ("attack", "lightning_fury"))

    def test_boss_uses_charged_strike(self):
        result = self.decide(enemy_count=1, boss_visible=True)
        self.assertEqual(result.skill, "charged_strike")

    def test_close_pressure_triggers_hit_and_run(self):
        result = self.decide(enemy_count=4, nearest_enemy=0.05, under_attack=True)
        self.assertEqual(result.action, "reposition")

    def test_lightning_immune_triggers_reposition(self):
        result = self.decide(enemy_count=4, lightning_immune_visible=True)
        self.assertEqual(result.action, "reposition")

    def test_only_valuable_loot_is_picked(self):
        self.assertEqual(self.decide(loot_visible=True, loot_score=0.2).action, "explore")
        self.assertEqual(self.decide(loot_visible=True, loot_score=0.9).action, "loot")


if __name__ == "__main__":
    unittest.main()
