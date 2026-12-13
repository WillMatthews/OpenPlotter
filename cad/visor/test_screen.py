"""Bounding cases for thermal growth, flex and mounting geometry."""

import unittest

from visor import model
from visor.flex import Screen


class Flex(unittest.TestCase):
    def test_growth(self):
        p = Screen()
        self.assertAlmostEqual(p.mass, 0.1428)
        self.assertAlmostEqual(p.clearances(25)["end"], 2.23)
        self.assertAlmostEqual(p.clearances(-25)["engagement"], 5.73)
        self.assertLess(Screen(width=403).clearances(1)["end"], 0)
        with self.assertRaises(ValueError):
            Screen(thickness=0)

    def test_deflection(self):
        p = Screen()
        self.assertLess(Screen(thickness=3).gap(2, offset=1), 0)
        self.assertGreater(p.gap(2, offset=1), 4.6)
        self.assertGreater(Screen(thickness=4.5, modulus=2200).gap(2, offset=1), 3)
        self.assertAlmostEqual(p.frequency(), 23.2733, places=3)
        self.assertLess(p.arm()["mm"], 0.34)

    def test_shape(self):
        p = model.pieces()
        panel = p["visor"][0].val()
        b = panel.BoundingBox()
        self.assertEqual(
            (b.xlen, b.zlen, b.ylen), (model.WIDTH, model.HEIGHT, model.DEPTH)
        )
        self.assertAlmostEqual(b.ymax, -43.5)
        self.assertAlmostEqual(
            p["socketL"][0].val().Volume(), p["socketR"][0].val().Volume()
        )
        for key in ("socketL", "socketR"):
            obj = p[key][0].val()
            self.assertTrue(obj.isValid())
            for dx in (-1.5, 1.5):
                for dy in (-0.5, 0.5):
                    for dz in (0, 1.4):
                        self.assertLess(
                            obj.intersect(panel.translate((dx, dy, dz))).Volume(), 1e-6
                        )

    def test_early_mount_hit(self):
        lip = model.glass.parts()["lipR"][0].val()
        rejected = model.box(198.5, 204, -44, -8, 98.7, 105.8)
        self.assertGreater(rejected.val().intersect(lip).Volume(), 1)
        self.assertLess(model.support().val().intersect(lip).Volume(), 1e-6)
