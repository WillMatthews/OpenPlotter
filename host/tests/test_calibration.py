import itertools
import unittest
from math import hypot
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from openplotter.calibration import DIAMETERS, generate, pattern
from openplotter.job import program
from PIL import Image


class Calibration(unittest.TestCase):
    def test_exact_frame(self):
        frame = pattern(frame_only=True)
        self.assertEqual(len(frame.paths), 1)
        a, b, c, d, end = frame.paths[0]
        self.assertEqual((a, c), ((5, 7.5), (255, 187.5)))
        self.assertEqual(a, end)
        self.assertEqual((b, d), ((255, 7.5), (5, 187.5)))
        self.assertAlmostEqual(hypot(c[0] - a[0], c[1] - a[1]), 308.058, places=3)
        commands, ink, _ = program(frame)
        self.assertEqual(ink, 860)
        self.assertIn("G53 G1 X257.000 Y187.500 F1200", commands)

    def test_curves(self):
        rings = pattern().paths[1:9]
        self.assertEqual(DIAMETERS, (2, 5, 10, 20, 40, 80, 120, 150))
        for line, diameter in zip(rings, DIAMETERS, strict=True):
            self.assertEqual(line[0], line[-1])
            for values in zip(*line):
                self.assertAlmostEqual(max(values) - min(values), diameter)
            for (x1, y1), (x2, y2) in itertools.pairwise(line):
                midpoint = hypot((x1 + x2) / 2 - 90, (y1 + y2) / 2 - 97.5)
                self.assertLess(abs(midpoint - diameter / 2), 0.006)

    def test_repeats_hatch_and_stationary_dots(self):
        sheet = pattern()
        paths = sheet.paths
        visits = [i for i, line in enumerate(paths) if line[0] == (199, 160)]
        self.assertEqual(len(visits), 10)
        self.assertTrue(all(paths[i] == paths[visits[0]] for i in visits))
        self.assertTrue(all(b - a > 1 for a, b in itertools.pairwise(visits)))
        self.assertEqual(sum(line[0] == (235, 160) for line in paths), 1)
        hatch = [line for line in paths if len(line) == 2]
        self.assertEqual(len(hatch), 80)
        self.assertEqual(
            hatch[:2], [[(180, 21), (243, 21)], [(243, 21.75), (180, 21.75)]]
        )
        commands, _, _ = program(sheet)
        self.assertEqual(commands.count("G53 G1 Z0 F2400"), 148)
        stationary = [
            i
            for i, cmd in enumerate(commands)
            if cmd == "G53 G1 Z0 F2400" and commands[i + 2] == "G53 G1 Z4 F2400"
        ]
        self.assertEqual(len(stationary), 48)
        self.assertTrue(all(commands[i + 1] == "G4 P0.080" for i in stationary))

    def test_files(self):
        with TemporaryDirectory() as folder, patch("builtins.print"):
            out = Path(folder)
            generate(out, frame_only=True)
            generate(out)
            for name in ("frame", "calibration"):
                commands = (out / f"{name}.nc").read_text().splitlines()
                self.assertEqual(commands[0], "G21 G90 G94")
                self.assertEqual(
                    commands[-3:], ["G53 G1 X2.000 Y0.000 F2400", "G4 P0.1", "M2"]
                )
                with Image.open(out / f"{name}.png") as image:
                    self.assertEqual(image.size, (1782, 1260))
                    dot = image.getpixel((1191, 678))
                    self.assertEqual(dot == (255, 255, 255), name == "frame")


if __name__ == "__main__":
    unittest.main()
