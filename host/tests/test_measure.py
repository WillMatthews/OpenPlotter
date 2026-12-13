import csv
import io
import json
import sys
import unittest
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest.mock import patch

from openplotter.calibration import circle
from openplotter.measure import analyse, create, main

LOG = Path(__file__).resolve().parents[2] / "docs" / "tracking.csv"


class Measurements(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "synthetic"
        self.settings = self.folder / "record.json"

    def setup_record(self, kind, **options):
        create(self.folder, kind, **options)
        record = json.loads(self.settings.read_text())
        record.update(
            stock_gsm=80,
            conditions="synthetic test",
            evidence="generated test data",
            point_error_mm=0.01,
        )
        record["inspection"] = dict.fromkeys(record["inspection"], True)
        self.settings.write_text(json.dumps(record))
        return record

    def tracking(self):
        record = self.setup_record("tracking")
        path = self.folder / "tracking.csv"
        self.assertEqual(path.read_text(), LOG.read_text())
        rng = Random(189)
        data = []
        for i in range(11):
            a, b = rng.uniform(-0.003, 0.003), rng.uniform(-0.003, 0.003)
            data.append(
                [
                    20 * i,
                    f"{i * 0.01 + a:.5f}",
                    f"{-i * 0.009 + b:.5f}",
                    80,
                    20,
                    200,
                    10,
                    10,
                    16.6,
                    184.083,
                    "",
                ]
            )
        data[0][1:3] = [0, 0]
        data[-1][1:3] = [0.10, -0.09]
        self.write_csv("tracking.csv", data)
        return record, data

    def write_csv(self, name, rows):
        path = self.folder / name
        header = path.read_text().splitlines()[0]
        with path.open("w", newline="") as f:
            f.write(header + "\n")
            csv.writer(f).writerows(rows)

    def rings(self, *, full=False, reference=False, dx=0.04, noise=0.0, check_error=0):
        record = self.setup_record(
            "rings", full=full, reference=[20, 20] if reference else None
        )
        rng = Random(41)
        coords = []
        refs = []
        for i in range(1, 11):
            # Moving imager, non-square pixels, shear and inverted Y.
            def project(x, y, pass_id=i):
                return (
                    100 + 30 * pass_id + 28 * x + 2 * y,
                    900 - pass_id * 11 + 3 * x - 22 * y,
                )

            refs.append(
                [
                    i,
                    *project(0, 0),
                    *project(20, 0),
                    *project(0, 20),
                    *project(20 + check_error, 20),
                ]
            )
            for j, (x, y) in enumerate(circle(10, 10, 10)):
                if not full and (j % 9 or j == 72):
                    continue
                if i == 3:
                    x -= dx / 2
                if i == 9:
                    x += dx / 2
                x += rng.uniform(-noise, noise)
                y += rng.uniform(-noise, noise)
                coords.append([i, j, *(project(x, y) if reference else (x, y))])
        if reference:
            self.write_csv("references.csv", refs)
        self.write_csv("rings.csv", coords)
        return record, coords

    def test_tracking_and_evidence_digest(self):
        record, data = self.tracking()
        report = analyse(self.folder)
        self.assertEqual(report["result"], "pass")
        metrics = report["metrics"]
        self.assertAlmostEqual(metrics["left_minus_right_spread_mm"], 0.19)
        self.assertAlmostEqual(metrics["right_end_minus_start_mm"], -0.09)
        self.assertEqual(metrics["right_extreme_cycles"], [200, 0])
        self.assertEqual(
            report["sha256"]["tracking.csv"],
            sha256((self.folder / "tracking.csv").read_bytes()).hexdigest(),
        )
        for val, expected in (
            (0.18, "pass"),
            (0.19, "unverified"),
            (0.21, "unverified"),
            (0.23, "fail"),
        ):
            data[-1][1] = val
            self.write_csv("tracking.csv", data)
            self.assertEqual(analyse(self.folder)["result"], expected)
        record["inspection"]["no_visible_skew"] = False
        self.settings.write_text(json.dumps(record))
        self.assertIn("no_visible_skew", analyse(self.folder)["failures"])

    def test_intermediate_loss_of_registration(self):
        self.setup_record("tracking", every_return=True)
        self.assertEqual(
            len((self.folder / "tracking.csv").read_text().splitlines()), 202
        )
        data = [
            [i, 0.32 if 43 <= i < 47 else 0, 0, 80, 20, 200, 10, 10, 16.6, 184.083, ""]
            for i in range(201)
        ]
        self.write_csv("tracking.csv", data)
        report = analyse(self.folder)
        self.assertEqual(report["result"], "fail")
        m = report["metrics"]
        self.assertEqual(m["returns_observed"], 200)
        self.assertEqual(m["left_extreme_cycles"], [0, 43])
        self.assertEqual(m["left_step_end_cycle"], 43)
        self.assertEqual(m["left_end_minus_start_mm"], 0)
        self.write_csv("tracking.csv", data[::20])
        with self.assertRaises(ValueError):
            analyse(self.folder)

    def test_inconsistent_tracking(self):
        _, data = self.tracking()
        for ix, new in ((0, 20), (1, "NaN"), (2, ""), (3, 160)):
            copy = [row.copy() for row in data]
            copy[0][ix] = new
            self.write_csv("tracking.csv", copy)
            with self.assertRaises(ValueError):
                analyse(self.folder)

    def test_rotated_noisy_observations_preserve_drift(self):
        self.rings(reference=True, noise=0.002)
        result = analyse(self.folder)
        self.assertEqual(result["result"], "pass")
        self.assertEqual(result["metrics"]["worst_passes"], [3, 9])
        self.assertAlmostEqual(result["spread_mm"], 0.04, delta=0.006)
        self.assertAlmostEqual(result["metrics"]["reference_residual_mm"], 0)
        self.assertEqual(result["metrics"]["samples_per_pass"], 8)

    def test_shape_and_closure(self):
        _, rows = self.rings(full=True, dx=0)
        rows[-1][2] += 0.09
        rows[-1][3] += 0.09
        self.write_csv("rings.csv", rows)
        result = analyse(self.folder)
        self.assertEqual(result["result"], "fail")
        self.assertAlmostEqual(result["spread_mm"], 2**0.5 * 0.09)
        self.assertEqual(result["metrics"]["worst_vertex"], 72)
        self.assertAlmostEqual(result["metrics"]["max_closure_mm"], result["spread_mm"])

    def test_camera_check_residual(self):
        self.rings(reference=True, check_error=0.04)
        report = analyse(self.folder)
        self.assertEqual(report["result"], "unverified")
        self.assertIn("independent reference check", report["unverified"])
        self.write_csv("references.csv", [[1, 0, 0, 1, 1, 2, 2, 3, 3]])
        with self.assertRaisesRegex(ValueError, "reference axes"):
            analyse(self.folder)

    def test_reject_missing_duplicate_wrong_direction_and_nonfinite(self):
        _, data = self.rings()
        for rows in (
            data[:-1],
            data + [data[0]],
            [[1, 0, "NaN", 10]] + data[1:],
            [[1, 0, 5, 10]] + data[1:],
        ):
            self.write_csv("rings.csv", rows)
            with self.assertRaises(ValueError):
                analyse(self.folder)

    def test_unresolved_empty_form_is_never_a_pass(self):
        record = self.setup_record("rings")
        record["inspection"]["resolved_per_pass"] = False
        self.settings.write_text(json.dumps(record))
        result = analyse(self.folder)
        self.assertEqual(result["result"], "unverified")
        self.assertIsNone(result["spread_mm"])
        with self.assertRaises(FileExistsError):
            create(self.folder, "tracking")

    def test_saved_report_and_missing_evidence(self):
        record, _ = self.rings()
        with (
            patch.object(sys, "argv", ["measure", str(self.folder), "--save"]),
            patch("sys.stdout", new=io.StringIO()),
            patch("sys.stderr", new=io.StringIO()),
        ):
            self.assertEqual(main(), 0)
            path = self.folder / "result.json"
            saved = path.read_text()
            self.assertEqual(json.loads(saved), analyse(self.folder))
            with self.assertRaises(SystemExit) as exc:
                main()
            self.assertEqual(exc.exception.code, 2)
            self.assertEqual(path.read_text(), saved)
        for key, value in (
            ("stock_gsm", 90),
            ("point_error_mm", None),
            ("conditions", ""),
            ("evidence", " "),
        ):
            self.settings.write_text(json.dumps({**record, key: value}))
            self.assertEqual(analyse(self.folder)["result"], "unverified")
        for value in (True, -1, 0, "0", float("nan")):
            self.settings.write_text(json.dumps({**record, "point_error_mm": value}))
            with self.assertRaises(ValueError):
                analyse(self.folder)
