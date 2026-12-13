import unittest
from math import dist, sqrt
from pathlib import Path
from unittest.mock import patch

from openplotter.calibration import pattern
from openplotter.job import prepare, program
from openplotter.stream import Controller
from openplotter.virtual import PARK, VirtualLink, run

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "two-pens.svg"
PARK_XY = "G53 G1 X2 Y0 F2400"
DRAIN = "G4 P0"


class VirtualTests(unittest.TestCase):
    def test_svg_to_real_sender(self):
        with patch(
            "socket.create_connection", side_effect=AssertionError("network connection")
        ):
            for layer in prepare(EXAMPLE):
                lines, ink, _ = program(layer)
                result = run(lines, chunk=1)
                self.assertEqual(result.position, PARK)
                self.assertEqual(result.status[-1], "<Idle|MPos:2.000,0.000,4.000>")
                self.assertAlmostEqual(
                    ink, sum(dist(m.start, m.end) for m in result.moves if m.drawing)
                )
                self.assertAlmostEqual(
                    result.seconds, sum(m.seconds for m in result.moves)
                )
                self.assertGreater(result.stalls, 0)
                self.assertEqual(result.peak_depth, 15)
                for m in result.moves:
                    self.assertEqual(m.at(0), m.start)
                    self.assertEqual(m.at(m.seconds), m.end)
                    for a, s, b in zip(m.start, m.at(m.seconds * 0.5), m.end):
                        self.assertTrue(min(a, b) <= s <= max(a, b))
                    self.assertEqual(m.drawing, m.start[2] == m.end[2] == 0)

    def test_acceleration_and_coast(self):
        result = run(["G53 G1 X102 F600", PARK_XY, DRAIN])
        a, b = result.moves
        self.assertEqual(a.acceleration, 250)
        self.assertEqual(a.peak, 10)
        self.assertAlmostEqual(a.seconds, 10.04)
        self.assertAlmostEqual(a.at(0.02)[0], 2.05)
        self.assertAlmostEqual(a.at(a.seconds - 0.02)[0], 101.95)
        self.assertAlmostEqual(a.at(a.seconds / 2)[0], 52)
        self.assertEqual((a.exit, b.entry), (0, 0))
        self.assertIn("<Run|MPos:51.800,0.000,4.000>", result.status)

    def test_triangle_and_rate_limit(self):
        result = run(
            ["G53 G1 Y1 F2400", "G53 G1 Y0 F2400", "G53 G1 X102 F6000", PARK_XY, DRAIN]
        )
        a, _, b, _ = result.moves
        self.assertAlmostEqual(a.peak, sqrt(200))
        self.assertAlmostEqual(a.seconds, 2 / sqrt(200))
        self.assertEqual(b.peak, 40)

    def test_finite_lookahead(self):
        lines = ["G53 G1 X50 F1200", "G53 G1 X100 F1200", PARK_XY, DRAIN]
        fast = run(lines, capacity=2)
        slow = run(lines, capacity=1)
        self.assertEqual(fast.moves[0].exit, 20)
        self.assertEqual(fast.moves[1].entry, 20)
        self.assertEqual(slow.moves[0].exit, 0)
        self.assertGreater(slow.seconds, fast.seconds)
        self.assertEqual((fast.stalls, slow.stalls), (1, 2))

    def test_long_dwell_barrier(self):
        lines = ["G53 G1 X262 Y195 F1200", "G53 G1 X2 Y0 F1200"] * 8
        result = run([*lines, "G4 P0.10"])
        self.assertEqual(result.stalls, 1)
        self.assertEqual(len(result.moves), 17)
        self.assertGreater(len(result.status), 45)
        self.assertAlmostEqual(result.moves[-1].seconds, 0.1)
        self.assertGreater(result.seconds, 260)

    def test_calibration_contacts(self):
        result = run([*program(pattern())[0], "M2"])
        contacts = [m for m in result.moves if m.drawing and m.start == m.end]
        self.assertEqual(len(contacts), 148)
        self.assertTrue(all(m.seconds == 0.08 for m in contacts))

    def test_rejected_lines_and_park(self):
        for cmd in (
            "G53 G1 X1 F2400",
            "G53 G1 Y195.001 F2400",
            "G53 G1 Z4.1 F200",
            "G53 G1 Xnan F1200",
            "G53 G1 Y50 F0",
            "G4 P-1",
            "G91",
        ):
            with (
                self.subTest(cmd=cmd),
                self.assertRaisesRegex(RuntimeError, "error: line 1"),
            ):
                run([cmd])
        with self.assertRaisesRegex(RuntimeError, "home and load"):
            run(["G53 G1 X150 F2400", DRAIN])

    def test_fault_does_not_replay(self):
        for fault, exception in (
            ("alarm", RuntimeError),
            ("error", RuntimeError),
            ("reset", RuntimeError),
            ("disconnect", ConnectionError),
            ("timeout", TimeoutError),
        ):
            with self.subTest(fault=fault):
                link = VirtualLink(fault=fault, fault_at=2)
                with self.assertRaises(exception):
                    Controller(link, clock=link).send(["G21 G90 G94", PARK_XY, DRAIN])
                self.assertEqual(link.lines, 2)
        with self.assertRaisesRegex(ValueError, "beyond"):
            run([PARK_XY], fault="alarm", fault_at=2)
