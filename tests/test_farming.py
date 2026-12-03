import json
import tempfile
import unittest
from pathlib import Path
from d2r_agent.farming import load_knowledge, rank_areas, score_area, WEIGHTS

class FarmingTests(unittest.TestCase):
    def test_build_and_area_profile_match(self):
        build, areas = load_knowledge()
        self.assertEqual(build["id"], areas["profile_id"])
        self.assertEqual(build["skills"]["lightning_fury"]["role"], "primary_area")
        self.assertEqual(build["skills"]["charged_strike"]["role"], "single_target")
        self.assertNotEqual(build["skills"]["lightning_strike"]["role"], "synergy")
        self.assertNotEqual(build["skills"]["power_strike"]["role"], "synergy")

    def test_all_objectives_return_sorted_areas(self):
        for objective in WEIGHTS:
            ranked = rank_areas(objective)
            self.assertGreaterEqual(len(ranked), 5)
            scores = [item["score"] for item in ranked]
            self.assertEqual(scores, sorted(scores, reverse=True))

    def test_cow_level_ranks_high_for_general(self):
        ranked = rank_areas("general")
        self.assertEqual(ranked[0]["id"], "secret_cow_level")

    def test_unknown_objective_rejected(self):
        with self.assertRaises(ValueError):
            score_area({"density": 3}, "magic")

    def test_missing_data_is_not_silently_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.json"
            p.write_text(json.dumps({"areas": [{"id": "x"}]}))
            with self.assertRaises(KeyError):
                rank_areas("general", p)

if __name__ == "__main__":
    unittest.main()
