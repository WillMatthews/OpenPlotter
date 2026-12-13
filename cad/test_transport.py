"""Run with .cad-env/bin/python -m unittest discover -s cad -p test_transport.py."""

import json
import unittest
from math import pi

import feed_physics as physics
import feeder
import rig
import transport
import tray


class PaperTests(unittest.TestCase):
    def test_reference_values(self):
        case = physics.simulate()
        json.dumps(case, allow_nan=False)
        self.assertAlmostEqual(case["mass_g"], 4.9896)
        self.assertAlmostEqual(case["bend"]["strain"], 0.1 / 58.1)
        self.assertAlmostEqual(case["bend"]["rigidity_n_mm2"], 44.55)
        self.assertAlmostEqual(case["bend"]["energy_n_mm"], 44.55 * pi / (4 * 29.05))
        self.assertIsNone(case["first_limit"])
        self.assertGreater(
            case["margins_n"]["relay"], case["margins_n"]["idle_separator"]
        )

    def test_dynamic_load_grid_convergence(self):
        coarse = physics.analyse(physics.Stock(), step=1)
        fine = physics.analyse(physics.Stock(), step=0.1)
        for name, peak in coarse["peaks"].items():
            self.assertAlmostEqual(peak, fine["peaks"][name], delta=0.001)
        self.assertAlmostEqual(
            fine["peak_lead_mm"]["separator_n"],
            fine["station_mm"]["turn_out"],
            delta=0.1,
        )

    def test_bend_scaling(self):
        base = physics.analyse(physics.Stock())
        thick = physics.analyse(physics.Stock(thickness_mm=0.2))
        self.assertAlmostEqual(thick["bend"]["entry_n"], 8 * base["bend"]["entry_n"])
        self.assertEqual(thick["first_limit"], "rest_blocked")
        self.assertLess(thick["margins_n"]["separator"], 0)
        tighter = physics.analyse(physics.Stock(radius_mm=18))
        self.assertGreater(tighter["bend"]["strain"], base["bend"]["strain"])

    def test_handoff_modes(self):
        for delta, expected in [
            (0, "matched"),
            (0.001, "buckling risk"),
            (-0.0001, "tension"),
            (-0.05, "slip"),
        ]:
            case = physics.analyse(physics.Stock(overfeed_fraction=delta))
            link = case["handoffs"]["relay_to_grit"]
            self.assertEqual(link["mode"], expected)
            self.assertEqual(link["bow_mm"] > 0, expected == "buckling risk")
        self.assertAlmostEqual(link["pinned_n"], 4 * link["free_n"])

    def test_guide_contact(self):
        stock = physics.Stock()
        coarse = physics.guide_contact(stock, 24)
        fine = physics.guide_contact(stock, 48)
        for case in (coarse, fine):
            self.assertLess(case["force_residual_n"], 1e-8)
            self.assertLess(case["gap_violation_mm"], 1e-8)
            self.assertGreater(case["active_contacts"], 0)
            self.assertLess(
                case["energy_n_mm"], physics.analyse(stock)["bend"]["energy_n_mm"]
            )
        for key in ("guide_reaction_n", "energy_n_mm", "peak_strain"):
            self.assertAlmostEqual(coarse[key] / fine[key], 1, delta=0.01)
        self.assertIsNone(physics.simulate(channel_mm=0.05)["guide_contact"])

    def test_stock_validation(self):
        for values in (
            {"gsm": -1},
            {"radius_mm": 0},
            {"guide_mu": float("nan")},
            {"recovery": 2},
            {"transition_mm": 0},
        ):
            with self.assertRaises(ValueError):
                physics.Stock(**values)


class TransportTests(unittest.TestCase):
    def test_cad_path(self):
        geo = transport.geometry()
        s = geo["stations_mm"]
        for station, y, z in (
            ("turn_in", feeder.STACK_FACE + rig.PAPER / 2, feeder.BEND_Z),
            ("turn_out", feeder.BEND_Y, rig.NIP + rig.PAPER / 2),
            ("relay", feeder.TRANSFER_Y, feeder.DECK_Z + rig.PAPER / 2),
            ("grit", 0, rig.NIP + rig.PAPER / 2),
        ):
            yy, zz = transport.yz(s[station], s)
            self.assertAlmostEqual(yy, y)
            self.assertAlmostEqual(zz, z)
        self.assertAlmostEqual(geo["relay_gap_mm"], rig.PAPER)
        self.assertAlmostEqual(
            geo["pickup_live_mm"] + 2 * geo["pickup_dead_mm"], pi * 20
        )
        self.assertGreater(geo["sensor_shaft_gap_mm"], 0)
        self.assertGreater(geo["open_width_mm"], feeder.WIDTH)
        self.assertGreater(s["grit"] - s["pad"], feeder.LENGTH)

    def test_ten_complete(self):
        result = transport.simulate()
        json.dumps(result, allow_nan=False)
        self.assertTrue(result["ok"])
        self.assertEqual(result["completed"], 10)
        times = [e["t_s"] for e in result["events"]]
        self.assertEqual(times, sorted(times))
        first, last = result["sheets"][0], result["sheets"][-1]
        self.assertLess(last["minimum_free_fall_s"], first["minimum_free_fall_s"])
        self.assertAlmostEqual(first["origin_error_mm"], 0.1)
        self.assertAlmostEqual(first["pad_overlap_mm"], 72.767, places=3)
        self.assertAlmostEqual(first["grit_overlap_mm"], 64.998, places=3)
        self.assertGreater(first["rim_margin_mm"], 0)
        self.assertAlmostEqual(
            result["events"][-1]["lead_z"],
            result["geometry"]["floor_z"] + 9.5 * rig.PAPER,
        )
        self.assertTrue(result["events"][-1]["event"] == "wings closed")

    def test_no_drive_after_release(self):
        result = transport.simulate(1, runout_mm=12)
        self.assertAlmostEqual(result["sheets"][0]["tail_y"], tray.EXIT_Y)
        self.assertEqual(result["sheets"][0]["guaranteed_throw_mm"], 0)
        events = [e["event"] for e in result["events"]]
        sequence = [
            "exit occupied",
            "grit raised",
            "exit clear",
            "exit raised",
            "wings open",
            "drop confirmed",
            "wings closed",
        ]
        self.assertEqual([e for e in events if e in sequence], sequence)

    def test_fault_latches(self):
        for fault in transport.FAULTS:
            with self.subTest(fault=fault):
                report = transport.simulate(3, fault=fault, fault_sheet=2)
                self.assertFalse(report["ok"])
                self.assertEqual(report["completed"], 1)
                self.assertEqual(len(report["sheets"]), 2)
                self.assertEqual(report["events"][-1]["event"], "hold")
                if fault in {"jam", "grit-held", "exit-held", "exit-sensor"}:
                    self.assertFalse(
                        any(
                            e["sheet"] == 2 and e["event"] == "wings open"
                            for e in report["events"]
                        )
                    )

    def test_timing_and_tracking(self):
        cases = [
            ({"relay_delay_s": 4}, "lost pad before relay"),
            ({"latency_s": 0.03}, "registration error"),
            ({"feed_slip": 0.8}, "pad not reached"),
            ({"load_timeout_s": 8}, "load timeout"),
            ({"diameter_difference_mm": 0.02}, "grit differential exceeds 0.2 mm"),
            ({"cycles": 200, "reverse_slip": 0.00001}, "return drift"),
            ({"stock": physics.Stock(rest_gap_mm=0.22, pad_mu=0.2)}, "double sheet"),
            ({"stock": physics.Stock(tyre_mu=0.5)}, "separator_slip"),
        ]
        for options, reason in cases:
            with self.subTest(options=options):
                self.assertEqual(transport.simulate(1, **options)["fault"], reason)

    def test_reject_invalid(self):
        for settings in (
            {"sheets": 11},
            {"cycles": 0},
            {"speed": float("nan")},
            {"fault": "spurious"},
            {"grit_slip": 0.6, "reverse_slip": 0.5},
            {"stock": physics.Stock(radius_mm=20)},
        ):
            with self.assertRaises(ValueError):
                transport.simulate(**settings)


if __name__ == "__main__":
    unittest.main()
