"""Offline receiver trial regression checks. Run from the project root."""

import unittest
from math import isclose

from cad.exit_trial import fit, load


class Trial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load.report()

    def test_stack(self):
        parts = fit.trim(0)
        fit.check({k: (p, "", None) for k, p in parts.items()})
        self.assertAlmostEqual(parts["seatL"].val().BoundingBox().xmin, -170.5)
        self.assertAlmostEqual(parts["spacer2"].val().BoundingBox().xmax, 167.5)
        self.assertAlmostEqual(parts["weight"].val().Center().x, -36)
        self.assertTrue(
            all(p.val().BoundingBox().zlen <= 5.90001 for p in parts.values())
        )

    def test_retains_original_pocket_result(self):
        result = self.data["aluminium"]
        self.assertAlmostEqual(result["free"]["mass_g"], 69.66347, 4)
        self.assertTrue(result["free"]["closes_and_pulls"])
        for case in ("binding", "unequal"):
            self.assertFalse(result[case]["closes_and_pulls"])
        self.assertFalse(self.data["empty brass"]["binding"]["closes_and_pulls"])

    def test_reserve(self):
        selected = self.data["trimmed"]
        for case in ("free", "binding", "unequal", "combined"):
            self.assertTrue(selected[case]["closes_and_pulls"])
        self.assertTrue(self.data["light_stock_combined"]["closes_and_pulls"])
        self.assertFalse(selected["tight idlers"]["closes_and_pulls"])
        self.assertGreater(
            selected["binding"]["peak_cam_n_mm"],
            self.data["aluminium"]["binding"]["peak_cam_n_mm"],
        )
        self.assertGreater(selected["flex_mm"]["sensor_gap"], 0.8)
        self.assertLess(selected["flex_mm"]["lower_centre"], 0.45)

    def test_single_central_force(self):
        beam = load.deflection([(0, 3)], 100, 500000)
        self.assertAlmostEqual(beam(-100), 0)
        self.assertAlmostEqual(beam(100), 0)
        self.assertTrue(isclose(beam(0), 3 * 200**3 / (48 * 500000)))

    def test_slow_servo_still_fails(self):
        self.assertTrue(self.data["fixture"]["1"]["fits"])
        self.assertFalse(self.data["fixture"]["0.55"]["fits"])


if __name__ == "__main__":
    unittest.main()
