"""Geometry, contact extremes, incorrect loading attempts and selection."""

import sys
import unittest
from math import cos, radians, tan
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from centre import model as m
from centre import slack


def volume(a, b):
    return a.val().intersect(b.val()).Volume()


class Guide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.part = m.guide()
        cls.panel = m.box(130, 200, -40, -36, 0, 94).cut(
            m.box(120, 156, -41, -35, 52, 59)
        )

    def test_choose(self):
        self.assertEqual(m.choice(295.1), 295.5)
        self.assertEqual(m.choice(297), 297)
        with self.assertRaises(ValueError):
            m.choice(299.1)
        with self.assertRaises(ValueError):
            m.limit(299, 297.8)
        with self.assertRaises(ValueError):
            slack.study(thickness=4.4)

    def test_fit(self):
        for width in (295, 297, 299):
            g = m.guide(width)
            page = m.box(138, width / 2, -180, 10, 54.3, 54.4)
            self.assertAlmostEqual(g.val().distance(page.val()), 0.4)
            self.assertGreater(volume(g, page.translate((0.6, 0, 0))), 0)
            self.assertAlmostEqual(volume(g, self.panel), 0)
        self.assertGreater(
            volume(self.part, m.box(138, 149.5, -180, -10, 54.3, 54.4)), 0
        )

    def test_retention(self):
        for y, z in ((-5, m.LIFT), (0, m.LIFT), (0, 0)):
            self.assertAlmostEqual(
                volume(self.part.translate((0, y, z)), self.panel), 0
            )
        for y, z in ((-1, 0), (-1, 1), (0, 2.6)):
            self.assertGreater(volume(self.part.translate((0, y, z)), self.panel), 0)

    def test_seating(self):
        for g in slack.contacts(self.part):
            self.assertAlmostEqual(volume(g, self.panel), 0, places=5)
            self.assertLess(g.val().distance(self.panel.val()), 1e-5)
        row = slack.study()
        self.assertGreater(row["lip_above_page_mm"], 1.3)
        self.assertLess(row["splay_per_side_mm"], 0.91)
        self.assertGreater(row["splay_per_side_mm"], 0.88)
        self.assertLess(slack.study(jaw=4.1)["splay_per_side_mm"], 0.31)

    def test_skew(self):
        a = radians(m.limit(297, 297.8))
        self.assertAlmostEqual(297 / cos(a) + 105 * tan(a), 297.8)
        self.assertLess(a, radians(0.44))
        self.assertGreater(m.limit(295, 299.8), 2)

    def test_swept_arm(self):
        from release import twist
        from rig import AXLE, PIVOT, lever
        from sweep import prove

        # Both hands are mirror images about X=0. Cover the moving arm on
        # the tight side of the wing. Broaden the
        # obstacle to include the off-axis contact poses.
        arm = lever().val()
        stop = m.box(147.8, 187, -165, -34.3, 8, m.TOP).val()
        checks = prove(
            lambda a: twist(arm, a, PIVOT, AXLE),
            stop,
            radians(62),
            0.0,
            5.0,
            "arm / wing",
        )
        self.assertGreater(checks, 0)
        # The very tight Y projection occurs on the rounded lower corner.
        # Even the front edge of that R4 arc stays behind the hook.
        from math import atan, degrees

        mid = twist(arm, degrees(atan(3 / 57)), PIVOT, AXLE)
        self.assertGreater(mid.BoundingBox().ymin + 34.3, 0.22)
        self.assertGreater(arm.distance(self.part.val()), 0.65)
