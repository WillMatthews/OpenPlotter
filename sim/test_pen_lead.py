import unittest
from math import pi

from pen_lead import Loop, voltage


class Lead(unittest.TestCase):
    def test_travel(self):
        trial = Loop()
        for i in range(-132, 131):
            lower, upper = trial.legs(i / 1000)
            self.assertGreaterEqual(min(lower, upper), 0.018)
            self.assertAlmostEqual(lower + upper + pi * trial.radius, trial.length)
            self.assertAlmostEqual(upper - lower, i / 1000 + 0.007)
        for x in [-0.133, 0.131]:
            with self.assertRaises(ValueError):
                trial.legs(x)
        with self.assertRaises(ValueError):
            Loop(straight=0.05).legs(0.13)

    def test_span(self):
        trial = Loop()
        self.assertAlmostEqual(trial.sag(0.13, supported=True), 0.014, places=5)
        self.assertGreater(trial.sag(0.13, supported=False), 2 * trial.radius)
        self.assertAlmostEqual(
            trial.sag(0.13, supported=True)
            / Loop(thickness=0.0002).sag(0.13, supported=True),
            0.125,
        )

    def test_power(self):
        self.assertGreater(voltage(0.8, 0.8), 4.8)
        self.assertLess(voltage(0.8, 0.8, supply=5.0), 4.8)
        with self.assertRaises(ValueError):
            voltage(-1, 0.8)

    def test_bend_at_ends_and_midspan(self):
        from pen_elastica import solve

        for x in (-0.132, 0, 0.13):
            case = Loop()
            p = solve(case, x, n=48)
            self.assertAlmostEqual(p.x[-1], case.moving + x)
            self.assertAlmostEqual(p.z[-1], 0.038)
            self.assertGreater(p.z.min(), -0.000101)
            self.assertLess(p.z.max(), 0.074)
            self.assertGreater(p.z.max(), 0.038)
            self.assertGreater(p.radius, 0.015)
            self.assertGreater(p.x.min(), -0.159)
            self.assertLess(p.x.max(), 0.159)
