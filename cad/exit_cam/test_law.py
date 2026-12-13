"""Continuous profile identities and controller timing stress cases."""

import unittest
from math import cos, hypot, radians, sin

from cad.exit_cam import law


class Cam(unittest.TestCase):
    def test_support(self):
        for k in range(3601):
            a = k / 10
            h, d, r = law.support(a)
            y, z = law.point(a)
            self.assertGreaterEqual(r, 2.2 - 1e-8)
            self.assertAlmostEqual(h, y * sin(radians(a)) + z * cos(radians(a)))
            self.assertAlmostEqual(h + law.support(a + 180)[0], 11.4)
            self.assertLessEqual(hypot(y, z), 8.5 + 1e-8)
            self.assertLessEqual(abs(d), 4.2 + 1e-8)
            bottom = 80.1 - law.support(a + 180)[0]
            self.assertGreaterEqual(bottom - (70 + law.rise(a)), 1.6 - 1e-8)

    def test_flat_endpoints(self):
        for a in (-10, 0, 10):
            self.assertEqual(law.rise(a), 0)
            self.assertEqual(law.rise(a + 140), 5)
        self.assertAlmostEqual(law.rise(law.SERVICE), 2.2)
        self.assertAlmostEqual(law.rise(70), 2.2)

    def test_derivative(self):
        for degree in range(11, 130):
            numer = (
                law.support(degree + 0.001)[0] - law.support(degree - 0.001)[0]
            ) / radians(0.002)
            self.assertAlmostEqual(numer, law.support(degree)[1], places=6)

    def test_lever(self):
        for mu in (0.2, 0.4):
            peak = max(
                d + mu * h + 0.3
                for h, d, _ in (law.support(t / 10) for t in range(1401))
            )
            self.assertAlmostEqual(peak, law.lever(mu), places=5)

    def test_servo_timing(self):
        for factor, gap in ((0.55, 180), (0.45, -40)):
            _, m = law.size("trimmed", "binding", factor, series=True)
            self.assertEqual(m["margin_ms"], gap)
            self.assertEqual(m["fits"], gap > 0)
