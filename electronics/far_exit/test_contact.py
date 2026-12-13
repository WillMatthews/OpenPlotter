"""Fit, tolerance and wiring assumptions independent of the sequence tests."""

import itertools
import unittest

from electronics.far_exit import hardware as h


def grounded(right, left, *, broken=False, short_left=False):
    return right and (left or short_left) and not broken


class Contact(unittest.TestCase):
    def test_series(self):
        for right, left in itertools.product([False, True], repeat=2):
            self.assertEqual(grounded(right, left), (right, left) == (True, True))
            self.assertFalse(grounded(right, left, broken=True))
        self.assertTrue(grounded(True, False, short_left=True))

    def test_fit_budget(self):
        nominal = h.tolerance()
        self.assertAlmostEqual(nominal["down_gap"], 4.02)
        self.assertAlmostEqual(nominal["rise_to_make"], 4.77)
        self.assertAlmostEqual(nominal["bottom_margin"], 1.42)
        for error, shift in itertools.product((-0.1, 0.1), (-0.05, 0.05)):
            row = h.tolerance(error, h.MAKE + shift, extra=0.15)
            self.assertGreater(row["make_margin"], 0.079)
            self.assertGreater(row["bottom_margin"], 1.169)
            self.assertGreater(row["down_gap"], 3.91)
            self.assertGreaterEqual(row["rise_to_make"], 4.619)
        self.assertLess(h.tolerance(0.25)["make_margin"], 0)
        self.assertLess(h.tolerance(-1.5)["bottom_margin"], 0)

    def test_flat(self):
        # Verify full face of plunger fits the printed carrier model.
        from feedback import bracket

        z = h.LOW + 5
        carrier = bracket().translate((-176.5, -61, 67.4)).val()
        for dx, dy in itertools.product((-0.5, 0.5), repeat=2):
            disk = h.old.cyl(h.X + dx, h.Y + dy, z - 0.1, z, 1.27).val()
            self.assertAlmostEqual(
                disk.intersect(carrier).Volume(), disk.Volume(), places=6
            )
        outside = h.old.cyl(-175.7, h.Y, z - 0.1, z, 1.27).val()
        self.assertAlmostEqual(outside.intersect(carrier).Volume(), 0)

    def test_pilots(self):
        # Use the uncut rear land shared by the pocket link and the original guide.
        link = h.cam.old.floor().mirror("YZ")
        seat = h.bracket().val()
        self.assertAlmostEqual(seat.distance(link.val()), 0)
        self.assertAlmostEqual(seat.intersect(link.val()).Volume(), 0)
        for z in h.HOLES:
            pilot = h.pilot(z).val()
            depth = 4.6 * pilot.intersect(link.val()).Volume() / pilot.Volume()
            self.assertAlmostEqual(depth, 4.3)
        self.assertFalse(
            h.old.compare(h.fasteners(), {"link": h.drilled(link).val(), "seat": seat})
        )
        slider = h.cam.old.slider().mirror("YZ").translate((0, 0, 5)).val()
        self.assertAlmostEqual(slider.distance(seat), 0.8)
        # The original foot reached 0.2 mm too far across the slide at its front edge.
        bad = h.old.box(-180.5, -176.3, -48.8, -41, 77.8, h.PLANE + 1.6).val()
        self.assertGreater(slider.intersect(bad).Volume(), 1)

    def test_upper_only(self):
        from feedback import bracket

        carrier = bracket().translate((-176.5, -61, 62.4)).val()
        down = h.parts(0)
        self.assertAlmostEqual(down["tip"].val().distance(carrier), 4.02)
        up = h.parts(5)
        self.assertAlmostEqual(
            up["tip"].val().distance(carrier.translate((0, 0, 5))), 0
        )
        self.assertFalse(h.old.compare(up, {}))
        with self.assertRaises(ValueError):
            h.parts(5.1)


if __name__ == "__main__":
    unittest.main()
