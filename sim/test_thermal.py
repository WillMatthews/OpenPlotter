"""Conservation, analytic and regression checks for the thermal screening network."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

import numpy as np

from sim import thermal as th


class Physics(unittest.TestCase):
    def test_analytic_resistor_capacitor(self):
        # One independent 2 W load per node through 0.25 W/K to room.
        # Compare a step with the closed-form backward Euler solution and
        # the steady result with the 8 K rise from Ohm's thermal analogy.
        cfg = th.Inputs(inlet_free=0)
        k = np.eye(th.N) * 0.25
        p = np.full(th.N, 2.0)
        z = np.zeros(th.N)
        initial = np.full(th.N, 3.0)
        new, _ = th._step(cfg, k, p, z, initial, 5)
        np.testing.assert_allclose(new, 8 - 5 / (1 + 5 * 0.25 / th.C))
        steady, _ = th._step(cfg, k, p, z, initial)
        np.testing.assert_allclose(steady, 8)

    def test_thermal_paths_and_rest(self):
        cfg = th.Inputs()
        k = th.conductance(cfg)
        np.testing.assert_allclose(k, k.T)
        self.assertTrue((np.linalg.eigvalsh(k) > 0).all())
        self.assertTrue((th.C > 0).all())
        self.assertAlmostEqual(k.sum(), 1.22 + 0.55 + 0.13)
        z = np.zeros(th.N)
        at_rest, flow = th._step(cfg, k, z, z, z, 5)
        np.testing.assert_array_equal(at_rest, z)
        self.assertEqual(flow, 0)

    def test_steady_balance_including_advection(self):
        cfg = th.Inputs(hold_ratio=0.75, fan_l_s=0.1)
        duty = th.mean_duty()
        rise = th.steady_state(cfg, duty) - cfg.ambient_c
        q, slope = th.sources(cfg, duty)
        g = (
            th.airflow_l_s(cfg, (rise[th.LOW] + rise[th.HIGH]) / 2)
            * 0.001
            * th.AIR_HEAT
        )
        output = th.conductance(cfg) @ rise
        output[th.LOW] += g * rise[th.LOW]
        output[th.HIGH] += g * (rise[th.HIGH] - rise[th.LOW])
        np.testing.assert_allclose(output, q + slope * rise, atol=1e-8)

    def test_vent_geometry(self):
        self.assertAlmostEqual(th.INLET * 1e6, 850.389, places=3)
        self.assertAlmostEqual(th.ROOF * 1e6, 5170.606, places=3)
        self.assertEqual(th.airflow_l_s(th.Inputs(), 0), 0)
        self.assertEqual(th.airflow_l_s(th.Inputs(inlet_free=0), 10), 0)
        self.assertEqual(th.airflow_l_s(th.Inputs(outlet_free=0), 10), 0)
        flow = th.airflow_l_s(th.Inputs(), 10)
        self.assertGreater(flow, th.airflow_l_s(th.Inputs(), 5))
        self.assertAlmostEqual(
            flow / 2, th.airflow_l_s(th.Inputs(inlet_free=0.5, outlet_free=0.5), 10)
        )

    def test_motor_power(self):
        cfg = th.Inputs(ambient_c=25, current_a=0.6, hold_ratio=0.5)
        index = th.NODE["x_winding"]
        q, slope = th.sources(cfg, th.DUTIES["active"])
        self.assertAlmostEqual(q[index], 2 * 0.6**2 * 2.3)
        self.assertGreater(slope[index], 0)
        idle, _ = th.sources(cfg, th.DUTIES["idle"])
        self.assertAlmostEqual(idle[index], q[index] / 4)
        mixed, _ = th.sources(cfg, th.Duty(0.5, 0.4, 0.1, 0.1))
        self.assertAlmostEqual(mixed[index], (q[index] + idle[index]) / 2)

    def test_tmc_reference_fit(self):
        index = th.NODE["y_driver"]
        for amps, temp, target in ((1, 70, 1.4), (1.4, 90, 2.8)):
            cfg = th.Inputs(current_a=amps)
            q, slope = th.sources(cfg, th.DUTIES["active"])
            self.assertAlmostEqual(
                q[index] + slope[index] * (temp - cfg.ambient_c), target, delta=0.02
            )

    def test_no_accessories(self):
        cfg = th.Inputs(accessories=False, servo_hold_a=0)
        q, _ = th.sources(cfg, th.DUTIES["feed"])
        for node in ("buck", "pen", "transport"):
            self.assertEqual(q[th.NODE[node]], 0)

    def test_sample_and_phase_boundaries(self):
        result, trace = th.run_case(
            th.Inputs(), (("feed", 7), ("idle", 9)), dt_s=4, sample_s=7
        )
        self.assertEqual([s["time_s"] for s in trace], [0, 7, 14, 16])
        self.assertEqual([s["mode"] for s in trace], ["feed", "feed", "idle", "idle"])
        self.assertEqual(result["end_c"], trace[-1]["temperatures_c"])

    def test_reject_bad_inputs(self):
        for kwargs in (
            {"ambient_c": float("nan")},
            {"hold_ratio": 1.1},
            {"driver": "?"},
            {"inlet_free": -0.01},
            {"efficiency": 0},
            {"driver_cooling": 0},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                th.Inputs(**kwargs)
        with self.assertRaises(ValueError):
            th.Duty(0.2, 0.5, 0.8, 2)
        for kwargs in (
            {"schedule": ()},
            {"schedule": (("other", 1),)},
            {"dt_s": 0},
            {"sample_s": float("inf")},
            {"schedule": (("draw", -1),)},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                th.run_case(th.Inputs(), **kwargs)


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = th.simulate()
        cls.cases = cls.report["cases"]

    def test_balance_all_cases(self):
        for name, case in self.cases.items():
            with self.subTest(name=name):
                j = case["energy_j"]
                self.assertAlmostEqual(
                    j["input"],
                    j["structure_to_room"] + j["ventilation"] + j["stored"],
                    delta=1e-4,
                )
                self.assertGreater(j["stored"], 0)
                self.assertEqual(case["duration_s"], 7200)
        self.assertEqual(self.cases["blocked"]["energy_j"]["ventilation"], 0)
        self.assertGreater(self.cases["batch"]["energy_j"]["ventilation"], 0)

    def test_trace_and_convergence(self):
        trace = self.report["nominal_trace"]
        self.assertEqual([r["time_s"] for r in trace], list(range(0, 7201, 30)))
        self.assertEqual(trace[-1]["temperatures_c"], self.cases["batch"]["end_c"])
        self.assertLess(max(self.report["convergence_max_abs_c"].values()), 0.02)
        steady = th.steady_state(th.Inputs(), th.mean_duty())
        np.testing.assert_allclose(
            [self.cases["batch"]["mean_load_steady_c"][n] for n in th.NODE],
            steady,
            atol=5.1e-5,
        )

    def test_scenario_directions(self):
        def peak(name, node="y_mount"):
            return self.cases[name]["peak_c"][node]

        self.assertLess(peak("lower_current"), peak("batch"))
        self.assertLess(peak("reduced_hold"), peak("idle"))
        self.assertLess(peak("batch", "lower_air"), peak("blocked", "lower_air"))
        self.assertLess(peak("batch"), peak("hot_shelf"))
        self.assertIn("y_mount", self.cases["batch"]["review_crossings_s"])
        self.assertNotIn("y_mount", self.cases["lower_current"]["review_crossings_s"])

    def test_export(self):
        with TemporaryDirectory() as d:
            dest = Path(d)
            th.write_report(self.report, dest)
            self.assertEqual(
                json.loads((dest / "thermal.json").read_text()), self.report
            )
            for chart in ("transient", "sensitivity"):
                root = ElementTree.parse(dest / f"thermal-{chart}.svg").getroot()
                self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")


if __name__ == "__main__":
    unittest.main()
