"""Check the MKS profile, switch reach and first approach assumptions."""

import math
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad"))
from hand_home import model as h

from electronics.home.test_home import overrun
from firmware.pen_profile import trial


def voltage(pullup, series=470, source=3.3):
    return source * series / (pullup + series)


class Contact(unittest.TestCase):
    def test_profile(self):
        source = (ROOT / "firmware/config.yaml").read_text()
        for text in (source, trial(source)):
            profile = yaml.safe_load(text)
            self.assertEqual(profile["board"], "MKS-DLC32 V2.1")
            axis = profile["axes"]["x"]
            home = axis["homing"]
            motor = axis["motor0"]
            self.assertEqual(motor["limit_neg_pin"], "gpio.36:low")
            self.assertFalse(motor["hard_limits"] or home["positive_direction"])
            self.assertTrue(axis["soft_limits"])
            self.assertEqual(home["mpos_mm"], 2)
            self.assertEqual(h.TRIP + motor["pulloff_mm"], -130)
            self.assertEqual(axis["max_travel_mm"], 260)
            self.assertEqual(home["settle_ms"], 300)
            for rate, d in [
                (home["seek_mm_per_min"], 0.4125),
                (home["feed_mm_per_min"], 0.047),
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

    def test_margin(self):
        self.assertAlmostEqual(h.TRIP - h.LO - 0.1 - 0.5, 0.4)
        self.assertGreater(overrun(10, latency=0.040), 0.50)
        self.assertGreater(overrun(10, decel=100), 0.50)
        self.assertLess(overrun(10), 0.50)
        self.assertAlmostEqual(h.extension(h.TRIP - 0.1 - 0.5, h.ADJUST) - h.FULL, 0.55)
        self.assertAlmostEqual(h.extension(h.LO, h.ADJUST) - h.FULL, 0.15)

    def test_travel(self):
        for a in [-h.ADJUST, 0, h.ADJUST]:
            self.assertAlmostEqual(h.extension(h.TRIP + a, a), h.MAKE)
            self.assertAlmostEqual(h.extension(-131.25 + a, a), h.FREE)
            self.assertAlmostEqual(h.extension(-130, a), h.FREE)
            self.assertAlmostEqual(h.extension(h.TRIP + a - 0.50, a) - h.FULL, 1.15)
        for x, a in [(h.LO - 0.01, 0), (h.HI + 0.01, 0), (h.LO, 0.501), (math.nan, 0)]:
            with self.assertRaises(ValueError):
                h.build(x, a)

    def test_collision_regression(self):
        from motion import bearing_block

        case = h.build()["home_switch"][0].val()
        block = bearing_block().translate((h.TRIP, 0, 0)).val()
        self.assertAlmostEqual(block.distance(case), 0.60)
        # A plunger aimed at the exact plate centre makes its housing foul the guide block.
        centered = case.translate((0, 0.75, 0))
        self.assertGreater(block.intersect(centered).Volume(), 1)

    def test_resistor(self):
        self.assertAlmostEqual(voltage(4700), 0.30)
        self.assertGreater(voltage(1000), 0.4)
        self.assertLess(3.6 / (470 * 0.99), 0.010)
        self.assertGreater(3.0 / (47000 + 470 * 1.01), 50e-6)
        self.assertLess(3.3 / (100000 + 470), 50e-6)


if __name__ == "__main__":
    unittest.main()
