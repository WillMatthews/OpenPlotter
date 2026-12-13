import unittest

from firmware.shuttle import calibrated_steps, program


class TestShuttle(unittest.TestCase):
    def test_tracking(self):
        lines = list(program())
        self.assertEqual(lines[0], "G21 G94 G91")
        self.assertEqual(lines[-2:], ["G90", "M2"])
        position = stops = moves = 0
        for line in lines[1:-2]:
            if line == "M0":
                stops += 1
                self.assertEqual(moves, 40 * stops)
                self.assertEqual(position, 0)
                continue
            position += float(line.split()[1][1:])
            self.assertEqual(position, 0 if moves % 2 else 180)
            moves += 1
        self.assertEqual((moves, stops, position), (400, 9, 0))

    def test_single(self):
        self.assertEqual(
            list(program(1, 10, 5))[1:-2], ["G1 Y10.000 F300.00", "G1 Y-10.000"]
        )

    def test_limits(self):
        for args in (
            {"speed": float("nan")},
            {"speed": 251},
            {"stroke": 196},
            {"cycles": 0},
            {"interval": 0},
            {"speed": 0},
        ):
            with self.assertRaises(ValueError):
                list(program(**args))

    def test_scale_direction(self):
        self.assertAlmostEqual(calibrated_steps(200, 180, 179.5) * 179.5, 36000)
        with self.assertRaises(ValueError):
            calibrated_steps(200, 180, 0)
