import io
import itertools
import unittest
from math import hypot
from pathlib import Path
from tempfile import TemporaryDirectory

from openplotter.job import Layer, prepare, program
from openplotter.stream import Controller

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "two-pens.svg"


class Link:
    def __init__(self, response):
        self.data = io.BytesIO(response)
        self.sent = []

    def settimeout(self, seconds):
        pass

    def recv(self, size):
        return self.data.read(size)

    def sendall(self, data):
        self.sent.append(data)


class Plot(unittest.TestCase):
    def test_registration(self):
        first, second = prepare(EXAMPLE)
        self.assertEqual(second, prepare(EXAMPLE, 2)[0])
        self.assertEqual(first.color, "#146886")
        self.assertEqual(second.color, "#f56223")
        self.assertEqual(max(x for x, y in first.paths[0]), 260)

    def test_small_circle_is_resampled_after_enlargement(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "small.svg"
            path.write_text(
                '<svg width="1mm" height="1mm" viewBox="0 0 1 1" xmlns="http://www.w3.org/2000/svg"><circle cx=".5" cy=".5" r=".4" stroke="red" fill="none"/></svg>'
            )
            line = prepare(path)[0].paths[0]
            self.assertGreater(len(line), 250)
            for a, b in itertools.pairwise(line):
                radius = hypot((a[0] + b[0]) / 2 - 130, (a[1] + b[1]) / 2 - 97.5)
                self.assertAlmostEqual(radius, 97.5, delta=0.012)

    def test_actual(self):
        points = prepare(EXAMPLE, fit=False)[0].paths[0]
        self.assertEqual(points[0], (85, 122.5))
        self.assertEqual(points[1], (175, 122.5))

    def test_origin_and_units(self):
        commands, ink, seconds = program(Layer(1, "black", [[(0, 0), (3, 4)]]))
        self.assertEqual(ink, 5)
        self.assertEqual(commands[:3], ["G21 G90 G94", "G53 G1 Z4 F2400", "G4 P0.080"])
        self.assertIn("G53 G1 Z0 F2400", commands)
        self.assertIn("G53 G1 X5.000 Y4.000 F1200", commands)
        self.assertEqual(commands[-2], "G53 G1 X2.000 Y0.000 F2400")
        self.assertGreater(seconds, 0)

    def test_bounds(self):
        for p in [(261, 0), (-1, 10), (0, 195.01), (float("nan"), 0)]:
            with self.assertRaises(ValueError):
                program(Layer(1, "black", [[(0, 0), p]]))

    def test_ack(self):
        link = Link(b"[MSG:INFO: ready]\r\nok\r\nok\n<Idle|MPos:2,0,4>\n")
        Controller(link).send(["G21", "G90"])
        self.assertEqual(link.sent, [b"G21\n", b"G90\n", b"?"])

    def test_stop(self):
        for response in (b"error:9\n", b"ALARM:1\n", b"", b"ok"):
            link = Link(response)
            with self.assertRaises((ConnectionError, RuntimeError)):
                Controller(link).send(["G21", "G90"])
            self.assertEqual(link.sent, [b"G21\n"])
