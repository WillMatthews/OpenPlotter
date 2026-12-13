"""The same sheet retains backlash, wheel phase and bias during colour changes."""

import unittest
from base64 import b64decode
from dataclasses import replace

import numpy as np
from openplotter.job import Layer

from sim.ink_view.__main__ import analyse, demo, plan, render


class Ink(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = analyse(demo())

    def test_overlay(self):
        cases = self.case["cases"]
        self.assertEqual(cases["reference"]["repeat"], 0)
        self.assertLess(cases["mismatch"]["repeat"], 0.01)
        self.assertGreater(cases["mismatch"]["metrics"]["max_error_mm"], 0.2)
        self.assertGreater(cases["loose"]["repeat"], 0.05)
        for key in cases:
            self.assertEqual(cases[key]["metrics"]["valid_grip"], key != "weak_grip")
        self.assertIsNotNone(cases["slow_lift"]["firstMiss"])
        self.assertIsNone(cases["trial"]["firstMiss"])

    def test_bias_survives_park(self):
        a, b = self.case["cases"]["trial"]["park"]
        self.assertGreater(a, 0)
        self.assertGreater(b, a)
        self.assertAlmostEqual(
            self.case["cases"]["trial"]["repeat"], b - a, delta=0.0002
        )

    def test_buffers(self):
        n = self.case["n"]
        base = np.frombuffer(b64decode(self.case["base"]), dtype="<f4").reshape(5, n)
        self.assertEqual(base[-1, 0], 0)
        self.assertEqual(base[-1, -1], 1)
        for c in self.case["cases"].values():
            self.assertEqual(len(b64decode(c["data"])), 4 * n * 4)
            self.assertEqual(base[3, c["peak"]], 1)
        self.assertNotIn("__DATA__", render(self.case))

    def test_different_strokes_are_not_repeats(self):
        line = Layer(1, "#122334", [[(0, 0), (100, 100)]])
        other = replace(line, number=2, paths=[[(0, 0), (100, 101)]])
        for layers in ([line], [line, other]):
            self.assertIsNone(analyse(layers)["cases"]["trial"]["repeat"])

    def test_invalid(self):
        for dt in (0, 0.5, float("nan")):
            with self.assertRaises(ValueError):
                plan(demo(), dt)
        with self.assertRaises(ValueError):
            plan([replace(demo()[0], color="</script>")], 0.01)
