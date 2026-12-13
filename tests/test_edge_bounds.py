import unittest

from firmware.transport_control import EdgeBounds, Transport
from sim.feeder_trial import Bench


class RegistrationBounds(unittest.TestCase):
    def test_invalid(self):
        for pair in ((5, 1), (True, 10), (-5.0, 10), (0, 1, 2), None):
            with self.assertRaises(ValueError):
                EdgeBounds(pair, (0, 20), max_mm_s=22)
        with self.assertRaises(ValueError):
            EdgeBounds((0, 0), (0, 0), max_mm_s=False)
        with self.assertRaises(ValueError):
            Transport(edge_bounds={})

    def test_uncertainty(self):
        b = EdgeBounds((-20, 20), (-20, 20), max_mm_s=20)
        self.assertEqual(b.skew_um(6), (-40, 200))
        self.assertTrue(b.accepts(6))
        self.assertTrue(b.accepts(-6))
        self.assertFalse(b.accepts(7))
        self.assertFalse(b.accepts(-7))
        self.assertFalse(EdgeBounds((-300, -290), (-300, -290), max_mm_s=22).accepts(0))

    def test_no_reacquisition(self):
        for advance in (0, 6):
            b = Bench()
            b.start()
            b.until("register")
            for _ in range(advance):
                b.scan()
            b.scan(lambda rig, beat, reply: (beat, rig.frame.update(edge_left=False)))
            self.assertEqual(b.unit.state, "held")
            self.assertIn("lost edge", b.unit.fault)
            self.assertFalse(b.unit.intents())


class Calibration(unittest.TestCase):
    def test_rounding_and_failures(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from sim.edge_trial import FIELDS, load

        with TemporaryDirectory() as root:
            path = Path(root) / "measure.csv"
            header = ",".join(FIELDS) + "\n"
            line = "a,0.0215,-0.0201,0.003,20\n"
            path.write_text(header + line + "b,-0.032,0.009,0.005,21\n")
            bounds, n = load(path, 22)
            self.assertEqual(n, 2)
            self.assertEqual(bounds.left, (-37, 25))
            self.assertEqual(bounds.right, (-24, 14))
            for bad in (
                header,
                header + line + line,
                header + line.replace("0.003", "0"),
                header + line.replace("0.003", "NaN"),
                header + line.replace(",20", ",23"),
            ):
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    load(path, 22)
