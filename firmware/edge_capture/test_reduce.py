import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from firmware.edge_capture.reduce import main, readings
from sim.edge_trial import load


class Edges(TestCase):
    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as tmp:
            exe = Path(tmp) / "capture"
            subprocess.run(
                [
                    "cc",
                    "-std=c11",
                    "-O2",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    "-pedantic",
                    Path(__file__).with_name("test_capture.c"),
                    "-o",
                    exe,
                ],
                check=True,
            )
            cls.raw = subprocess.check_output([exe], text=True)
            cls.entry = json.loads(cls.raw)

    def test_chain(self):
        with TemporaryDirectory() as tmp:
            log = Path(tmp) / "capture.jsonl"
            out = Path(tmp) / "positions.csv"
            log.write_text(self.raw)
            with patch.object(
                sys,
                "argv",
                [
                    "reduce",
                    str(log),
                    str(out),
                    "--min-speed",
                    "19",
                    "--max-speed",
                    "20",
                    "--trials",
                    "1",
                    "--error-um",
                    "8",
                ],
            ):
                main()
                with (
                    self.assertRaisesRegex(SystemExit, "2"),
                    patch.object(sys, "stderr"),
                ):
                    main()
            limits, n = load(out, 20)
            self.assertEqual(n, 1)
            self.assertEqual(limits.left, (-22, -2))
            self.assertEqual(limits.right, (5, 25))
            self.assertFalse(limits.accepts(-6))
            self.assertTrue(limits.accepts(0))

    def test_no_hidden_velocity_assumption(self):
        row = readings([self.raw], 1, 0, 20, 8)[0]
        for m in map(float, row[1:3]):
            self.assertLessEqual(abs(m) + 0.008, float(row[3]) + 1e-10)

    def test_incomplete_or_repeated(self):
        for trial in (
            [],
            [self.raw, self.raw],
            [self.raw.replace('"fault":0', '"fault":3,"fault":0')],
        ):
            with self.assertRaises(ValueError):
                readings(trial, len(trial), 19, 20, 8)
        for changes in (
            {"trial": 2},
            {"trial": True},
            {"samples": 10},
            {"max_gap_us": 51},
            {"fault": 2},
            {"end_us": 10},
            {"intervals_us": [[40000, 40100]] * 4},
        ):
            with self.assertRaises(ValueError):
                readings([json.dumps(self.entry | changes)], 1, 19, 20, 8)
        with self.assertRaises(ValueError):
            readings([self.raw], 2, 19, 20, 8)
