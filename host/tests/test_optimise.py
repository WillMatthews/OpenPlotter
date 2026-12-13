import io
import sys
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from openplotter.job import Layer, prepare, program
from openplotter.optimise import (
    MAX_TWO_OPT,
    benchmark_svg,
    compare,
    main,
    measure,
    rotate,
    two_opt,
)
from openplotter.virtual import PARK, run
from vpype_cli import execute


def strokes(layer):
    return Counter(min(tuple(p), tuple(reversed(p))) for p in layer.paths)


class Optimisation(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "drawing.svg"
        self.path.write_text(benchmark_svg(), encoding="utf8")

    def test_registered_selection_skips_other_colours(self):
        layers = prepare(self.path)
        self.assertEqual([layer.color for layer in layers], ["#146886", "#f56223"])
        with patch("openplotter.job.execute", wraps=execute) as pipeline:
            self.assertEqual(prepare(self.path, 2), layers[1:])
        self.assertEqual(list(pipeline.call_args.args[1].layers), [2])
        self.assertEqual(
            pipeline.call_args.args[0],
            "linemerge --tolerance 0.02mm linesimplify --tolerance 0.005mm linesort",
        )
        with self.assertRaisesRegex(ValueError, "selected layer"):
            prepare(self.path, 3)

    def test_benchmark(self):
        for raw, layer in zip(
            prepare(self.path, sort=False), prepare(self.path), strict=True
        ):
            original = program(layer)[0]
            baseline, best = compare(layer, allow_flip=True)
            self.assertLess(baseline.seconds, measure("raw", raw).seconds)
            self.assertLess(best.seconds, baseline.seconds)
            self.assertLess(best.travel, baseline.travel)
            self.assertEqual(strokes(best.layer), strokes(layer))
            self.assertEqual(
                (best.layer.number, best.layer.color), (layer.number, layer.color)
            )
            self.assertEqual(program(layer)[0], original)
            self.assertEqual(run(program(best.layer)[0]).position, PARK)

    def test_closed_duplicates_curves(self):
        ring = [(0, 1), (2, 3), (3, 1), (0, 1)]
        layer = Layer(2, "blue", [ring, [(0, 1), (0, 2)], ring, ring[::-1]])
        self.assertEqual(strokes(two_opt(layer)), strokes(layer))
        self.assertEqual(
            Counter(map(tuple, rotate(layer).paths)), Counter(map(tuple, layer.paths))
        )

    def test_rotate_and_fallback(self):
        near = [(0, 0), (1, 0)]
        far = [(250, 150), (251, 150)]
        back = [(251, 151), (1, 1)]
        layer = Layer(1, "red", [far, back, near])
        with patch("openplotter.optimise.two_opt", side_effect=AssertionError):
            baseline, best = compare(layer)
            self.assertLess(best.seconds, baseline.seconds)
            self.assertEqual(best.layer.paths, [near, far, back])
            baseline, best = compare(best.layer)
            self.assertIs(best, baseline)
            large = Layer(1, "red", [near] * (MAX_TWO_OPT + 1))
            self.assertEqual(compare(large, allow_flip=True)[1].name, "default")

    def test_offline_export(self):
        out = self.path.parent / "comparison"
        with (
            patch.object(sys, "argv", ["optimise", "--layer", "2", "--out", str(out)]),
            patch("socket.create_connection", side_effect=AssertionError),
            patch("sys.stdout", new=io.StringIO()),
        ):
            main()
        self.assertEqual((out / "benchmark.svg").read_text(), benchmark_svg())
        self.assertTrue((out / "benchmark.png").is_file())
        self.assertFalse((out / "benchmark-1.nc").exists())
        actual = (out / "benchmark-2.nc").read_text().splitlines()
        _, selected = compare(prepare(self.path, 2)[0])
        self.assertEqual(actual, [*program(selected.layer)[0], "M2"])
