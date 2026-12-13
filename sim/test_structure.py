import unittest

from sim.structure import beam, shaft


class Beam(unittest.TestCase):
    def test_midpoint(self):
        L = 300
        self.assertAlmostEqual(
            beam(L / 2, [(L / 2, 10)], L, 12000), 10 * L**3 / (48 * 12000)
        )
        self.assertAlmostEqual(
            beam(L / 2, [], L, 12000, 0.01), 5 * 0.01 * L**4 / (384 * 12000)
        )

    def test_overhang(self):
        forces = [(360, 10)]
        self.assertEqual(beam(0, forces, 345, 5000), 0)
        self.assertAlmostEqual(beam(345, forces, 345, 5000), 0)
        self.assertLess(beam(150, forces, 345, 5000), 0)

    def test_symmetry(self):
        a = shaft(belt=0)
        self.assertAlmostEqual(a["left"]["down_mm"], a["right"]["down_mm"])
        self.assertAlmostEqual(
            a["twist_delta_mm"] / shaft(10)["twist_delta_mm"], (10 / 8) ** 4
        )
