import unittest
from dataclasses import replace
from math import exp
from pathlib import Path

from openplotter.batch import load
from openplotter.job import program
from openplotter.virtual import run

from sim.aux_power import (
    Span,
    Supply,
    demand,
    simulate,
    study,
    thermal,
    timeline,
    voltage,
)


class Electrical(unittest.TestCase):
    def test_limits_and_invalid_inputs(self):
        self.assertAlmostEqual(Supply().available, 25 / 5.2)
        self.assertEqual(Supply(limit_a=3).available, 3)
        for invalid in (
            {"volts": float("nan")},
            {"capacitance_f": 0},
            {"efficiency": 1.1},
            {"hold_a": 0.4},
        ):
            with self.assertRaises(ValueError):
                Supply(**invalid)
        for spans in (
            [],
            [Span(0, "x", 0)],
            [Span(0, "x", 1, ("unknown",))],
            [Span(0, "x", 1, (), ("picker",))],
        ):
            with self.assertRaises(ValueError):
                simulate(spans)

    def test_step_and_recharge(self):
        cfg = Supply(
            volts=5,
            limit_a=2,
            path_ohm=0.1,
            esr_ohm=0.05,
            capacitance_f=0.001,
            response_s=0.0001,
        )
        low, debt = voltage(cfg, 1, 2, 0.01, 0)
        self.assertAlmostEqual(low, 5 - 0.2 - 0.05 - 0.1)
        self.assertAlmostEqual(debt, 0.0001)
        _, debt = voltage(cfg, 2, 1, 0.00005, debt)
        self.assertAlmostEqual(debt, 0.00005)
        _, debt = voltage(cfg, 1, 1, 0.00005, debt)
        self.assertAlmostEqual(debt, 0)
        low, debt = voltage(replace(cfg, response_s=0), 1, 2, 0.1, 0)
        self.assertAlmostEqual(low, 4.8)
        self.assertAlmostEqual(debt, 0)

    def test_surge_crosses_state_boundary(self):
        spans = [
            Span(1, s, t, ("picker",)) for s, t in (("first", 0.01), ("second", 0.09))
        ]
        blocks = list(demand(spans, Supply()))
        self.assertEqual([a["picker"] for _, _, a in blocks], [0.7, 0.7, 0.2])
        self.assertAlmostEqual(blocks[1][1], 0.03)
        result = simulate(iter(spans), Supply(motor_start_a=1.6))
        self.assertTrue(result["bridge_over_1a"])
        self.assertAlmostEqual(
            result["demand_wh"]["picker"], (1.6 * 0.04 + 0.2 * 0.06) * 5.2 / 3600
        )

    def test_constant_load_energy_and_heat(self):
        cfg = Supply(volts=5, efficiency=0.8, path_ohm=0.1)
        result = simulate([Span(0, "idle", 3600)], cfg)
        self.assertAlmostEqual(result["mean_a"], 0.435)
        self.assertAlmostEqual(result["rms_a"], 0.435)
        self.assertAlmostEqual(result["mean_wire_w"], 0.435**2 * 0.1)
        self.assertAlmostEqual(sum(result["demand_wh"].values()), 5 * 0.435)
        self.assertAlmostEqual(result["mean_buck_w"], 5 * 0.435 * 0.25)
        self.assertAlmostEqual(
            result["peak_c"]["buck"], 35 + 5 * 0.435 * 0.25 / 0.055, places=6
        )
        self.assertAlmostEqual(thermal(35, 35, 2, 10, 10, 1), 37 - 2 * exp(-1))


class Scheduled(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        q = load(Path(__file__).resolve().parents[1] / "examples/batch.json")
        cls.queue = replace(q, jobs=(replace(q.jobs[-1], copies=1),))
        cls.cases = study(cls.queue)

    def test_virtual_duration_and_controller_activations(self):
        spans, _ = timeline(
            replace(self.queue, jobs=(replace(self.queue.jobs[0], copies=2),))
        )
        plot = run(program(self.queue.page(1).drawing)[0])
        moving = sum(m.seconds for m in plot.moves if m.start[2] != m.end[2])
        self.assertGreater(moving, 0)
        for sheet in (1, 2):
            page = [s for s in spans if s.sheet == sheet]
            self.assertAlmostEqual(
                sum(s.seconds for s in page if "pen" in s.active), moving
            )
            self.assertAlmostEqual(
                sum(s.seconds for s in page if s.stage == "dry"), self.queue.dry_seconds
            )
            self.assertEqual(page[-1].stage, "repark")
            self.assertGreaterEqual(
                sum(s.seconds for s in page if s.stage == "plot"), plot.seconds
            )

    def test_relay_peak_and_brownout(self):
        r = self.cases["reference"]
        self.assertEqual(r["peak_event"][1], "lower_relay")
        self.assertAlmostEqual(r["peak_a"], 0.31 + 0.2 + 0.7 + 0.75 + 4 * 0.025)
        self.assertAlmostEqual(
            r["minimum_v"], 5.2 - 2.06 * 0.07 - 1.425 * (0.03 + 0.0002 / 0.0022)
        )
        self.assertEqual(r["below_floor"], [])
        self.assertEqual(self.cases["nominal_5v"]["below_floor"], ["servo"])
        self.assertLess(self.cases["small_reservoir"]["minimum_v"], 4.5)
        self.assertEqual(self.cases["shared_cam"]["peak_event"][1], "load_release")
        crash = self.cases["all_stalled"]
        self.assertEqual(crash["below_floor"], ["servo", "bridge", "vsys"])
        self.assertAlmostEqual(crash["overload_s"], 0.2)
        self.assertAlmostEqual(crash["peak_a"], 6.86)

    def test_fault_windows_and_missing_cutoff(self):
        for fault, t in (("picker", 0.2), ("wing", 1.002)):
            spans, hold = timeline(self.queue, fault)
            self.assertEqual(hold, self.cases[fault + "_blocked"]["controller_fault"])
            self.assertAlmostEqual(spans[-1].seconds, t)
            self.assertTrue(spans[-1].stalled)
        self.assertGreater(
            self.cases["wing_no_cutoff"]["peak_c"]["left_wing"],
            self.cases["wing_blocked"]["peak_c"]["left_wing"] + 25,
        )
