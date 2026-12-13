import unittest
from math import radians, sin
from pathlib import Path

from firmware.pen_profile import trial


class ServoTrial(unittest.TestCase):
    def test_preserve_everything_except_output_range(self):
        for path in ("motion.yaml", "config.yaml"):
            source = (
                Path(__file__).resolve().parents[1] / "firmware" / path
            ).read_text()
            changed = trial(source).split("\n", 1)[1]
            self.assertEqual(
                changed.replace("1658", "1350").replace("1362", "1650"), source
            )
            self.assertIn("min_pulse_us: 1658", changed)
            self.assertIn("max_pulse_us: 1362", changed)
            with self.assertRaises(ValueError):
                trial(changed)
            with self.assertRaises(ValueError):
                trial(source + source)

    def test_reject_wrong_sense_or_overtravel(self):
        for down, up in [
            (1350, 1650),
            (1661, 1362),
            (1658, 1339),
            (1500, 1500),
            (1658.5, 1362),
        ]:
            with self.assertRaisesRegex(ValueError, "shorter"):
                trial("", down=down, up=up)

    def test_nominal_tip(self):
        def tip(pulse):
            return 2 + 8.05 * sin(radians((1500 - pulse) / 10))

        self.assertTrue(-0.25 < tip(1658) < -0.15)
        self.assertTrue(3.9 < tip(1362) < 4)
