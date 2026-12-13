"""Run with PYTHONPATH=cad:. python -m unittest hand_lever.test_lever."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from hand_lever import model as m
from hand_lever.audit import grip_centre, table
from rig import block


class Lever(unittest.TestCase):
    def test_loading_requires_centre(self):
        for opts in (
            {"angle": 1, "x": 0.01, "keys": False},
            {"lift": 0},
            {"tool": True, "keys": False},
            {"angle": 31},
            {"angle": -1},
        ):
            with self.assertRaises(ValueError):
                m.build(**opts)

    def test_direction_and_table(self):
        self.assertLess(grip_centre(0)[1], m.r.Z)
        self.assertGreater(grip_centre(m.OPEN)[1], m.r.Z)
        self.assertGreater(m.r.handle().val().distance(table().val()), 27.5)

    def test_tool_stop(self):
        tool = m.pusher().val()
        b = tool.BoundingBox()
        self.assertAlmostEqual(b.ymax, m.TIP)
        self.assertAlmostEqual(b.ymax + 40, 28)
        face = block(0, -38, 76.5, 300, 4, 35).val()
        self.assertAlmostEqual(tool.distance(face), 3.3)
        self.assertAlmostEqual(tool.translate((0, 4, 0)).distance(face), 0)
        self.assertGreater(tool.translate((0, 4.2, 0)).intersect(face).Volume(), 0)

    def test_two_cams(self):
        calc = m.r.simulate()
        self.assertGreater(calc["heavy"]["angle_reserve_deg"], 1)
        self.assertGreater(calc["heavy"]["end_open_Nmm"], 0)
        self.assertLess(calc["nominal"]["end_open_Nmm"], 0)
        faults = calc["fault_tests"]
        self.assertGreater(faults["late"]["cams"][1]["wheel_lift_mm"], 2)
        for key, row in faults.items():
            self.assertEqual(row["clearance_screen"], key == "fully_open")
