"""Pickup trial checks, run as a module from repository root."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import feed_physics as fp
import feeder

from cad.pick_trial import fit
from cad.pick_trial import model as m


class Trial(unittest.TestCase):
    def test_jig_and_lip(self):
        for n in (1, 10):
            jig = fit.jig(n)
            self.assertEqual(fit.inspect(jig), [])
            nose = jig["shoe"].val().BoundingBox().zmin
            self.assertAlmostEqual(nose, 30 + 0.1 * n, places=5)
        gate = fit.gate().val()
        self.assertAlmostEqual(gate.BoundingBox().zmin, 119.5)
        one = fit.box(-148.5, 148.5, 240, 240.1, 116, 120).val()
        self.assertLess(one.intersect(gate).Volume(), 1e-7)
        self.assertAlmostEqual(240 + feeder.REST_GAP - gate.BoundingBox().ymax, 0.14)
        self.assertAlmostEqual(feeder.PICK_Z, 137)

    def test_trial_loads(self):
        self.assertAlmostEqual(m.station(1)["force"], 0.2088, 4)
        self.assertAlmostEqual(m.station(10)["force"], 0.2414, 4)
        self.assertLess(m.station(10, card=1)["root_mpa"], 115)
        self.assertGreater(m.station(1)["force"], m.station(1, park=True)["force"])
        self.assertGreater(m.station(1, leaf=m.Leaf(t=0.34))["force"], 0.27)
        self.assertLess(m.rail_sag(0.5), 0.002)
        self.assertGreater(m.rail_sag(0.5, depth=1.5, height=31.5), 0.4)
        for inputs in ({"n": 11}, {"n": -1}, {"n": 4, "t": float("nan")}):
            with self.assertRaises(ValueError):
                m.station(**inputs)

    def test_distinct_failures(self):
        positive, failures = m.check_pack()
        self.assertFalse(failures)
        self.assertAlmostEqual(positive["one_mm"], 0.03)
        self.assertEqual(m.check_pack(thick=0.106, thin=0.1)[1], [])
        for key, args in [
            ("one_mm", {"error": 0.05}),
            ("two_mm", {"thin": 0.075}),
            ("takeover_mm", {"relief": 0}),
            ("hold_n", {"mu_rest": 0.05}),
            ("pull_n", {"mu_roll": 0.40, "mu_page": 0.33}),
        ]:
            self.assertEqual(m.check_pack(**args)[1], [key])
        with self.assertRaises(ValueError):
            m.check_pack(runout=-0.1)

    def test_weighing(self):
        self.assertAlmostEqual(m.corrected_force(24, 1, 2.5), 0.21496, 5)
        base = [(0.21, 0.24, 0.21)] * 3
        self.assertFalse(m.screen_pair(base, base))
        for row, name in [
            ((0.21, 0.25, 0.19), "hysteresis"),
            ((0.21, 0.21, 0.21), "rate"),
            ((0.21, 0.28, 0.21), "load"),
        ]:
            self.assertIn("left " + name, m.screen_pair([row] * 3, base))
        self.assertIn("imbalance", m.screen_pair([(0.235, 0.265, 0.235)] * 3, base))
        self.assertIn(
            "right drift", m.screen_pair(base, base[:2] + [(0.23, 0.26, 0.23)])
        )
        for values in ((0, 1, 1), (float("nan"), 1, 1)):
            with self.assertRaises(ValueError):
                m.corrected_force(*values)
        for v in ([], base[:2], [(0.21, float("nan"), 0.21)] * 3):
            with self.assertRaises(ValueError):
                m.screen_pair(v, base)

    def test_live_separator_matters(self):
        for n in (1, 10):
            for mu in (0.25, 0.4):
                results = fp.analyse(
                    fp.Stock(
                        sheet_mu=mu,
                        pick_n=2 * m.station(n)["force"],
                        platen_n=2 * m.station(n, park=True)["force"],
                    )
                )
                self.assertIsNone(results["first_limit"])
                margins = results["margins_n"]
                self.assertGreater(margins["relay"], 1.2)
                self.assertGreater(margins["separator"], 0.6)
                self.assertEqual(margins["idle_separator"] < 0, mu == 0.4)
                if n == 10 and mu == 0.25:
                    self.assertAlmostEqual(margins["idle_separator"], 0.0255, 4)


if __name__ == "__main__":
    unittest.main()
