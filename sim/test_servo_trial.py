import unittest

from sim.servo_trial import cases, mesh_load, motion


class ServoTrial(unittest.TestCase):
    def test_deadlines(self):
        trials = {(k, s): r for k, s, r in cases()}
        self.assertEqual(len(trials), 9)
        self.assertEqual(
            [key for key, r in trials.items() if not r["fits"]],
            [("derated", "raise_exit")],
        )
        self.assertEqual(trials["nominal", "release"]["earliest_ms"], 1000)
        self.assertEqual(trials["derated", "raise_exit"]["margin_ms"], -40)
        self.assertAlmostEqual(mesh_load()["pitch_N"], 13.03, places=2)

    def test_limits(self):
        self.assertFalse(motion("release", 30, 1500)["fits"])
        self.assertFalse(motion("release", 30, 500, ratio=10)["fits"])
        self.assertFalse(motion("release", 30, 650)["double_torque"])
        self.assertTrue(motion("release", 30, 650, ratio=4)["double_torque"])
        for value in (0, -1, 1.1, float("nan")):
            with self.assertRaises(ValueError):
                motion("release", 30, 100, efficiency=value)
