import unittest
import numpy as np
from d2r_agent.hud import HUDPerception, ROI

class HUDTests(unittest.TestCase):
    def test_roi_validation(self):
        with self.assertRaises(ValueError):
            ROI.from_dict({"x": 0.9, "y": 0.2, "width": 0.2, "height": 0.2})

    def test_red_and_blue_pixel_ratios(self):
        frame = np.zeros((100, 100, 3), dtype=np.uint8)
        frame[:, :50] = (0, 0, 255)
        frame[:, 50:] = (255, 0, 0)
        detector = HUDPerception({
            "health_roi": {"x": 0, "y": 0, "width": 0.5, "height": 1},
            "mana_roi": {"x": 0.5, "y": 0, "width": 0.5, "height": 1},
            "min_color_pixels": 100
        })
        result = detector.analyze(frame)
        self.assertTrue(result["health"]["valid"])
        self.assertTrue(result["mana"]["valid"])
        self.assertAlmostEqual(result["health"]["ratio"], 1.0)
        self.assertAlmostEqual(result["mana"]["ratio"], 1.0)

    def test_missing_roi_is_not_calibrated(self):
        detector = HUDPerception({})
        result = detector.analyze(np.zeros((10, 10, 3), dtype=np.uint8))
        self.assertFalse(result["calibrated"])
        self.assertFalse(result["health"]["valid"])

if __name__ == "__main__":
    unittest.main()
