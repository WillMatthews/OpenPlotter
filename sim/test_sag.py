import unittest

from sim.sag import Stock, plate, strip


class Gravity(unittest.TestCase):
    def test_beam(self):
        s = Stock(nu=0)
        L = 0.10
        exact = 1000 * 5 * s.weight * L**4 / (384 * s.rigidity()[0])
        self.assertAlmostEqual(
            plate(100, 50, s, nx=40, ny=12, root=False)["sag_mm"] / exact, 1, places=2
        )
        self.assertAlmostEqual(strip(100, s)["sag_mm"] / exact, 1, places=2)

    def test_grid(self):
        coarse = plate()["sag_mm"]
        fine = plate(nx=96, ny=64)["sag_mm"]
        self.assertLess(abs(coarse - fine), 0.6)

    def test_equilibrium(self):
        self.assertIsNone(strip(244)["sag_mm"])
        self.assertLess(strip(192)["sag_mm"], 45)
        self.assertIsNone(strip(192, Stock(ex=1.8))["sag_mm"])

    def test_rigidity(self):
        self.assertAlmostEqual(
            plate(stock=Stock(thickness=0.206))["sag_mm"] * 8,
            plate()["sag_mm"],
            places=5,
        )
