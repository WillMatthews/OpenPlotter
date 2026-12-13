"""Use unittest discovery in this directory. Synthetic signals only."""

import itertools
import math
import unittest

from experiment import (
    BAR,
    CASES,
    CYCLES,
    DOT,
    GRIT,
    INDEX,
    LEG,
    MOUSE,
    RAMP,
    D,
    Scenario,
    at,
    distance,
    simulate,
)


class Surface(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {c.name: simulate(c) for c in CASES}

    def test_motion_and_positions(self):
        self.assertEqual(2 * CYCLES * D, 72000)
        for t in (0, RAMP, 0.7, LEG / 2):
            self.assertAlmostEqual(distance(t) + distance(LEG - t), D)
        self.assertAlmostEqual(at((0.32, 0), -GRIT), 0.32)
        self.assertAlmostEqual(at((0.23, -0.23), 0), 0)
        self.assertEqual(len(self.data["reference"][1]), 201)
        self.assertEqual(self.data["reference"][0]["mouse_range_mm"], 0)

    def test_gain_and_latency(self):
        self.assertEqual(self.data["common_scale"][0]["mouse_range_mm"], 0)
        self.assertGreater(self.data["common_scale"][0]["outbound_error_peak_mm"], 0.15)
        for name in ("directional", "directional_high_cpi"):
            q = self.data[name][0]
            self.assertEqual(q["grit_range_mm"], 0)
            self.assertAlmostEqual(q["mouse_range_mm"], 0.36, delta=q["count_mm"])
        lazy = self.data["latency"][0]
        self.assertGreater(lazy["cruise_error_peak_mm"], 0.25)
        self.assertLess(lazy["at_turn_error_peak_mm"], 0.05)
        self.assertEqual(lazy["mouse_range_mm"], 0)

    def test_references(self):
        left = self.data["left_slip"][0]
        self.assertAlmostEqual(left["dot_range_mm"], 0.32 * (1 + DOT / GRIT) / 2)
        self.assertEqual(left["coarse_dot_range_mm"], 0)
        self.assertEqual(left["shaft_range_mm"], 0)
        self.assertEqual(self.data["shaft"][0]["shaft_range_mm"], 0.32)
        mixed = self.data["opposed"][0]
        self.assertLess(mixed["mouse_range_mm"], 0.20)
        self.assertGreater(mixed["dot_range_mm"], 0.2)
        self.assertGreater(mixed["projected_dot_range_mm"], 0.2)
        self.assertAlmostEqual(mixed["surface_range_mm"], 0.23 * MOUSE / GRIT)

    def test_loss_and_masking(self):
        self.assertAlmostEqual(self.data["silent_loss"][0]["mouse_range_mm"], 0.3175)
        self.assertEqual(self.data["silent_loss"][0]["dot_range_mm"], 0)
        self.assertEqual(self.data["reported_loss"][0]["discard_from_cycle"], 43)
        for j, row in enumerate(self.data["reported_loss"][1]):
            self.assertEqual(row["gap_known"], j >= 43)
        hidden = self.data["masked_slip"][1][43]
        self.assertGreater(hidden["camera_L"], 0.30)
        self.assertLess(abs(hidden["mouse_L"]), 0.1)

    def test_index(self):
        spacings = [b - a for a, b in itertools.pairwise(INDEX)]
        self.assertEqual(len(set(spacings)), len(spacings))
        self.assertGreaterEqual(min(spacings), 16)
        self.assertGreater(INDEX[0] - 4, 1)
        self.assertLess(INDEX[-1] + 4, D - 1)
        self.assertLess(BAR + 8, GRIT - 5.5)
        for bad in (
            {"report_ms": 0},
            {"cpi": math.nan},
            {"lost": 1.5},
            {"slip": "bad"},
        ):
            with self.assertRaises(ValueError):
                Scenario("bad", **bad)


if __name__ == "__main__":
    unittest.main()
