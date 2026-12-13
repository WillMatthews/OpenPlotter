import unittest
from pathlib import Path
from xml.etree import ElementTree

from sim.entry import captured, diagram, drop, lane, limits, reverse, trace
from sim.sag import Stock


class Entry(unittest.TestCase):
    def test_tip_solutions(self):
        self.assertAlmostEqual(drop(22)[0], 0.140155, places=5)
        self.assertAlmostEqual(drop(11)[0] * 16, drop(22)[0])
        self.assertEqual(drop(10, 0.004, 0.1, Stock(gsm=0)), (1.2, 0.14))
        with self.assertRaises(ValueError):
            drop(10, stock=Stock(thickness=0))

    def test_symmetric_lanes_and_gaps(self):
        for x in (0, 100, 132, 140, 148.5):
            self.assertEqual(lane(-x), lane(x))
        self.assertEqual(lane(100), (7.9, 2, 4, True))
        self.assertEqual(lane(140), (8, 5, 8, False))
        self.assertEqual(lane(148.5), (2, 2, 4, True))
        for x in (0, 132, 148.5):
            self.assertEqual(trace(x)["event"], "unsupported")
            self.assertIsNone(reverse(x))
            self.assertIsNone(captured(x))
        with self.assertRaises(ValueError):
            trace(149)
        with self.assertRaises(ValueError):
            trace(140, extended=True, tray=True)

    def test_pocket_reference_and_refinement(self):
        nominal = trace(140)
        self.assertAlmostEqual(nominal["upper_mm"], 0.70, places=2)
        self.assertAlmostEqual(nominal["attack_deg"], 16, delta=0.2)
        for x in (100, 140):
            for extended in (True, False):
                r = trace(x, 0.004, extended=extended)
                fine = trace(x, 0.004, extended=extended, steps=44000)
                self.assertAlmostEqual(r["attack_deg"], fine["attack_deg"], delta=0.05)
                self.assertEqual(r["event"], "roll" if extended else "steep")
        self.assertAlmostEqual(limits(140)["down_per_mm"], 0.00330, delta=2e-5)

    def test_upward_corner_bypasses_extension(self):
        for extended in (False, True):
            r = trace(140, -0.004, -0.2, extended=extended)
            self.assertEqual(r["event"], "upper interference")
            self.assertAlmostEqual(r["upper_mm"], -0.90, places=2)
            self.assertLess(r["s_mm"], 46)
            self.assertAlmostEqual(
                limits(140, extended=extended)["up_slope_at_004"], 0.08185, places=4
            )

    def test_square_wing_lip(self):
        for x in (100, 148.5):
            self.assertEqual(trace(x, tray=True)["event"], "over wing")
            self.assertEqual(trace(x, 0.004, tray=True)["event"], "wing lip")
            self.assertAlmostEqual(
                limits(x, tray=True)["down_per_mm"], (0.2 - drop(14)[0]) * 2 / 14**2
            )
            self.assertLess(reverse(x, tray=True), 0)

    def test_captured_and_loose_reversal(self):
        self.assertAlmostEqual(captured(140)["gravity_mm"], drop(22)[0] * 5 / 48)
        self.assertAlmostEqual(captured(140, 0.004, extended=True)["hold_mm"], 0.7)
        self.assertLess(captured(140, 0.004)["hold_mm"], 0.45)
        self.assertAlmostEqual(reverse(140, 0.004), -0.90815, places=4)
        self.assertLess(reverse(100), 0)
        self.assertGreater(reverse(140, 0.004, extended=True), 0.1)
        self.assertLess(reverse(100, 0.004, extended=True), 0.001)

    def test_checked_in_diagram(self):
        path = Path(__file__).resolve().parents[1] / "docs" / "entry.svg"
        svg = diagram()
        ElementTree.fromstring(svg)
        self.assertEqual(path.read_text(encoding="utf-8"), svg)
