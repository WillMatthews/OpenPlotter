"""Offline regression checks. Use run.py for fresh KiCad and SPICE execution."""

import json
import math
import unittest
from pathlib import Path

from electronics.motion.current import rail, stage
from electronics.power.power import crossing

from .netlist import Board

DATA = json.loads(Path(__file__).with_name("results.json").read_text())


class Validation(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(len(DATA["boards"]), 11)
        self.assertEqual(DATA["experiments"], 61)

    def test_changed_passive(self):
        board = Board.__new__(Board)
        board.name = "fixture"
        board.values = {"R1": "0R20", "C1": "2u2 16V"}
        board.nets = {
            (ref, str(i)): node
            for ref in board.values
            for i, node in enumerate(["SENSE", "GND"], 1)
        }
        self.assertEqual(board.part("R1", "GND", "SENSE"), 0.2)
        self.assertAlmostEqual(board.part("C1", "GND", "SENSE"), 2.2e-6, places=12)
        board.nets["R1", "1"] = "OTHER"
        with self.assertRaises(ValueError):
            board.part("R1", "GND", "SENSE")

    def test_pilot(self):
        c = DATA["controls"]
        for key, top in [("A", 8660), ("B", 8660), ("X", 24000), ("BUS", 30000)]:
            for corner, value in zip(["low", "nom", "high"], crossing(top)):
                self.assertAlmostEqual(c["pilot_" + key][corner], value, delta=0.0001)
        self.assertAlmostEqual(c["delay"]["mid_s"], 0.22 * math.log(2), delta=0.00001)

    def test_motors(self):
        c = DATA["controls"]
        for axis in "XY":
            self.assertAlmostEqual(c[axis]["vref"], stage()["reference_v"], places=5)
            for phase in "AB":
                self.assertAlmostEqual(
                    c[axis][phase + "_rms"], stage()["run_rms_a"], places=5
                )
        for name in ("PICK", "SEPARATE", "RELAY", "EXIT"):
            self.assertLess(c[name]["shunt_max_w"], 0.5)
            self.assertGreater(c[name]["trip_min_a"], 0.7)

    def test_disconnected_bus(self):
        for board, initial in [("lean", 24), ("motion", 12.6)]:
            for rpm in [0, 300]:
                name = f"{board}_{rpm}_"
                expected = rail(0.63, initial, rpm)["unclamped_v"]
                self.assertAlmostEqual(
                    DATA["shutdown"][name + "ideal"]["final_v"], expected, delta=0.005
                )
                self.assertLess(DATA["shutdown"][name + "loss"]["peak_v"], expected)

    def test_lead(self):
        r = DATA["rails"]
        self.assertAlmostEqual(r["hand"]["held_v"], 5 - 0.218 * 0.8)
        self.assertLess(r["hand"]["min_v"], 4.8)
        self.assertLess(r["lean"]["min_v"], 4.8)
        self.assertGreater(r["hand_low_r"]["min_v"], 4.8)
        self.assertGreater(r["motion_fast"]["max_v"], 5.3)
        for name in ("motion_local", "hand_trim"):
            for suffix in ("", "_L200", "_L1000"):
                self.assertGreater(r[name + suffix]["min_v"], 4.8)
                self.assertLess(r[name + suffix]["max_v"], 5.3)
        self.assertLess(r["hand_local_dip"]["min_v"], 4.8)

    def test_restart_margin(self):
        r = DATA["rails"]
        trip = DATA["controls"]["pilot_B"]["high"]
        durations = []
        for n in [1, 2, 4]:
            name = f"roller_{n}_dip"
            self.assertGreater(r[name + "200"]["tap_v"], trip)
            self.assertLess(r[name + "350"]["tap_v"], trip)
            self.assertGreater(r[name + "350"]["min_v"], 4.5)
            durations.append(r[name + "350"]["below_s"])
        self.assertTrue(0 < durations[0] < durations[1] < durations[2] < 0.0002)

    def test_optical(self):
        o = DATA["optics"]
        self.assertLess(o["rx_assert"]["nominal_ua"], o["rx_clear"]["nominal_ua"])
        self.assertGreater(
            o["reflect_assert"]["nominal_ua"], o["reflect_clear"]["nominal_ua"]
        )
        self.assertLess(o["rx_clear"]["nominal_ua"], 1.21)
        self.assertGreater(o["rx_clear"]["max_ua"], 1.21)
        self.assertAlmostEqual(
            o["analog"]["settle_s"], 6000 * 10e-9 * math.log(100), delta=1e-6
        )
        self.assertAlmostEqual(o["analog"]["lit_v"], 1.65 - 0.5, places=5)

    def test_cables(self):
        for name, pair in DATA["bus"].items():
            if name.endswith("_50") or name == "transfer_100":
                self.assertLess(max(pair.values()), 120)
            else:
                self.assertGreater(pair["leaf_ns"], 120)
