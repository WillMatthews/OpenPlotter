"""Exercise bounded two-point registration including outboard corners."""

import unittest
from itertools import product
from math import atan, degrees

from cad.square.measure import screen


class Registration(unittest.TestCase):
    def test_yaw(self):
        self.assertAlmostEqual(
            screen(197.88, 198.12, 0)["yaw_deg"], degrees(atan(0.001))
        )
        self.assertAlmostEqual(
            screen(197.88, 198.12, 0)["edge_difference_bound_mm"], 0.297
        )

    def test_corner_interval(self):
        for x, y in product((197.88, 198, 198.03), repeat=2):
            cases = []
            for a, b, k in product((-0.04, 0.04), (-0.04, 0.04), (-148.5, 148.5)):
                cases.append(abs(x + a + (y + b - x - a) * (k + 120) / 240 - 198))
            self.assertAlmostEqual(
                max(cases), screen(x, y, 0.04)["corner_error_bound_mm"]
            )

    def test_common(self):
        r = screen(199, 199, 0, 208)
        self.assertFalse(r["max_loading_error_within_0.2_mm"])
        self.assertEqual(r["front_ink_margin_lower_mm"], 0)
        self.assertEqual(r["rear_grip_margin_lower_mm"], 2)
        self.assertEqual(r["edge_difference_bound_mm"], 0)

    def test_bad(self):
        for v in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                screen(198, 198, v)
