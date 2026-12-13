import unittest
from math import pi

import auxiliary as a
import transport
import treads


class Drives(unittest.TestCase):
    def test_picker_wrap(self):
        p = treads.fit()
        self.assertAlmostEqual(
            p["centreline_mm"] * p["section_mm"] ** 2, pi * 17 * 4, places=6
        )
        self.assertAlmostEqual(p["core_mm"] + p["section_mm"], 10.0)
        self.assertTrue(0 < p["stretch"] < 0.04)
        self.assertGreater(p["full_radius_feed_mm"], 2 * 14)
        self.assertLess(p["full_radius_feed_mm"], 2 * pi * 10)

    def test_feed(self):
        first = transport.simulate(1)
        ring = transport.simulate(10, ring_picker=True)
        self.assertTrue(ring["ok"])
        self.assertGreater(
            ring["geometry"]["pickup_live_mm"], first["geometry"]["pickup_live_mm"]
        )
        self.assertEqual(transport.simulate(1)["geometry"], first["geometry"])
        miss = transport.simulate(1, ring_picker=True, feed_slip=0.7)
        self.assertEqual(miss["fault"], "pad not reached")

    def test_load(self):
        self.assertLess(a.dynamics()["relay"]["tube"]["roller_mm"], 0.08)
        self.assertAlmostEqual(
            a.bending(300, 0, 1)["centre_mm"], a.bending(300, 0, 1)["roller_mm"]
        )

    def test_key(self):
        socket = a.insert().val()
        motor = a.motor().val()
        self.assertAlmostEqual(motor.intersect(socket).Volume(), 0)
        self.assertGreater(
            motor.rotate((0, 0, 0), (1, 0, 0), 25).intersect(socket).Volume(), 0.01
        )
