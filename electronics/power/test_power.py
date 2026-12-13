"""Run locally with python3 electronics/power/test_power.py."""

import csv
import sys
import unittest
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import power


def table(path, key):
    with path.open() as f:
        return {row[key]: row for row in csv.DictReader(f)}


class Checks(unittest.TestCase):
    def test_hardware(self):
        for board, capsets in [
            ("motion", ["C8", "C16, C26"]),
            ("transport", ["C1, C2, C18, C19"]),
        ]:
            actual = table(power.HERE.parent / board / "fab" / "bom.csv", "Designator")
            for refs in capsets:
                self.assertEqual(
                    actual[refs]["Comment"],
                    "EEHZA1V101P" if refs == "C16, C26" else "16SEV470M8X10.5",
                )
        loom = table(power.HERE.parent / "loom" / "schedule.csv", "label")
        self.assertTrue({"PWR-X", "PWR-A", "PWR-B", "STOP"} <= loom.keys())

    def test_wiring(self):
        data = table(power.HERE / "pilot.csv", "node")
        points = [pt for r in data.values() for pt in r["connections"].split()]
        self.assertEqual(len(points), len(set(points)))
        for ref, n in [("U1", 8), ("U2", 14), ("U3", 14), ("U4", 14)]:
            for i in range(1, n + 1):
                pin = f"{ref}.{i}"
                self.assertEqual(
                    pin in points, pin not in ["U1.5", "U2.2", "U2.12", "U2.13"], pin
                )
        for ref, n, ends in [
            ("R", 24, "AB"),
            ("C", 9, "+-"),
            ("D", 8, "AK"),
            ("Q", 3, "GDS"),
        ]:
            for i in range(1, n + 1):
                for e in ends:
                    self.assertIn(f"{ref}{i}.{e}", points)
        for name, term in [("X12", "A.J1"), ("A5", "A.J2"), ("B5", "B.J3")]:
            self.assertIn(term + ".1", data[name]["connections"].split())
            self.assertIn(term + ".2", data["GND"]["connections"].split())
        self.assertEqual(
            set(data["STOP_REPORT_2"]["connections"].split()), {"B.J14.2", "K2.NO"}
        )

    def test_pilot_logic(self):
        # Resolve the physical net names at the numbered DIP pins. Model each
        # Schmitt section after crossing, and the two diode steering networks.
        table_rows = table(power.HERE / "pilot.csv", "node")
        net = {
            p: key
            for key, row in table_rows.items()
            for p in row["connections"].split()
        }
        for delayed, reset, *channels in product((False, True), repeat=6):
            state = {net["U3.3"]: delayed, net["U1.6"]: reset}
            for pin, high in zip((2, 1, 14, 13), channels, strict=True):
                node = net[f"U4.{pin}"]
                state[node] = state.get(node, True) and high

            def invert(pin, out, state=state):
                state[net[f"U3.{out}"]] = not state[net[f"U3.{pin}"]]

            def diode(ref, pull_high, state=state):
                a, k = net[f"D{ref}.A"], net[f"D{ref}.K"]
                if pull_high:
                    state[a] = state.get(a, True) and state[k]
                else:
                    state[k] = state.get(k, False) or state[a]

            invert(3, 4)
            invert(9, 8)
            diode(5, False)
            diode(6, False)
            invert(5, 6)
            diode(3, False)
            diode(7, True)
            diode(8, True)
            invert(11, 10)
            invert(13, 12)
            self.assertEqual(
                state[net["U2.4"]], reset or (delayed and not all(channels))
            )
            self.assertEqual(state[net["R19.A"]], delayed and all(channels))
        self.assertEqual(net["U1.7"], net["STOP.OUT"])
        self.assertEqual(net["D1.A"], net["STOP.OUT"])
        self.assertEqual(net["D1.K"], net["K1.A1"])

    def test_restart(self):
        for fault in [{"stop": True}, {"reset": True}] + [
            {"branches": [i != j for i in range(4)]} for j in range(4)
        ]:
            p = power.Interlock()
            self.assertFalse(p.tick(True, reset=True))
            self.assertFalse(p.tick(True))
            self.assertFalse(p.tick(False))
            self.assertTrue(p.tick(True))
            self.assertTrue(p.tick(False, settled=False, branches=[False] * 4))
            self.assertFalse(p.tick(True, **fault))
            self.assertFalse(p.tick(True))
            self.assertFalse(p.tick(False))
            self.assertTrue(p.tick(True))

    def test_droop(self):
        d = power.report()
        self.assertAlmostEqual(
            d["transport_V"]["relay_start_previous"], 4.786654, places=5
        )
        self.assertAlmostEqual(d["servo_V"]["wire_only"], 4.844)
        self.assertLess(d["servo_V"]["add_cap_only"], 4.8)
        self.assertGreater(power.pen(), 4.8)
        self.assertLess(power.pen(response_ms=0.5), 4.8)
        self.assertGreater(d["transport_V"]["two_at_once"], 4.5)
        self.assertLess(d["transport_V"]["four_at_once"], 4.5)
        self.assertGreater(d["loads"]["stress"]["source_A"], 4)
        self.assertLess(power.supply()["source_A"], 3)
        with self.assertRaises(ValueError):
            power.supply(res=5)
        self.assertLess(d["cold"]["combined"]["initial_A"], 4)
        self.assertGreater(d["cold"]["logic_ramp_A"]["10ms"], 3)
        self.assertLess(d["cold"]["logic_ramp_A"]["20ms"], 2)
        self.assertLess(d["cold"]["handover"]["step_A"], 5)
        self.assertGreater(d["cold"]["handover_high"]["step_A"], 5)

    def test_startup(self):
        self.assertTrue(power.precharge(0.15)["passes_bus"])
        self.assertFalse(power.precharge(0.50)["passes_bus"])
        self.assertGreater(power.precharge(0.25)["bypass_hard_step_A"], 5)
        self.assertLess(power.precharge(0.15)["bypass_hard_step_A"], 5)
        self.assertGreater(power.report()["delay_ms"][0], 50)
        self.assertLess(power.report()["delay_ms"][2], 500)

    def test_budget(self):
        self.assertEqual(power.compare(True)["complete"], 111.35)
        self.assertAlmostEqual(power.cost(False, "bench")["estimate_GBP"], 38.69)


if __name__ == "__main__":
    unittest.main()
