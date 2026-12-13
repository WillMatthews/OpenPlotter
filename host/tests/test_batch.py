import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from openplotter.batch import FAULTS, SEQUENCE, Coordinator, load, simulate

MANIFEST = Path(__file__).resolve().parents[2] / "examples" / "batch.json"


def silent(queue, **kwargs):
    return simulate(queue, trace=lambda _: None, **kwargs)


def advance(run, target):
    for _ in range(len(SEQUENCE)):
        if run.phase == target:
            return
        run.confirm(SEQUENCE[run.phase], run.duration)
    raise AssertionError(f"missing phase {target}")


class Batch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.queue = load(MANIFEST)

    def test_plan_and_repeat(self):
        self.assertEqual(self.queue.size, 3)
        self.assertIs(self.queue.page(1), self.queue.page(2))
        self.assertLess(self.queue.page(3).ink_mm, self.queue.page(1).ink_mm)
        run = silent(self.queue, stock=3, space=3)
        self.assertEqual((run.phase, run.completed), ("done", 3))
        self.assertAlmostEqual(
            run.elapsed,
            sum(
                self.queue.page(i).seconds + self.queue.dry_seconds + 9
                for i in (1, 2, 3)
            ),
        )
        with self.assertRaises(RuntimeError):
            run.confirm("single_sheet", 0)

    def test_empty_and_full_stop_before_pickup(self):
        for kwargs, reason in [
            ({"stock": 1}, "empty hopper"),
            ({"space": 1}, "full tray"),
        ]:
            trace = []
            run = simulate(self.queue, trace=trace.append, **kwargs)
            self.assertEqual(run.completed, 1)
            self.assertEqual(run.fault, f"inspect: {reason}")
            self.assertEqual(sum("pickup:" in s for s in trace), 1)

    def test_latched_faults(self):
        for fault, phase in FAULTS.items():
            with self.subTest(fault):
                run = silent(self.queue, sheet=2, fault=fault)
                self.assertEqual(run.phase, "held")
                self.assertEqual(run.completed, 1)
                self.assertEqual(run.fault, f"{phase}: {fault}")
                with self.assertRaises(RuntimeError):
                    run.confirm("supports_closed", 1)

    def test_incomplete_ejection_and_recovery(self):
        run = silent(self.queue, fault="timeout", sheet=2)
        checks = {
            "path_clear": True,
            "pen_up": True,
            "homed": True,
            "suspect_sheet_removed": True,
        }
        for key in checks:
            with self.assertRaises(RuntimeError):
                run.retry(**{**checks, key: False})
        run.retry(**checks)
        self.assertEqual((run.phase, run.completed), ("inspect", 1))
        advance(run, "close")
        self.assertEqual(run.completed, 1)
        run.confirm("supports_closed", 1)
        self.assertEqual((run.phase, run.completed), ("inspect", 2))

    def test_no_early_eject(self):
        run = Coordinator(self.queue)
        advance(run, "dry")
        run.confirm("dwell_elapsed", self.queue.dry_seconds - 0.01)
        self.assertEqual(run.phase, "held")
        self.assertIn("drying", run.fault)

    def test_support_and_exit_interlocks(self):
        for target, unexpected in [
            ("support", "single_sheet"),
            ("eject", "exit_clear"),
            ("clear", "supports_open"),
            ("settle", "supports_closed"),
        ]:
            run = Coordinator(self.queue)
            advance(run, target)
            run.confirm(unexpected, 1)
            self.assertEqual((run.phase, run.completed), ("held", 0))

    def test_preflight_all_files(self):
        one = {"svg": "a.svg"}
        with TemporaryDirectory() as d:
            directory = Path(d)
            for name in ("a", "b"):
                (directory / f"{name}.svg").write_text(
                    '<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0L10 10" stroke="black"/></svg>'
                )
            spec = directory / "queue.json"

            def read(second):
                spec.write_text(json.dumps({"dry_seconds": 0, "jobs": [one, second]}))
                return load(spec)

            self.assertEqual(read({"svg": "b.svg"}).page(2).svg, "b.svg")
            for extra in (
                {"copies": 0},
                {"copies": True},
                {"actual_size": 1},
                {"layer": 0},
                {"typo": 1},
            ):
                with self.assertRaises(ValueError):
                    read({**one, **extra})
            (directory / "b.svg").write_text(
                (MANIFEST.parent / "two-pens.svg").read_text()
            )
            for b in ({"svg": "b.svg"}, {"svg": "b.svg", "layer": 2}):
                with self.assertRaisesRegex(ValueError, "pen change"):
                    read(b)


class ManualExport(unittest.TestCase):
    def test_repeats_are_standalone(self):
        from openplotter.batch import export

        with TemporaryDirectory() as d:
            folder = Path(d) / "run"
            queue = load(MANIFEST)
            export(queue, folder)
            self.assertEqual(len(list(folder.glob("*.png"))), 3)
            self.assertEqual(len(list(folder.glob("*.nc"))), 3)
            first, second, last = [
                path.read_text() for path in sorted(folder.glob("*.nc"))
            ]
            self.assertEqual(first, second)
            self.assertNotEqual(first, last)
            for text in (first, second, last):
                self.assertTrue(text.startswith("G21 G90 G94\nG53 G1 Z4"))
                self.assertTrue(
                    text.endswith("G53 G1 X2.000 Y0.000 F2400\nG4 P0.1\nM2\n")
                )
            self.assertIn("15 s", (folder / "run.txt").read_text())
            with self.assertRaises(ValueError):
                export(queue, folder)
            self.assertEqual(first, (folder / "page01.nc").read_text())

    def test_refuse_more_than_tray_capacity(self):
        from openplotter.batch import Queue, export

        with TemporaryDirectory() as d:
            folder = Path(d) / "run"
            queue = load(MANIFEST)
            with self.assertRaises(ValueError):
                export(Queue(queue.jobs * 4, queue.color, queue.dry_seconds), folder)
            self.assertFalse(folder.exists())


if __name__ == "__main__":
    unittest.main()
