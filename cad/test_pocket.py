import itertools
import json
import unittest
from math import hypot

import basket
import fabric
import transport


class Pocket(unittest.TestCase):
    def test_pattern(self):
        self.assertAlmostEqual(fabric.BODY + 20, 635.5, delta=0.05)
        self.assertAlmostEqual(fabric.suspension(), 4, delta=0.05)
        for angle in (-0.04, 0, 0.09):
            x, z, u, w = fabric.sling(angle)
            self.assertAlmostEqual(hypot(x, z), fabric.REAR)
            self.assertAlmostEqual(hypot(u - x, w - z), fabric.FLOOR)
            self.assertAlmostEqual(hypot(u - fabric.MOUTH, w), fabric.FRONT)
        self.assertAlmostEqual(fabric.equilibrium()["depth_mm"], 284)
        self.assertGreater(
            fabric.equilibrium(4)["angle_deg"], fabric.equilibrium(1)["angle_deg"]
        )

    def test_load(self):
        result = fabric.report()
        json.dumps(result, allow_nan=False)
        self.assertGreater(result["full"]["weight_n"], result["empty"]["weight_n"])
        self.assertAlmostEqual(result["full"]["page_g"], 49.896)
        self.assertLess(result["heavy"]["rod_heavy"]["centred_mm"], 0.45)
        self.assertEqual(result["entry"]["long_grain"]["passes"], 9)
        self.assertLess(result["entry"]["short_grain"]["passes"], 9)
        self.assertLess(basket.clearance(210, 15), 0)

    def test_receiver(self):
        result = transport.simulate(10, receiver="pocket", ring_picker=True)
        self.assertTrue(result["ok"])
        self.assertEqual(result["completed"], 10)
        events = [e for e in result["events"] if e["sheet"] == 10]
        self.assertFalse(
            any("wing" in e["event"] or "support" in e["event"] for e in events)
        )
        self.assertEqual(
            [e["event"] for e in events[-5:]],
            [
                "exit raised",
                "drop beam broken",
                "drop beam clear",
                "sheet seated",
                "pocket ready",
            ],
        )
        self.assertEqual(events[-4]["lead_z"], -166)
        self.assertEqual(events[-3]["tail_z"], -166)
        self.assertEqual(events[-1]["lead_z"], -390)
        self.assertEqual(events[-1]["tail_z"], -180)
        self.assertLess(
            next(e for e in events if e["event"] == "turnaround")["lead_z"], -10
        )
        self.assertGreater(result["sheets"][0]["insertion_mm"], 20)
        self.assertTrue(
            all(a["t_s"] <= b["t_s"] for a, b in itertools.pairwise(events))
        )

    def test_faults(self):
        for name in transport.POCKET_FAULTS:
            with self.subTest(name=name):
                run = transport.simulate(
                    3, receiver="pocket", fault=name, fault_sheet=2
                )
                self.assertFalse(run["ok"])
                self.assertEqual(run["completed"], 1)
        for opts in (
            {"receiver": "box"},
            {"receiver": "pocket", "fault": "stuck-support"},
            {"receiver": "wings", "fault": "no-seat"},
            {"receiver": "pocket", "curl": 0.5},
        ):
            with self.assertRaises(ValueError):
                transport.simulate(**opts)
