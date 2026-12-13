"""Render analytic targets without photos or a machine. Not metrology evidence."""

import json
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np
from PIL import Image

from openplotter.measure import analyse
from sim.witness import detect, rectify, record, POINTS


def fixture(left=0, right=0, pan=(0, 0), control=0, skip=-1, scale=6):
    rows, cols = round(80 * scale), round(372 * scale)
    canvas = np.full((rows, cols), 231, dtype=np.uint8)
    for j, (u, v) in enumerate(POINTS):
        if j == skip:
            continue
        v += {4: control, 6: left, 7: right}.get(j, 0)
        x = cols / 2 + (u + pan[0]) * scale
        y = rows / 2 + (v + pan[1]) * scale
        r = scale * (2 if j < 6 else 1.5)
        margin = int(r + 4)
        sl = np.s_[
            int(y) - margin : int(y) + margin + 1, int(x) - margin : int(x) + margin + 1
        ]
        yy, xx = np.mgrid[sl]
        d = np.hypot(xx + 0.5 - x, yy + 0.5 - y) - r
        canvas[sl] = (19 + 212 * np.clip(0.5 + d / 2.8, 0, 1)).round()
    return Image.fromarray(canvas)


class Vision(unittest.TestCase):
    def test_pan_and_skew(self):
        for scale in (4, 6, 11):
            _, base = detect(fixture(scale=scale))
            _, moved = detect(fixture(0.18, -0.23, pan=(2.63, -1.71), scale=scale))
            np.testing.assert_allclose((moved - base)[6:, 1], [0.18, -0.23], atol=0.005)

    def test_projective(self):
        values = POINTS.copy()
        values[-1, 1] = 0.123
        matrix = np.array([[8, 0.09, 1500], [0.02, 8, 320], [0.00005, 0.0003, 1]])
        points = np.c_[values, np.ones(8)] @ matrix.T
        np.testing.assert_allclose(
            rectify(points[:, :2] / points[:, 2:]), values, atol=1e-10
        )

    def test_missing_displaced_and_low_res(self):
        for image in [
            fixture(skip=1),
            fixture(skip=6),
            fixture(control=0.5),
            fixture(scale=2),
            fixture(left=5),
        ]:
            with self.assertRaises(ValueError):
                detect(image)

    def test_log_and_blockers(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            dest = root / "log"
            for i in range(0, 201, 20):
                fixture(i / 1000, -i / 2000, (i / 150, i / 250), scale=4).save(
                    root / f"{i:03}.png"
                )
            self.assertLess(record(root, dest, interval=20), 0.01)
            self.assertEqual(
                len(json.loads((dest / "capture.json").read_text())["frames"]), 11
            )
            report = analyse(dest)
            self.assertEqual(report["result"], "unverified")
            self.assertAlmostEqual(report["spread_mm"], 0.2, delta=0.005)
            with self.assertRaises(FileExistsError):
                record(root, dest, interval=20)
            with self.assertRaises(ValueError):
                record(root, root / "missing")
            fixture(control=0.12, scale=4).save(root / "080.png")
            with self.assertRaisesRegex(ValueError, "stationary control"):
                record(root, root / "control", interval=20)
            self.assertFalse((root / "control").exists())
            fixture(scale=4).save(root / "080.png")
            with self.assertRaisesRegex(ValueError, "duplicate image"):
                record(root, root / "copy", interval=20)

    def test_drift_and_recovery_full_run(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            dest = root / "log"
            for i in range(201):
                fixture(0.32 if 43 <= i < 47 else 0, 0, (i / 140, 0.22), scale=4).save(
                    root / f"{i:03}.png", compress_level=1
                )
            record(root, dest)
            report = analyse(dest)
            self.assertEqual(report["result"], "unverified")
            self.assertEqual(report["metrics"]["returns_observed"], 200)
            self.assertAlmostEqual(report["spread_mm"], 0.32, delta=0.006)
            self.assertAlmostEqual(report["metrics"]["right_spread_mm"], 0, delta=0.006)
