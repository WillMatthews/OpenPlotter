"""Use the repository CAD environment and run from the repository root."""

import csv
import itertools
import math
import unittest
from runpy import run_path

from firmware.transport_io import POCKET_EXPANDER, POCKET_GPIO

from .check import STROKES, f, heights, normal, picker, preload, simulate, switches


class Limits(unittest.TestCase):
    def test_connectors(self):
        expected = {
            8: ("R", "relay", 1),
            9: ("E", "exit", 3),
            12: ("GL", "grit_left", 10),
            13: ("GR", "grit_right", 12),
        }
        with (f.HERE.parent / "loom/wires.csv").open() as handle:
            wires = {
                (r["source"], r["pad"]): (r["net"], r["wire class"])
                for r in csv.DictReader(handle)
            }
        parts = run_path(str(f.HERE.parent / "transport/design.py"))["PARTS"]
        for number in (*expected, 15):
            j = f"J{number}"
            nets = ["GND", "INDEX"]
            if number != 15:
                prefix, axis, first = expected[number]
                nets = ["GND", prefix + "_UP", prefix + "_DOWN"]
                for offset, direction in enumerate(("up", "down")):
                    self.assertEqual(
                        POCKET_EXPANDER[first + offset], axis + "_" + direction
                    )
            self.assertEqual(list(parts[j].nets), nets)
            for i, net in enumerate(nets, 1):
                self.assertEqual(wires["B." + j, str(i)], (net, "26-contact"))
                if i > 1:
                    pull = [
                        p.value for p in parts.values() if list(p.nets) == ["V3V3", net]
                    ]
                    self.assertEqual(pull, ["10k"])
        self.assertEqual(POCKET_GPIO[22], "index")

    def test_positions(self):
        for axis, span in STROKES.items():
            pairs = [switches(axis, t / span) for t in range(span + 1)]
            self.assertEqual(pairs[0], (False, True))
            self.assertEqual(pairs[-1], (True, False))
            self.assertNotIn((True, True), pairs)
            self.assertIn((False, False), pairs)
            self.assertEqual(sum(p != q for p, q in itertools.pairwise(pairs)), 2)
        # Critical limitation. A jam short of the peak can still assert UP.
        self.assertTrue(switches("grit", 0.6)[0])
        self.assertFalse(f.release.release_state(18, 30)["clearance_screen"])
        self.assertTrue(f.release.release_state(30, 30)["clearance_screen"])
        for n in range(601):
            t = f.release.lift_for(n / 20)
            self.assertLess(t, 5)
            self.assertGreater(min(heights(t)), 6.85)

    def test_index(self):
        for error in (-0.05, 0, 0.05):
            states = [picker(i / 10, error) for i in range(3600)]
            self.assertTrue(states[0] and states[-1])
            self.assertEqual(sum(i != j for i, j in itertools.pairwise(states)), 2)
            self.assertLess(states.index(False) / 10 / 2 * math.pi / 180, 0.90)
        # 0.1 mm mount shift can lose the nominal parked indication.
        self.assertFalse(picker(0, -0.1))

    def test_exit_load(self):
        self.assertLess(normal("aluminium", "free", assist=False)["R"][0], 0)
        self.assertAlmostEqual(preload(5), 1.2564)
        for option in ("aluminium", "trimmed"):
            for force in (0, 0.35):
                for n, reserve in normal(option, "free", button=force).values():
                    self.assertGreater(min(n, reserve), 0)
        self.assertLess(normal("aluminium", "binding")["L"][1], 0)
        self.assertLess(normal("trimmed", "binding", assist=False)["R"][1], 0)
        self.assertGreater(normal("trimmed", "binding")["R"][1], 0)
        self.assertLess(normal("trimmed", "tight idlers")["L"][1], 0)

    def test_slow_grip_false_permissive(self):
        # This is a counterexample to unattended operation. The controller
        # can pass with the arms up before either cam has passed its peak.
        def copy_arm_contacts(rig):
            for side in ("left", "right"):
                rig.frame["cam_" + side + "_locked"] = rig.frame["grit_" + side + "_up"]

        # Recreate the old information content by duplicating the arm contacts.
        result = simulate(inject=copy_arm_contacts, durations={"grit": 1600})
        edges = {state: t for t, state in result.transitions}
        cam = 30 * (edges["unindex"] - edges["load_release"] - 2) / 1600
        self.assertTrue(switches("grit", cam / 30)[0])
        self.assertFalse(f.release.release_state(cam, cam)["clearance_screen"])
        self.assertEqual(result.unit.completed, 1)

    def test_slow_cams(self):
        result = simulate(durations={"grit": 1600})
        edges = {state: t for t, state in result.transitions}
        for start, end in (("load_release", "unindex"), ("release", "outfeed")):
            self.assertGreaterEqual(edges[end] - edges[start], 1524)
        self.assertEqual(result.unit.completed, 1)

    def test_actuators(self):
        self.assertEqual(simulate().unit.completed, 1)
        self.assertIn("drop before release", simulate(drop=120).unit.fault)
        self.assertEqual(simulate(durations={"exit": 700}).unit.completed, 1)
        for state, wire, level in [
            ("load_release", "grit_left_up", False),
            ("load_grip", "grit_right_down", False),
            ("raise_relay", "relay_up", False),
            ("lower_relay", "relay_down", False),
            ("raise_exit", "exit_up", False),
            ("lower_exit", "exit_down", False),
            ("unindex", "index", True),
            ("index", "index", False),
            ("plot", "grit_left_up", True),
            ("plot", "grit_right_down", False),
        ]:

            def jam(bench, state=state, wire=wire, level=level):
                if bench.unit.state == state:
                    bench.frame[wire] = level

            result = simulate(inject=jam)
            self.assertEqual(result.unit.state, "held", wire)
            self.assertFalse(result.unit.intents())
            self.assertEqual(result.unit.completed, 0)
