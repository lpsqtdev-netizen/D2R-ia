import unittest
from d2r_agent.decision import PotionPolicy

class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.hud = {"calibrated": True,
                    "health": {"ratio": 0.2, "valid": True},
                    "mana": {"ratio": 0.7, "valid": True}}

    def test_disabled_by_default(self):
        policy = PotionPolicy({"enabled": False})
        self.assertEqual(policy.decide(self.hud, now=10).action, "none")

    def test_invalid_hud_fails_closed(self):
        policy = PotionPolicy({"enabled": True})
        self.hud["health"]["valid"] = False
        self.assertEqual(policy.decide(self.hud, now=10).action, "none")

    def test_health_potion_when_low(self):
        policy = PotionPolicy({"enabled": True, "health_threshold": 0.3,
                               "health_key": "1", "cooldown_seconds": 2})
        decision = policy.decide(self.hud, now=10)
        self.assertEqual(decision.action, "health_potion")
        self.assertEqual(decision.key, "1")

    def test_cooldown_prevents_repeat(self):
        policy = PotionPolicy({"enabled": True, "health_threshold": 0.3,
                               "cooldown_seconds": 2})
        policy.decide(self.hud, now=10)
        self.assertEqual(policy.decide(self.hud, now=11).action, "none")

    def test_uncalibrated_hud_fails_closed(self):
        policy = PotionPolicy({"enabled": True})
        self.hud["calibrated"] = False
        self.assertEqual(policy.decide(self.hud, now=10).action, "none")

if __name__ == "__main__":
    unittest.main()
