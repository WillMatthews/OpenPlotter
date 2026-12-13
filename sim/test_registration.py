import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from sim.registration import examples, load, plot, returns, summary, trials


class Registration(unittest.TestCase):
    def test_motion_memory(self):
        np.testing.assert_allclose(returns()[-1], 0.36)
        np.testing.assert_allclose(returns(0.98)[-1], 0.0018 * (1 - 0.98**200) / 0.02)
        with self.assertRaises(ValueError):
            returns(1.001)

    def test_mean_masks_yaw(self):
        data = examples()[-1][1]
        info = summary(data, 270)
        self.assertEqual(info["mean"]["spread_mm"], 0)
        self.assertAlmostEqual(info["right_minus_left"]["spread_mm"], 0.32)
        self.assertAlmostEqual(
            info["yaw_range_deg"], math.degrees(math.atan(0.32 / 270))
        )
        self.assertAlmostEqual(info["left"]["slope_um_per_cycle"], -0.8)
        with self.assertRaises(ValueError):
            summary(data, 0)

    def test_transient_and_sparse(self):
        data = examples()[2][1]
        self.assertEqual(summary(data, 270)["left"]["step_end_cycle"], 43)
        self.assertEqual(summary(data[::20], 270)["left"]["spread_mm"], 0)
        self.assertIn("SIMULATED", plot(examples()))

    def test_data(self):
        with TemporaryDirectory() as temp:
            p = Path(temp) / "trace.csv"
            for interval in (1, 20):
                p.write_text(
                    "cycle,left_mm,right_mm\n"
                    + "".join(
                        f"{n},{n + 3},{17 - n}\n" for n in range(0, 201, interval)
                    )
                )
                np.testing.assert_allclose(load(p)[[0, -1]], [[0, 0], [200, -200]])
            with p.open("a") as f:
                f.write("200,0,0\n")
            with self.assertRaises(ValueError):
                load(p)

    def test_uncertainty_covers_all_actual_returns(self):
        result = trials(runs=300)
        self.assertTrue(all(not study["1"]["misses"] for study in result.values()))
        self.assertGreater(result["slip"]["20"]["misses"], 100)
        self.assertEqual(result["slip"]["true_over"], 300)
