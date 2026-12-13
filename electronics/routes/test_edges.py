import math
import unittest

from .edges import R, allowance, rise, screen


class EdgeStudy(unittest.TestCase):
    def test_equal_capacitances(self):
        ns = R * 70 * math.log(7 / 3) / 1000
        for split in (0.3, 0.55, 0.7):
            for value in rise(70, 70, split):
                self.assertAlmostEqual(value, ns)

    def test_split_endpoints(self):
        root, leaf = rise(30, 80, 0.3)
        self.assertAlmostEqual(root / leaf, 3 / 8)
        paired = rise(30, 80, 0.7)
        self.assertAlmostEqual(paired[0], paired[1])
        self.assertAlmostEqual((root + leaf) / 2, paired[0])

    def test_exit(self):
        self.assertAlmostEqual(screen(550, 100)[0], 145, places=1)
        self.assertGreater(screen(550, 100)[2], 150)
        self.assertLess(max(screen(550, 55, 5)), 120)
        self.assertGreater(screen(550, 56, 5)[0], 120)
        self.assertAlmostEqual(allowance(550, 5), 55.89, places=2)
        self.assertLess(allowance(550, 5), allowance(550))

    def test_bad_inputs(self):
        for x in (0, float("inf"), float("nan"), -5):
            with self.assertRaises(ValueError):
                screen(x, 50)
            with self.assertRaises(ValueError):
                rise(75, x, 0.5)
        with self.assertRaises(ValueError):
            rise(70, 50, 0.8)
