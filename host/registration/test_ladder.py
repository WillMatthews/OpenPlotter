"""Isolated regression tests, including both synthetic exposures of the actual PDF."""

import contextlib
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from shutil import which
from xml.etree import ElementTree

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from host.registration import fixture, ladder

HERE = Path(__file__).parent


class LadderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Image.open(HERE / "flatbed.png") as source:
            cls.scan = source.convert("L")

    def test_program(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            folder = Path(tmp) / "job"
            ladder.make(folder)
            run = ladder.virtual.run((folder / "ladder.nc").read_text().splitlines())
            self.assertEqual(run.position, ladder.virtual.PARK)
            marks = [m for m in run.moves if m.drawing and m.start != m.end]
            self.assertEqual(len(marks), 43)
            for mark in marks:
                self.assertEqual(mark.start[1:], mark.end[1:])
                self.assertEqual(mark.end[0] - mark.start[0], 6)
            self.assertEqual(
                [m.end[1] for m in marks],
                [7.5 + i * 30 for i in range(7) for _ in range(4)]
                + [193]
                + [187.5 - i * 30 for i in range(7) for _ in range(2)],
            )
            with self.assertRaises(FileExistsError):
                ladder.make(folder)

    def check_changes(self, result, left=0.3, right=-0.12):
        self.assertEqual(len(result["rows"]), 7)
        for row in result["rows"]:
            for key, value in (
                ("left_change", left),
                ("right_change", right),
                ("common", (right + left) / 2),
                ("differential", right - left),
            ):
                self.assertAlmostEqual(row[key], value, delta=0.025)
        for span in ("span_error_out_mm", "span_error_back_mm"):
            np.testing.assert_allclose(result[span], [0.216, 0.216], atol=0.025)

    def test_scan(self):
        result, _ = ladder.analyse(self.scan)
        self.check_changes(result)
        self.assertIsNone(result["conditional_allowance_mm"])
        # Printer offset and skew are intentionally non-zero.
        first = result["rows"][0]
        self.assertAlmostEqual(first["left_out"], -0.32 + 0.0015 * 116, delta=0.025)
        self.assertAlmostEqual(first["right_out"], -0.32 - 0.0015 * 116, delta=0.025)

    def test_phone(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            folder = Path(tmp) / "report"
            image = HERE / "phone.jpg"
            ladder.read(image, folder, field=342, bound=0.04)
            result = json.loads((folder / "result.json").read_text())
            self.check_changes(result)
            self.assertTrue((folder / "alignment.png").exists())
            self.assertTrue(
                ElementTree.parse(folder / "profile.svg").getroot().tag.endswith("svg")
            )
            self.assertEqual(len((folder / "rows.csv").read_text().splitlines()), 8)
            self.assertEqual(
                result["sha256"], hashlib.sha256(image.read_bytes()).hexdigest()
            )
            limits = result["conditional_allowance_mm"]
            self.assertAlmostEqual(limits["change_common_or_span"], 0.08)
            self.assertAlmostEqual(limits["differential"], 0.16)

    @unittest.skipUnless(which("pdftoppm"), "Regenerating PDF raster requires Poppler")
    def test_regenerate_opposite_sign(self):
        image = fixture.synthetic(fixture.paper(), left=-0.19, right=0.19)
        result, _ = ladder.analyse(image)
        self.check_changes(result, -0.19, 0.19)

    def test_reject_bad_views(self):
        for image in (
            ImageOps.mirror(self.scan),
            self.scan.resize((1110, 785)),
            self.scan.crop((0, 0, 2000, 2000)),
        ):
            with self.assertRaises(ValueError):
                ladder.analyse(image)
        for options in (
            {"bound": 0},
            {"bound": float("nan")},
            {"span": (240, 149)},
            {"field": float("inf")},
        ):
            with self.assertRaises(ValueError):
                ladder.analyse(self.scan, **options)

    def test_reject_missing_split_or_broad(self):
        # Deface the first pen stroke without touching any fiducial.
        s = 300 / 25.4
        for top, bottom, value in [
            (197, 202, 255),
            (198.1, 198.5, 0),
            (198.9, 200.5, 0),
        ]:
            image = self.scan.copy()
            ImageDraw.Draw(image).rectangle(
                (21 * s, top * s, 28 * s, bottom * s), fill=value
            )
            with self.subTest(top=top), self.assertRaisesRegex(ValueError, "mark"):
                ladder.analyse(image)

    def test_reject_unlifted_pen(self):
        # A continuous line would otherwise appear perfectly registered.
        image = self.scan.copy()
        s = 300 / 25.4
        ImageDraw.Draw(image).rectangle((20 * s, 199.5 * s, 44 * s, 199.85 * s), fill=0)
        with self.assertRaisesRegex(ValueError, "Joined marks"):
            ladder.analyse(image)


if __name__ == "__main__":
    unittest.main()
