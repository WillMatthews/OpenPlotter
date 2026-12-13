import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree

from openplotter.job import program
from openplotter.pen_trial import generate, pattern, svg
from openplotter.virtual import PARK, run

SAMPLE = Path(__file__).resolve().parents[2] / "examples" / "pen-20.svg"


class PenTrial(unittest.TestCase):
    def test_reference_sheet(self):
        layer = pattern(20)
        self.assertEqual(svg(layer, 20), SAMPLE.read_text(encoding="utf8"))
        doc = ElementTree.parse(SAMPLE).getroot()
        self.assertEqual(doc.get("viewBox"), "0 0 297 210")
        traces = doc.findall(".//{*}polyline")
        self.assertEqual(len(layer.paths), len(traces))
        for path, trace in zip(layer.paths, traces, strict=True):
            points = trace.get("points").split()
            self.assertGreaterEqual(len(set(points)), 2)
            for (x, y), p in zip(path, points, strict=True):
                px, py = map(float, p.split(","))
                self.assertAlmostEqual(px, x + 18.5)
                self.assertAlmostEqual(py, 207 - y)
        self.assertEqual(program(layer), program(layer, draw_speed=20))

    def test_trial_features(self):
        paths = pattern(10).paths
        self.assertIn([(5, 175), (255, 175)], paths)
        self.assertIn([(255, 171), (5, 171)], paths)
        self.assertIn([(24, 120), (37, 120)], paths)
        self.assertIn([(77, 120), (64, 120)], paths)
        rings = [path for path in paths if len(path) > 20 and path[0] == path[-1]]
        self.assertEqual([p[0][0] - 128 for p in rings], [1, 2, 4, 8, 12, 16, 20, 24])
        strokes = [
            path for path in paths if path[0][0] >= 182 and 100 <= path[0][1] <= 140
        ]
        self.assertEqual(len(strokes), 48)
        self.assertEqual(strokes[0], [(182, 140), (185, 140)])
        self.assertEqual(strokes[8], [(185, 132), (182, 132)])
        self.assertEqual(paths[-1][-2:], [(217, 50), (245, 50)])

    def test_preflight_and_invalid_feeds(self):
        with TemporaryDirectory() as d:
            out = Path(d)
            for speeds in (
                [],
                [20, 20],
                [10, 41],
                [10, -1],
                [0],
                [False],
                [float("nan")],
            ):
                with self.assertRaises(ValueError):
                    generate(out, speeds)
                self.assertEqual(list(out.iterdir()), [])
            with self.assertRaises(ValueError):
                program(pattern(10), draw_speed=41)
            with (
                patch("openplotter.pen_trial.run", side_effect=RuntimeError("alarm")),
                self.assertRaisesRegex(RuntimeError, "alarm"),
            ):
                generate(out, [20])
            self.assertEqual(list(out.iterdir()), [])
            existing = out / "pen-30.svg"
            existing.write_text("record")
            with self.assertRaisesRegex(ValueError, "trial files"):
                generate(out, [20, 30])
            self.assertEqual(list(out.iterdir()), [existing])
            self.assertEqual(existing.read_text(), "record")

    def test_custom_speed_and_log(self):
        with (
            TemporaryDirectory() as d,
            patch("builtins.print"),
            patch("socket.create_connection", side_effect=AssertionError),
        ):
            out = Path(d)
            generate(out, [1, 17, 40])
            log = out / "pen-results.csv"
            with log.open(newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual([r["speed_mm_s"] for r in rows], ["1", "17", "40"])
            for row in rows:
                self.assertEqual(row["force_gf"], "")
                self.assertEqual(row["verdict"], "")
                commands = (out / (row["file"] + ".nc")).read_text().splitlines()
                self.assertEqual(commands[-1], "M2")
                result = run(commands)
                self.assertEqual(result.position, PARK)
                self.assertAlmostEqual(
                    result.seconds, float(row["simulated_s"]), delta=0.051
                )
                drawing = False
                for line in commands:
                    if line.startswith("G53 G1 Z"):
                        self.assertTrue(line.endswith(" F2400"))
                        drawing = "Z0 " in line
                    elif line.startswith("G53 G1 X"):
                        feed = 60 * int(row["speed_mm_s"]) if drawing else 2400
                        self.assertTrue(line.endswith(f" F{feed}"))
            log.write_text("observations")
            with self.assertRaisesRegex(ValueError, "results"):
                generate(out, [17])
            self.assertEqual(log.read_text(), "observations")
