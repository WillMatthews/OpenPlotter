"""Board heating regression and independent flow, power and integration checks."""

import unittest
from xml.etree import ElementTree

import numpy as np

from . import draw
from . import model as m


class Current(unittest.TestCase):
    def test_motion(self):
        case = m.motion_rail(0.12)
        self.assertAlmostEqual(case["total_ma"], 139.24)
        self.assertAlmostEqual(
            case["esp_w"] + case["extra_w"] + case["regulator_w"],
            5.1 * (case["total_ma"] / 1000 + 80e-6),
        )
        self.assertLess(case["total_ma"], case["peak_ma"])
        self.assertLess(case["peak_ma"], case["provision_ma"])
        self.assertAlmostEqual(m.motion_rail(1)["regulator_w"], 0.452208)
        self.assertEqual(m.motion_rail(1, stress=True)["peak_ma"], 411)

    def test_transport_power_closure_and_separate_pin_budget(self):
        for stress in (False, True):
            r = m.transport_rail(stress)
            self.assertAlmostEqual(r["total_ma"], sum(r["items_ma"].values()))
            self.assertAlmostEqual(
                r["j4_ma"] * 5.1 / 1000, r["external_w"] + r["pico_w"] + r["diode_w"]
            )
            self.assertGreater(r["margin_ma"], 0)
        self.assertAlmostEqual(m.transport_rail()["items_ma"]["infrared"], 112)
        self.assertLess(m.transport_rail(True, seat_ma=120)["margin_ma"], 0)
        self.assertLess(
            m.transport_rail(led_r=220)["total_ma"], m.transport_rail()["total_ma"]
        )

    def test_bridge_and_shunts(self):
        self.assertAlmostEqual(m.bridge_screen(0.7)["shunt_w_each"], 0.098)
        self.assertAlmostEqual(
            m.bridge_screen(0.7)["bridge_w"], 5.1 * 0.003 + 2 * (0.6 * 0.49 + 0.03)
        )
        self.assertGreater(m.bridge_screen(1)["junction_c"], 100)
        q, s = m.sources(m.Case(ambient=25), "active")
        x = m.IDX["tmc_x"]
        self.assertAlmostEqual(
            q[x] + 45 * s[x], 0.14 + 1.26 * m.POINT["run_rms_a"] ** 2
        )
        self.assertAlmostEqual(q[m.IDX["x_winding"]], m.POINT["motor_25c_w"])

    def test_bad_inputs(self):
        for item in [
            {"tx": 1.1},
            {"cooling": float("nan")},
            {"rms": 0},
            {"inlet": -0.01},
            {"duty": "absent"},
            {"spread": 0},
        ]:
            with self.assertRaises(ValueError):
                m.Case(**item)
        for value in [0, -1, float("inf")]:
            with self.assertRaises(ValueError):
                m.solve(m.Case(), dt=value)
        with self.assertRaises(ValueError):
            m.transport_rail(led_r=0)
        with self.assertRaises(ValueError):
            m.solve(m.Case(), schedule=(("unknown", 100),))


class Network(unittest.TestCase):
    def test_airflow(self):
        c = m.Case()
        a, b = m.air_resistance(c)
        q = m.airflow(c, 8) / 1000
        self.assertAlmostEqual(
            a * q + b * q * q, 1.18 * 9.81 * 0.087 * 8 / (273.15 + 23 + 8)
        )
        self.assertLess(m.airflow(c, 8), m.cabinet.airflow_l_s(m.cabinet.Inputs(), 8))
        self.assertGreater(m.airflow(c, 12), m.airflow(c, 8))
        self.assertEqual(m.airflow(c, 0), 0)
        for item in [{"roof": 0}, {"inlet": 0}, {"bypass_mm2": 0}]:
            self.assertEqual(m.airflow(m.Case(**item), 8), 0)
        self.assertEqual(m.airflow(m.Case(flow_l_s=0.5), 8), 0.5)

    def test_network_boundaries(self):
        for case, room in [(m.Case(), 1.90), (m.Case(duty="manual"), 1.77)]:
            k = m.network(case)
            np.testing.assert_allclose(k, k.T)
            self.assertAlmostEqual(k.sum(), room)
            self.assertGreaterEqual(np.linalg.eigvalsh(k).min(), -1e-9)
        # Clamping air and base should return the intended one-device impedance.
        k = m.network(m.Case())
        for board, names, thetas in [
            ("motion", ("tmc_x", "tmc_y", "esp", "regulator"), (60, 60, 30, 110)),
            ("aux", ("bridge_a", "bridge_b", "pico"), (55, 55, 35)),
        ]:
            ix = [m.IDX[n] for n in (board, *names)]
            np.testing.assert_allclose(
                np.diag(np.linalg.inv(k[np.ix_(ix, ix)]))[1:], thetas
            )

    def test_implicit_correction_matches_full_matrix(self):
        for flow in (0, 0.005, 0.5):
            case = m.Case(flow_l_s=flow)
            dt = 5
            q, s = m.sources(case, "draw")
            k = m.network(case) + np.diag(m.C / dt - s)
            g = flow * m.cabinet.AIR_HEAT / 1000
            k[m.LOW, m.LOW] += g
            k[m.HIGH, m.LOW] -= g
            k[m.HIGH, m.HIGH] += g
            direct = np.linalg.solve(k, q) + case.ambient
            run = m.solve(case, dt, (("draw", dt),))
            np.testing.assert_allclose(
                list(run["final_c"].values()), direct, atol=0.00051
            )

    def test_two_hours(self):
        runs = [m.solve(m.Case(), dt) for dt in (1, 5)]
        for r in runs:
            self.assertEqual(r["duration_s"], 7200)
            self.assertLess(abs(r["residual_j"]), 1e-6)
            self.assertEqual(r["crossing_s"], {})
            self.assertEqual(r["trace"][-1][0], 7200)
        np.testing.assert_allclose(
            *[list(r["peak_c"].values()) for r in runs], atol=0.2
        )

    def test_warm_radio_and_manual(self):
        cases = m.scenarios()
        warm = m.solve(cases["warm"])
        hot = m.solve(cases["radio"])
        self.assertLess(warm["peak_c"]["regulator"], 100)
        self.assertIn("regulator", hot["crossing_s"])
        self.assertGreater(hot["peak_c"]["regulator"], 100)
        self.assertIn("y_mount", m.solve(cases["warm_hold"])["crossing_s"])
        manual = m.solve(cases["hand"])
        self.assertEqual(manual["peak_c"]["aux"], 23)
        self.assertLess(abs(manual["residual_j"]), 1e-6)

    def test_svg_exports(self):
        for file, svg in [("warm.svg", draw.chart()), ("probes.svg", draw.locations())]:
            root = ElementTree.fromstring(svg)
            self.assertTrue(root.tag.endswith("svg"))
            self.assertEqual((draw.HERE / file).read_text(encoding="utf8"), svg)
