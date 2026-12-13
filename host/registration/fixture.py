"""Synthetic flatbed and phone examples from the published PDF and actual virtual moves."""

import argparse
import subprocess
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .ladder import analyse, chart, commands, virtual

HERE = Path(__file__).parent
DPI = 300


def paper():
    # Rasterise the real vector target. No user-supplied shell arguments.
    result = subprocess.run(
        ["pdftoppm", "-r", str(DPI), "-singlefile", "-gray", str(HERE / "target.pdf")],
        check=True,
        stdout=subprocess.PIPE,
        timeout=15,
    )
    return Image.open(BytesIO(result.stdout)).convert("L")


def synthetic(
    image, *, phone=False, left=0.30, right=-0.12, omit=None, split=None, width=0.36
):
    page = image.copy()
    scale = DPI / 25.4
    marks = [m for m in virtual.run(commands()).moves if m.drawing and m.start != m.end]
    for i, m in enumerate(marks):
        if i == omit:
            continue
        # Paper coordinates directly from machine G53. Include print shift,
        # +1.2 per mille feed scale error and skew of 0.15 mm per 100 mm.
        x1, x2 = m.start[0] + 16.5, m.end[0] + 16.5
        y = 207 - m.start[1] + 0.32 - 0.0012 * (m.start[1] - 7.5)
        if i > 28:
            y -= left if x1 < 148.5 else right
        for shift in (0, 1.1) if i == split else (0,):
            # Supersample a small patch instead of keeping a 4800 dpi page in memory.
            x0, y0 = round(scale * (x1 - 1)), round(scale * (y - 2.5))
            box = (x0, y0, x0 + round(8 * scale), y0 + round(5 * scale))
            patch = page.crop(box)
            aa = 16
            high = patch.resize((aa * patch.width, aa * patch.height))
            pts = [
                (
                    aa * ((x + 0.23) * scale - x0),
                    aa * ((y + shift + dy + 0.0015 * (x - 148.5)) * scale - y0),
                )
                for x, dy in [
                    (x1, -width / 2),
                    (x2, -width / 2),
                    (x2, width / 2),
                    (x1, width / 2),
                ]
            ]
            ImageDraw.Draw(high).polygon(pts, 22)
            page.paste(high.resize(patch.size, Image.Resampling.LANCZOS), box)
    if phone:
        # Projective inverse map independent of the camera fitter. A mild tilt,
        # off-centre crop, brightness gradient, noise, blur and JPEG compression.
        w, h = 2736, 2052
        plane = np.array(
            [
                [1, 0.012, -w / 2 + 4],
                [-0.012, 1, -h / 2 - 13],
                [0.000008, -0.000007, 1.0],
            ]
        )
        m = (
            np.array(
                [
                    [scale / 8, 0, page.width / 2],
                    [0, scale / 8, page.height / 2],
                    [0, 0, 1],
                ]
            )
            @ plane
        )
        page = page.transform(
            (w, h),
            Image.Transform.PERSPECTIVE,
            m.flatten()[:8],
            Image.Resampling.BICUBIC,
            fillcolor=134,
        )
        rng = np.random.default_rng(420)
        values = np.asarray(page.filter(ImageFilter.GaussianBlur(0.72))) * np.linspace(
            0.84, 0.96, w, dtype=np.float32
        )
        values += rng.standard_normal(values.shape, dtype=np.float32) * 3
        out = BytesIO()
        Image.fromarray(np.clip(values, 0, 255).astype("uint8")).save(
            out, format="JPEG", quality=87
        )
        out.seek(0)
        return out.getvalue()
    return page.filter(ImageFilter.GaussianBlur(0.6))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    folder = p.parse_args().folder
    folder.mkdir(parents=True)
    grid = paper()
    synthetic(grid).save(folder / "flatbed.png")
    (folder / "phone.jpg").write_bytes(synthetic(grid, phone=True))
    with Image.open(folder / "phone.jpg") as image:
        result, _ = analyse(image, field=342)
    chart(result, folder / "example.svg", example=True)
