import unittest
from flexure import solve, analysis, THICK, WIDTH, SPAN


class Leaf(unittest.TestCase):
    def test_neutral(self):
        r = analysis(0.0)
        self.assertAlmostEqual(r["pair_force_n"], 0)
        self.assertAlmostEqual(r["shift_mm"], 0)

    def test_small_deflection(self):
        # Pair of clamped-guided leaves. Axial shortening uses cubic mode.
        result = analysis(0.1)
        self.assertAlmostEqual(
            result["pair_force_n"] / (2 * 193000 * WIDTH * THICK**3 * 0.1 / SPAN**3),
            1,
            places=4,
        )
        self.assertAlmostEqual(result["shift_mm"] / (0.6 * 0.1**2 / SPAN), 1, places=4)

    def test_reverse(self):
        forward = analysis(4)
        back = analysis(-4)
        self.assertAlmostEqual(forward["shift_mm"], back["shift_mm"])
        self.assertAlmostEqual(forward["pair_force_n"], -back["pair_force_n"])
        self.assertAlmostEqual(forward["root_stress_mpa"], back["root_stress_mpa"])
        self.assertLess(forward["shift_mm"], 0.5)

    def test_thickness(self):
        ratio = 0.06 / 0.05
        self.assertAlmostEqual(
            analysis(4, 0.06)["pair_force_n"] / analysis(4)["pair_force_n"], ratio**3
        )
        self.assertAlmostEqual(
            analysis(4, 0.06)["root_stress_mpa"] / analysis(4)["root_stress_mpa"], ratio
        )

    def test_end_conditions(self):
        for value in range(5):
            r = solve(value)
            self.assertAlmostEqual(r.y[0, 0], 0)
            self.assertAlmostEqual(r.y[0, -1], 0)
            self.assertAlmostEqual(r.y[3, -1], value)
