"""Run python3 -m unittest discover -s host/commission."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import dry
import examples


class DryTrial(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.serial = 0

    def score(self, rows=None, **changes):
        self.serial += 1
        path = self.root / str(self.serial)
        setup = dict(zip(dry.KEYS, examples.SETUP, strict=True)) | changes
        examples.save(
            path, examples.clean() if rows is None else rows, tuple(setup.values())
        )
        return dry.evaluate(path)

    def test_empty_and_complete(self):
        folder = self.root / "first"
        dry.new(folder, 3)
        r = dry.evaluate(folder)
        self.assertEqual(
            (r["status"], r["no_record"], r["attempts"]["upper95"]),
            ("INCOMPLETE", 34, None),
        )
        with self.assertRaises(FileExistsError):
            dry.new(folder, 3)
        r = self.score()
        self.assertEqual(
            (r["status"], r["attempts"]["clean"], r["tens"]["clean"]), ("PASS", 34, 3)
        )
        self.assertEqual([b["planned"] for b in r["batches"]], [1, 3, 10, 10, 10])
        self.assertEqual(r["seat_ms"]["n"], 34)
        extended = self.root / "extended"
        examples.save(extended, examples.clean(10), tens=10)
        self.assertEqual(dry.evaluate(extended)["tens"]["clean"], 10)

    def test_bad_and_excluded_stay_visible(self):
        r = self.score(examples.failures())
        self.assertEqual(r["status"], "FAIL")
        self.assertEqual(
            (r["attempts"]["clean"], r["attempts"]["n"], r["planned"]), (16, 18, 34)
        )
        self.assertEqual(r["tens"]["non_clean"], 2)
        self.assertEqual(r["excluded"], 1)
        self.assertEqual(r["not_run"], 16)
        self.assertEqual(r["hold_at"], "16")
        self.assertEqual(
            r["fault_counts"], {"jam": 1, "exit": 1, "crease": 1, "hang": 1}
        )
        self.assertEqual(r["batches"][-1]["after_hold"], 2)
        self.assertEqual(r["sheets"][15]["status"], "FAIL")

    def test_excluded_missing_and_unstarted(self):
        rows = examples.clean()
        rows[2][-2:] = ["excluded", "camera moved"]
        r = self.score(rows)
        self.assertEqual(r["status"], "INCOMPLETE")
        self.assertEqual(r["attempts"]["non_clean"], 1)
        self.assertEqual(r["attempts"]["n"], 34)
        self.assertTrue(all(b["status"] == "INCOMPLETE" for b in r["batches"][1:]))
        rows[2][-2] = "not_run"
        self.assertEqual(self.score(rows)["status"], "FAIL")
        del rows[2]
        r = self.score(rows)
        self.assertEqual(
            (r["attempts"]["n"], r["no_record"], r["hold_at"]), (33, 1, "3")
        )
        self.assertEqual(r["sheets"][2]["pending"], ["deleted row"])

    def test_input_bounds_and_uncertainty(self):
        rows = examples.clean()
        for vals, decision in [
            (["0.46", "0.34", "11", "9", "26"], "PASS"),
            (["0.47", "0.36", "11", "9", "26"], "INCOMPLETE"),
            (["-0.51", "-0.40", "11", "9", "26"], "FAIL"),
            (["0", "0.13", "11", "9", "26"], "INCOMPLETE"),
            (["-0.1", "0.11", "11", "9", "26"], "FAIL"),
            (["0", "0", "10.9", "9", "26"], "INCOMPLETE"),
            (["0", "0", "9.9", "9", "26"], "FAIL"),
            (["0", "0", "11", "8", "26"], "INCOMPLETE"),
            (["0", "0", "11", "9", "25"], "INCOMPLETE"),
            (["0", "0", "11", "9", "9"], "FAIL"),
            (["0", "0", "11", "9", ""], "INCOMPLETE"),
        ]:
            rows[-1][4:9] = vals
            with self.subTest(vals=vals):
                self.assertEqual(self.score(rows)["status"], decision)
        self.assertEqual(self.score(edge_error_mm="")["status"], "INCOMPLETE")

    def test_drills_and_identity(self):
        for name in dry.DRILLS:
            self.assertEqual(self.score(**{name: "continued"})["status"], "FAIL")
            self.assertEqual(self.score(**{name: ""})["status"], "INCOMPLETE")
        rows = examples.clean()
        rows[-1][3] = "1"
        r = self.score(rows)
        self.assertEqual(r["fault_counts"]["duplicate output ID"], 2)
        self.assertEqual(r["hold_at"], "1")
        self.assertEqual(r["attempts"]["non_clean"], 2)

    def test_structural_errors(self):
        rows = examples.clean()
        with self.assertRaises(ValueError):
            self.score(rows + [rows[-1]])
        for n in ("nan", "inf", "-0", "-1", "1e999"):
            with self.assertRaises(ValueError):
                self.score(edge_error_mm=n)
        for n in ("ok+jam", "yes", "excluded+not_run"):
            rows[0][-2] = n
            with self.assertRaises(ValueError):
                self.score(rows)

    def test_statistics(self):
        self.assertAlmostEqual(dry.upper(0, 30), 1 - 0.05 ** (1 / 30))
        self.assertAlmostEqual(dry.upper(0, 3), 1 - 0.05 ** (1 / 3))
        self.assertAlmostEqual(dry.upper(1, 2), 0.95**0.5)
        self.assertEqual(dry.upper(12, 12), 1)
        self.assertIsNone(dry.upper(0, 0))
        self.assertLess(dry.upper(2, 30), dry.upper(3, 30))

    def test_history_escape_and_preservation(self):
        self.score(evidence="<script>alert('photo')</script>")
        self.score(examples.failures())
        out = self.root / "summary"
        records = dry.history(self.root, out)
        self.assertEqual(len(records), 2)
        self.assertEqual(records["2"]["status"], "FAIL")
        self.assertEqual(
            json.loads((out / "history.json").read_text())["1"]["status"], "PASS"
        )
        r = dry.write(self.root / "1", self.root / "report")
        self.assertEqual(len(r["hashes"]["sheets.csv"]), 64)
        self.assertIn("&lt;script&gt;", dry.html(r))
        with self.assertRaises(FileExistsError):
            dry.write(self.root / "1", self.root / "report")
        with self.assertRaises(FileExistsError):
            dry.history(self.root, out)
        (self.root / "2" / "sheets.csv").unlink()
        with self.assertRaises(FileNotFoundError):
            dry.history(self.root, self.root / "new")

    def test_published_examples(self):
        path = Path(__file__).with_name("examples")
        for name in ("clean", "faults"):
            self.assertEqual(
                dry.html(dry.evaluate(path / name)),
                (path / (name + ".html")).read_text(encoding="utf8"),
            )
