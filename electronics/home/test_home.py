"""Optical profile, LED current, mounting clearance and approach budget."""

import math
import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from profile_optical import SOURCE, optical

sys.path.insert(0, str(SOURCE.parent))
from pen_profile import trial


def overrun(v, latency=0.020, decel=250, steps_per_mm=80):
    """One step reserve, a latency allowance and an assumed physical deceleration."""
    return v * latency + v**2 / (2 * decel) + 1 / steps_per_mm


class Home(unittest.TestCase):
    def test_pin(self):
        text = SOURCE.read_text()
        for candidate in [text, trial(text), trial(text, up=1359, down=1652)]:
            orig = yaml.safe_load(candidate)
            pin = orig["axes"]["x"]["motor0"]
            self.assertEqual(pin["limit_neg_pin"], "gpio.34:low")
            pin["limit_neg_pin"] = "gpio.34:high"
            self.assertEqual(yaml.safe_load(optical(candidate)), orig)
        for bad in [
            optical(text),
            text + text,
            text.replace("gpio.34", "gpio.36"),
            text.replace("600", "800"),
            SOURCE.with_name("config.yaml").read_text(),
        ]:
            with self.assertRaises(ValueError):
                optical(bad)

    def test_motion(self):
        axis = yaml.safe_load(optical(SOURCE.read_text()))["axes"]["x"]
        h = axis["homing"]
        motor = axis["motor0"]
        self.assertFalse(motor["hard_limits"] or h["positive_direction"])
        self.assertTrue(axis["soft_limits"])
        self.assertEqual(
            (motor["pulloff_mm"], h["mpos_mm"], axis["max_travel_mm"]), (2, 2, 260)
        )
        self.assertEqual(h["settle_ms"], 300)
        for rate, d in [
            (h["seek_mm_per_min"], 0.4125),
            (h["feed_mm_per_min"], 0.047),
            (axis["max_rate_mm_per_min"], 4.0125),
        ]:
            self.assertAlmostEqual(
                overrun(
                    rate / 60,
                    decel=axis["acceleration_mm_per_sec2"],
                    steps_per_mm=axis["steps_per_mm"],
                ),
                d,
            )
        self.assertLess(overrun(10), 0.5)
        self.assertGreater(overrun(10, latency=0.04), 0.5)
        self.assertGreater(overrun(10, decel=100), 0.5)

    def test_fork(self):
        # 25 C screening assumptions. Verify current and voltage levels on hardware.
        imin = (3.25 - 1.6) / (82 * 1.01)
        imax = (3.35 - 1) / (82 * 0.99)
        self.assertTrue(0.0199 < imin < imax < 0.029)
        self.assertLess(imax * 1.60, 0.100)
        self.assertLess(imax**2 * 82 * 1.01, 0.070)
        self.assertLess(3.35 / 9900, 0.00034)
        self.assertAlmostEqual(-math.log(1 - 0.75) * 10000 * 100e-9, 0.001386, places=6)
        # 3 mm minimum gap. Require <=1.3 blade and <=0.4 assembled centre error.
        self.assertAlmostEqual((3.0 - 1.3) / 2 - 0.4, 0.45)


if __name__ == "__main__":
    unittest.main()
