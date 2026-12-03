import unittest
from d2r_agent.vision import Detection, detections_summary


class VisionSummaryTests(unittest.TestCase):
    def test_summarizes_enemy_and_loot_boxes(self):
        detections = [
            Detection("monster", 0.91, (10, 10, 30, 30)),
            Detection("boss", 0.88, (40, 40, 80, 80)),
            Detection("item", 0.95, (100, 100, 120, 120)),
        ]
        result = detections_summary(detections, (200, 200, 3))
        self.assertEqual(result["enemy_count"], 2)
        self.assertTrue(result["boss_visible"])
        self.assertTrue(result["loot_visible"])
        self.assertIsNone(result["loot_score"])
        self.assertEqual(result["loot_confidence"], 0.95)
        self.assertGreater(result["confidence"], 0.8)

    def test_empty_detections_are_not_assumed_safe(self):
        result = detections_summary([], (200, 200, 3))
        self.assertIsNone(result["enemy_count"])
        self.assertEqual(result["confidence"], 0.0)

    def test_only_known_gameplay_labels_are_summarized(self):
        result = detections_summary(
            [Detection("npc", 0.9, (20, 20, 40, 40))], (100, 100, 3)
        )
        self.assertEqual(result["enemy_count"], 0)
        self.assertIsNone(result["loot_score"])


if __name__ == "__main__":
    unittest.main()
