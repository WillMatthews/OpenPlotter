"""Synthetic optical exercises. These fixtures cannot qualify real hardware."""

import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from openplotter.measure import analyse
from PIL import Image, ImageOps

from sim.registration_camera import optics as o
from sim.registration_camera.__main__ import page, track
from sim.registration_camera.synthetic import FRAME, HERE, raster, render


class Phone(unittest.TestCase):
    @unittest.skipUnless(
        shutil.which("pdftoppm"), "optional independent PDF raster check"
    )
    def test_print_master(self):
        with TemporaryDirectory() as root:
            file = Path(root) / "sheet"
            subprocess.run(
                [
                    "pdftoppm",
                    "-gray",
                    "-scale-to",
                    "2200",
                    "-singlefile",
                    HERE / "grid.pdf",
                    file,
                ],
                check=True,
            )
            with Image.open(file.with_suffix(".pgm")) as photo:
                self.assertEqual(photo.size, (2200, 1556))
                image = Image.new("L", (2534, 1900), 129)
                image.paste(
                    photo, ((2534 - photo.width) // 2, (1900 - photo.height) // 2)
                )
            _, data = o.grid(image, 342)
            self.assertLess(data["check_rms_mm"], 0.01)

    def test_example(self):
        with TemporaryDirectory() as root:
            out = Path(root) / "run"
            info = page(HERE / "frame.jpg", out)
            self.assertTrue((out / "alignment.png").exists())
            self.assertTrue((out / "profiles.svg").exists())
            pen = info["pen"]
            self.assertLess(
                np.max(np.linalg.norm(FRAME - pen["corners_mm"], axis=1)), 0.01
            )
            self.assertEqual(pen["limits"]["AB"]["conditional"], "unverified")
            self.assertEqual(o.limits(pen, 0.01)["AB"]["conditional"], "outside bound")
            self.assertEqual(
                o.limits(pen, 0.1)["diagonal_difference"]["conditional"], "unresolved"
            )
            with self.assertRaises(ValueError):
                o.limits(pen, 0)
            with self.assertRaises(FileExistsError):
                page(HERE / "frame.jpg", out)

    def test_lens_noise(self):
        for opt in [
            {"width": 1800},
            {
                "width": 2100,
                "pan": (-2, 1),
                "k": (0.031, -0.007),
                "tilt": -1.4,
                "blur": 1.1,
                "noise": 4,
                "quality": 78,
            },
            {
                "width": 2060,
                "k": (-0.053, 0.018),
                "tilt": 1.5,
                "quality": 85,
                "noise": 6,
            },
        ]:
            im = raster(**opt)
            lens, d = o.grid(im, 342)
            self.assertLess(d["check_rms_mm"], 0.012)
            self.assertLess(
                np.max(np.linalg.norm(FRAME - o.frame(im, lens)["corners_mm"], axis=1)),
                0.02,
            )
            np.testing.assert_allclose(lens.k, opt.get("k", (-0.03, 0.008)), atol=0.001)

    def test_print_scale_blind_spot(self):
        # A uniform print error can evade all held-out marks.
        span = (267.2, 150.3)
        im = raster(width=1900, span=span)
        lens, d = o.grid(im, 342)
        self.assertLess(d["check_max_mm"], 0.04)
        self.assertGreater(o.frame(im, lens)["length_mm"]["AB"], 251)
        lens, _ = o.grid(im, 342, span)
        self.assertAlmostEqual(o.frame(im, lens)["length_mm"]["AB"], 250.47, delta=0.02)

    def test_reject_bad_grid_and_ink(self):
        blank = raster(width=1800, mode="grid")
        lens, _ = o.grid(blank, 342)
        with self.assertRaisesRegex(ValueError, "missing pen"):
            o.frame(blank, lens)
        for im in (
            ImageOps.mirror(blank),
            blank.resize((800, 600)),
            raster(width=1800, omit=16),
        ):
            with self.assertRaises(ValueError):
                o.grid(im, 342)
        im = raster(width=1800, bend=1)
        with self.assertRaisesRegex(ValueError, "bow"):
            o.frame(im, o.grid(im, 342)[0])

    def test_differential_measurements(self):
        with TemporaryDirectory() as d:
            root = Path(d)

            def emit(name, mode="grid", **kwargs):
                path = root / f"{name}.jpg"
                path.write_bytes(render(width=1900, field=372, mode=mode, **kwargs))
                return path

            a, b = emit("a"), emit("b", seed=44, tilt=-0.8, pan=(1, -2))
            folder = root / "frames"
            folder.mkdir()

            def run(dest="bad"):
                return track(a, b, folder, root / dest, interval=20)

            with self.assertRaises(ValueError):
                run()
            for i in range(0, 201, 20):
                emit(
                    f"frames/{i:03}",
                    "track",
                    seed=i,
                    pan=(-1 + i * 0.01, i * 0.005),
                    tilt=1 - i * 0.008,
                    left=i * 0.0016,
                    right=-i * 0.0005,
                )
            result = run("out")
            self.assertLess(result["max_control_change_mm"], 0.02)
            np.testing.assert_allclose(
                np.array(result["frames"][-1]["movement_mm"])[6:, 1],
                [0.32, -0.10],
                atol=0.012,
            )
            self.assertEqual(analyse(root / "out")["result"], "unverified")
            control = emit("frames/020", "track", control=0.13)
            with self.assertRaisesRegex(ValueError, "stationary control"):
                run()
            control.write_bytes((folder / "000.jpg").read_bytes())
            with self.assertRaisesRegex(ValueError, "duplicate"):
                run()
            emit("b", k=(0.01, 0))
            with self.assertRaisesRegex(ValueError, "lens model"):
                run()
            self.assertFalse((root / "bad").exists())


if __name__ == "__main__":
    unittest.main()
