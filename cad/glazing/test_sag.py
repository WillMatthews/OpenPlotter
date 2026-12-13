"""Independent checks on the simply supported strip approximation."""

import unittest
from dataclasses import replace

from cad.glazing.sag import ORIGINAL, RAISED


class WindowTests(unittest.TestCase):
    def test_rigid_screen_misses_contact(self):
        self.assertAlmostEqual(ORIGINAL.deflection(), 1.041, places=3)
        self.assertLess(ORIGINAL.margin(), 0)
        self.assertGreater(RAISED.margin(), 2.4)

    def test_gravity_sheet_scaling(self):
        d = RAISED.deflection()
        self.assertAlmostEqual(replace(RAISED, span=178.5).deflection(), d / 16)
        self.assertAlmostEqual(replace(RAISED, depth=50).deflection(), d)
        self.assertAlmostEqual(RAISED.deflection(thickness=6), d / 4)
        self.assertAlmostEqual(RAISED.deflection(modulus=1605), 2 * d)

    def test_touch_can_foul(self):
        self.assertGreater(RAISED.margin(2.7, 2200, loss=0.5), 1)
        self.assertLess(RAISED.margin(force=2), 0)

    def test_bad_stock(self):
        for t, e in [(0, 3000), (3, -1)]:
            with self.assertRaises(ValueError):
                RAISED.margin(t, e)


class PlateTests(unittest.TestCase):
    def test_zero_poisson_recovers_beam(self):
        from cad.glazing.plate import profile

        for sag in profile(RAISED, [0, 25, 99], nu=0):
            self.assertAlmostEqual(sag, RAISED.deflection(), places=7)

    def test_free_edges_symmetric(self):
        from cad.glazing.plate import profile

        back, middle, front = profile(RAISED, [0, 49.5, 99])
        self.assertAlmostEqual(back, front)
        self.assertGreater(front, middle)
        self.assertAlmostEqual(front, 1.0271, places=4)

    def test_side_and_rear_restraints(self):
        from cad.glazing.plate import profile

        for x in (-179.5, 179.5):
            self.assertAlmostEqual(profile(ORIGINAL, [63], x=x)[0], 0)
        back, link = profile(ORIGINAL, [0, 82.599], hinge=True)
        self.assertAlmostEqual(back, 0)
        self.assertAlmostEqual(link, 0.1868, places=4)

    def test_series_converges(self):
        from cad.glazing.plate import profile

        for hinge in (False, True):
            for seat in (ORIGINAL, RAISED):
                for y in (0, 50, 82.6, seat.depth):
                    self.assertAlmostEqual(
                        profile(seat, [y], hinge)[0],
                        profile(seat, [y], hinge, terms=64)[0],
                        places=6,
                    )
