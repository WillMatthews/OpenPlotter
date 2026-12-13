"""Tests of the gear profiles, shaft geometry and assumed stand datum."""

import unittest

import sector
from actuators import MOUNTS, anchors, driven, driver, stand
from rig import check


class Sector(unittest.TestCase):
    def test_motion(self):
        self.assertEqual(sector.pinion_angle(30) - sector.pinion_angle(0), 120)
        self.assertGreater(sector.calculations()["contact_ratio"], 1.6)
        for dx in (-0.2, 0, 0.2):
            self.assertFalse(sector.screen(dx, step=0.1)["interference"])
        self.assertTrue(sector.screen(-0.4)["interference"])
        self.assertTrue(sector.screen(0, thin=-0.1)["interference"])

    def test_pieces(self):
        for part in (driver(), driven()):
            self.assertEqual(len(part.solids().vals()), 1)
            self.assertTrue(part.val().isValid())
        check({n: (stand(n), "grey", None) for n in MOUNTS})
        for n in MOUNTS:
            self.assertAlmostEqual(stand(n).val().BoundingBox().zmin, -17)
            for x, y in anchors(n):
                self.assertGreaterEqual(y, -31)
                self.assertGreater(x, -295)
                self.assertLess(x, -229)
                self.assertFalse(stand(n).val().isInside((x, y, -13)))
