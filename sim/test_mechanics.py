import unittest
from dataclasses import replace
from math import pi

import numpy as np
from openplotter.calibration import pattern
from openplotter.job import program
from openplotter.virtual import run

from sim.mechanics import (
    CASES,
    GRIT,
    Rig,
    calibration,
    follow,
    play,
    sample,
    sheet,
    trace,
)


class Motion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job = run(program(pattern())[0])
        cls.samples = sample(cls.job.moves, 0.02)
        cls.result = calibration(cls.samples, Rig())

    def test_all_endpoints(self):
        t, *_, idx = self.samples
        end = np.flatnonzero(np.r_[np.diff(idx) != 0, True])
        self.assertAlmostEqual(t[-1], self.job.seconds)
        self.assertTrue(np.all(np.diff(t) > 0))
        self.assertLessEqual(np.diff(t).max(), 0.0200001)
        np.testing.assert_allclose(
            self.samples[1:4, end[1:]].T, [m.end for m in self.job.moves]
        )

    def test_slew(self):
        np.testing.assert_array_equal(
            follow(np.array([4.0, 0.0, 0.0, 4.0]), np.arange(4), 1.0), [4, 3, 2, 3]
        )

    def test_reversal(self):
        np.testing.assert_allclose(
            play(np.array([0.0, 2.0, 1.0, 0.0, -2.0]), 2), [0, 1, 1, 1, -1]
        )

    def test_roller(self):
        # One turn on both rollers, no slip. Radius oscillations cancel.
        y = np.array([0.0, pi * GRIT])
        cfg = replace(CASES["reference"], radial_runout=0.1, mismatch=0.01)
        _, _, skew, centre = sheet(np.full(2, 132.0), y, cfg)
        self.assertAlmostEqual(skew[-1], 0.01 * pi)
        self.assertAlmostEqual(centre[-1], pi * GRIT)

    def test_negation(self):
        # Interchanging the two contact radii reverses the skew.
        y = np.array([0.0, 175.0])
        x = np.full(2, 132.0)
        a, b = [
            sheet(x, y, replace(CASES["reference"], mismatch=s)) for s in (0.04, -0.04)
        ]
        np.testing.assert_allclose(a[2], -b[2])
        np.testing.assert_allclose(a[0] + b[0], 264)
        np.testing.assert_allclose(a[1], b[1])

    def test_zero_tolerance(self):
        r = calibration(self.samples, CASES["reference"])
        self.assertEqual(r["ring_spread_mm"], 0)
        self.assertLessEqual(
            r["max_error_mm"], np.hypot(0.5 / 80, 0.5 * pi * GRIT / 9600) + 1e-8
        )

    def test_accuracy(self):
        self.assertTrue(self.result["frame_ok"])
        self.assertEqual(self.result["dots_at_dwell_end"], 48)
        self.assertEqual(self.result["missed_mm"], 0)
        self.assertGreater(
            calibration(self.samples, CASES["loose"])["ring_spread_mm"], 0.1
        )
        self.assertFalse(calibration(self.samples, CASES["mismatch"])["frame_ok"])

    def test_grip(self):
        self.assertFalse(trace(self.samples, CASES["weak_grip"])[0]["valid_grip"])

    def test_servo_delay(self):
        r = calibration(self.samples, CASES["slow_lift"])
        self.assertGreater(r["missed_mm"], 10)
        self.assertLess(r["dots_at_dwell_end"], 48)
        self.assertGreater(trace(self.samples, Rig(delay_s=0.4))[0]["tail_mm"], 5.0)

    def test_ratio(self):
        r = trace(self.samples, CASES["direct"])[0]
        self.assertAlmostEqual(r["y_rpm"] * 3, self.result["y_rpm"])
        self.assertGreater(r["y_mNm"], self.result["y_mNm"])

    def test_shuttle_bias(self):
        from sim.mechanics import shuttles

        for ppm in (0, 2, 5):
            case = replace(CASES["reference"], loss_ppm=ppm)
            r = shuttles(case)
            self.assertAlmostEqual(r["left_spread_mm"], 72000 * ppm / 1e6, places=5)
            self.assertEqual(r["tracking_ok"], ppm < 3)

    def test_seed(self):
        from sim.tolerances import study

        self.assertEqual(study(2, seed=111), study(2, seed=111))

    def test_reject(self):
        for bad in [
            {"ratio": 0},
            {"mu": -1},
            {"overtravel": 4},
            {"lift_rate": float("nan")},
        ]:
            with self.assertRaises(ValueError):
                Rig(**bad)


if __name__ == "__main__":
    unittest.main()
