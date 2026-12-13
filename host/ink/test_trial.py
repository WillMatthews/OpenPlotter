"""Pure Python checks for fictional observations. No controller access."""

import contextlib
import importlib.util
import io
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

if __package__:
    from . import trial
    from .example import edit, fictional
else:
    import trial
    from example import edit, fictional


class Log(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name) / "study"
        fictional(self.root)

    def result(self):
        result = trial.assess(self.root)
        self.assertFalse(result["approval"])
        return result

    def change(self, name, i, j, val):
        def action(rows):
            rows[i][j] = val

        edit(self.root, name, action)

    def isolated(self):
        def setup(rows):
            for row in rows[1:]:
                if row[0] == "tails":
                    row[1] = 0

        def head(rows):
            rows[2][3:6] = [10, 18, 4.2]

        def pages(rows):
            for row in rows[1:]:
                row[1:] = [""] * (len(row) - 1)

        for name, f in [("head", head), ("setup", setup), ("pages", pages)]:
            edit(self.root, name, f)

    def test_blank(self):
        p = self.root / "empty"
        trial.new(p)
        result = trial.assess(p)
        self.assertFalse(result["approval"])
        self.assertIsNone(result["next_trial_wait_s"])
        self.assertIsNone(result["pages_h"])
        self.assertEqual(result["stage"], "Incomplete observations")
        with self.assertRaises(FileExistsError):
            trial.new(p)
        with self.assertRaises(ValueError):
            trial.new(p / "a", ages=[30, 15, 60])

    def test_known_failures_and_time(self):
        record = self.result()
        self.assertIn("proof tails", record["issues"])
        self.assertIn("page 2 transfer", record["issues"])
        self.assertAlmostEqual(record["timing"][1]["travel_margin_ms"], -1000 / 120)
        self.assertAlmostEqual(record["timing"][1]["gap_lower_mm"], 3.83)
        self.assertEqual(record["phase_totals_s"]["service_s"], 26)
        self.assertIsNone(record["next_trial_wait_s"])
        total = 37 + 740 + 64 + 44 + 26
        self.assertEqual(record["elapsed_s"], total)
        self.assertAlmostEqual(record["pages_h"], 7200 / total)
        self.assertEqual(record["scenarios"][0]["ten_s"], 10 * ((total - 64) / 2 + 15))
        self.assertEqual(record["max_idle_tip_s"], 79)
        self.assertIn("GENERATED EXAMPLE", trial.render(record, example=True))

    def test_repeats_and_longer_conflict(self):
        self.isolated()
        self.assertEqual(self.result()["next_trial_wait_s"], 31)
        self.change("contacts", 5, 8, "")
        self.assertIsNone(self.result()["next_trial_wait_s"])
        self.change("contacts", 5, 8, "no")
        self.change("contacts", 7, 8, "yes")
        self.assertIsNone(self.result()["next_trial_wait_s"])
        self.change("contacts", 7, 8, "")
        self.change("contacts", 4, 3, 61)
        self.assertIsNone(self.result()["next_trial_wait_s"])

    def test_stop_on_actual_transfer_or_short_wait(self):
        self.isolated()
        self.change("pages", 1, 4, "31")
        self.assertIn("page 1 short or unresolved wait", self.result()["issues"])
        self.change("pages", 1, 4, "32")
        self.change("pages", 1, 9, "yes")
        self.assertIsNone(self.result()["next_trial_wait_s"])
        self.assertIn("page 1 transfer", self.result()["issues"])

    def test_duplicates_missing_invalid(self):
        self.change("contacts", 1, 6, "p0")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.result()
        self.change("contacts", 1, 6, "S0")
        for field, value in [
            ("dry_s", "inf"),
            ("plot_s", "nan"),
            ("clear_f", "1.5"),
            ("smear", "maybe"),
            ("tails", "49"),
            ("fps", "0"),
            ("gsm", "-10"),
            ("plot_s", "1e-320"),
        ]:
            with self.assertRaises(ValueError):
                trial.value(field, value)
        edit(self.root, "pages", lambda rows: rows.pop())
        with self.assertRaisesRegex(ValueError, "trial count"):
            self.result()

    def test_html_and_preservation(self):
        self.change("setup", 1, 1, '<script>alert("unsafe")</script>')
        out = self.root / "report"
        with contextlib.redirect_stdout(io.StringIO()):
            trial.publish(self.root, out)
        self.assertIn(
            "&lt;script&gt;", (out / "report.html").read_text(encoding="utf8")
        )
        report = json.loads((out / "report.json").read_text())
        self.assertEqual(len(report["input_sha256"]), 5)
        with self.assertRaises(FileExistsError):
            trial.publish(self.root, out)

    @unittest.skipUnless(
        importlib.util.find_spec("openplotter"), "optional installed host"
    )
    def test_optional_proof(self):
        path = self.root / "proof"
        with contextlib.redirect_stdout(io.StringIO()):
            seconds = trial.proofs(path, 20)
        self.assertAlmostEqual(seconds, 25.5, delta=0.1)
        self.assertTrue((path / "pen-20.svg").is_file())
        self.assertTrue((path / "wet-20.nc").read_text().endswith("M2\n"))


if __name__ == "__main__":
    unittest.main()
