import unittest
from math import ceil, floor

from firmware.transport_control import EdgeBounds
from sim.edge_light import THRESHOLD, edge_pair, sensitivity, spot
from sim.feeder_trial import Bench


def transact(left, right, lag, bounds):
    bench = Bench(4096, receiver="pocket", edge_bounds=bounds)
    bench.start()
    bench.until("edges")

    def inject(rig, beat, reply):
        dt = rig.now - rig.pick - 14685
        rig.frame.update(
            edge_left=dt >= (left - lag / 2) / 0.02,
            edge_right=dt >= (right + lag / 2) / 0.02,
        )
        return beat, reply

    while bench.unit.state in ("edges", "register"):
        bench.scan(inject)
    return bench.unit.state, bench.unit.fault


def band(mm):
    return floor(1000 * mm) - 5, ceil(1000 * mm) + 5


class Optics(unittest.TestCase):
    def test_resolution(self):
        field = spot()
        self.assertAlmostEqual(field.trip(), spot(n=800).trip(), places=5)
        self.assertLess(field.trip(), -0.5)
        self.assertAlmostEqual(
            field.trip(threshold=0.35 * field.current[-1]), 0, places=6
        )
        self.assertIsNone(field.trip(gain=0.25))
        self.assertIsNone(spot(0.8).trip())
        with self.assertRaises(ValueError):
            field.trip(leak=THRESHOLD)

    def test_true_skew_hidden_by_different_photocurrents(self):
        field = spot()
        left, right = field.trip(gain=0.8), field.trip(gain=1.2)
        self.assertEqual(edge_pair(left, right, 0.32)["result"], "accepted")
        self.assertEqual(transact(left, right, 0.32, None)[0], "load_grip")
        bounds = EdgeBounds(band(left), band(right), max_mm_s=22)
        state, fault = transact(left, right, 0.32, bounds)
        self.assertEqual(state, "held")
        self.assertIn("uncertain registration", fault)

    def test_matched_pair(self):
        offset = spot(2).trip()
        bounds = EdgeBounds(band(offset), band(offset), max_mm_s=22)
        self.assertEqual(transact(offset, offset, 0.08, bounds)[0], "load_grip")
        self.assertEqual(transact(offset, offset, 0.32, bounds)[0], "held")

    def test_boundary(self):
        self.assertEqual(sensitivity(4)["skew_pass"], 25)
        self.assertEqual(sensitivity(2)["straight_pass"], 64)
        self.assertEqual(edge_pair(None, 0)["result"], "missing")
