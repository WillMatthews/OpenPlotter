"""Render analytic originals through a perturbed camera for regression only."""

import json
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from sim import witness

from .diagnosis import draw as plot_frame
from .optics import CORNERS, GRID, RADIUS

HERE = Path(__file__).resolve().parent
FRAME = CORNERS + np.array([[-0.15, 0.14], [0.32, 0.26], [0.09, -0.11], [-0.38, -0.23]])


def pdf(path):
    from reportlab.lib.units import mm
    from reportlab.pdfgen.canvas import Canvas

    c = Canvas(str(path), pagesize=(297 * mm, 210 * mm), invariant=True)
    c.setTitle(
        "OpenPlotter camera grid / A4 landscape / actual size / asymmetric key at upper left"
    )
    for x, y in GRID:
        c.circle((148.5 + x) * mm, (105 - y) * mm, RADIUS * mm, stroke=0, fill=1)
    c.showPage()
    c.save()


def render(
    mode="frame",
    seed=1,
    field=342,
    width=2280,
    noise=2.5,
    blur=0.7,
    k=(-0.03, 0.008),
    pan=(0, 0),
    tilt=1,
    left=0,
    right=0,
    control=0,
    omit=None,
    frame=FRAME,
    stroke=0.36,
    quality=91,
    tangent=0.000035,
    span=(268, 150),
    bend=0,
):
    height = round(width * 0.75)
    rng = np.random.default_rng(seed)
    aa = 3
    image = Image.new("L", (width * aa, height * aa), 114)
    draw = ImageDraw.Draw(image)

    def project(xy):
        # Explicit oblique pinhole and Brown radial plus unmodelled tangential terms.
        a, b = np.transpose(xy)
        z = 1 + tilt * (a * 0.000084 - b * 0.000066)
        x = (a - 0.016 * b * tilt + pan[0]) / z * 2 / field
        y = (b + 0.014 * a * tilt + pan[1]) / z * 2 / field
        r = x * x + y * y
        d = 1 + k[0] * r + k[1] * r * r
        u = x * d + tangent * (2 * x * y + r + 2 * x * x)
        v = y * d + tangent * (2 * x * y + r + 2 * y * y)
        return aa * np.column_stack((width / 2 * (1 + u), height / 2 + width / 2 * v))

    def poly(coords, value):
        draw.polygon([tuple(i) for i in project(coords)], fill=value)

    def patch(x, y, w, h):
        poly(
            np.array(
                [
                    [x - w / 2, y - h / 2],
                    [x + w / 2, y - h / 2],
                    [x + w / 2, y + h / 2],
                    [x - w / 2, y + h / 2],
                ]
            ),
            235,
        )

    def dot(centre, r):
        t = np.arange(96) * np.pi / 48
        poly(centre + np.column_stack([r * np.cos(t), r * np.sin(t)]), 18)

    if mode == "track":
        patch(0, 46.5, 297, 210)
        for x in (-166, 166):
            patch(x, 0, 28, 70)
        for i, (x, y) in enumerate(witness.POINTS):
            if i != omit:
                dot(
                    [x, y + {4: control, 6: left, 7: right}.get(i, 0)],
                    2 if i < 6 else 1.5,
                )
    else:
        patch(0, 0, 297, 210)
        for i, c in enumerate(GRID):
            if i != omit:
                dot(c * np.array(span) / [268, 150], RADIUS)
        if mode == "frame":
            for i, a in enumerate(frame):
                b = frame[(i + 1) % 4]
                path = np.linspace(a, b, 384)
                if i == 0:
                    path[:, 1] += bend * np.sin(np.linspace(0, np.pi, len(path)))
                normal = np.array([b[1] - a[1], a[0] - b[0]]) * (
                    stroke / 2 / np.linalg.norm(b - a)
                )
                poly(np.vstack((path + normal, path[::-1] - normal)), 25)
    image = image.resize((width, height), Image.Resampling.LANCZOS).filter(
        ImageFilter.GaussianBlur(blur)
    )
    gain = np.linspace(0.86, 1, width, dtype=np.float32)
    data = (
        np.asarray(image) * gain
        + rng.standard_normal((height, width), dtype=np.float32) * noise
    )
    image = Image.fromarray(data.clip(0, 255).round().astype(np.uint8))
    raw = BytesIO()
    image.save(raw, format="JPEG", quality=quality)
    return raw.getvalue()


def raster(**kwargs):
    raw = BytesIO(render(**kwargs))
    return Image.open(raw).convert("L")


def publish():
    from .__main__ import FIT, MOVING, TEST, calibration, machine, preview

    pdf(HERE / "grid.pdf")
    src = HERE / "frame.jpg"
    src.write_bytes(render(width=3072, pan=(1.6, -2.3)))
    info, page = calibration(src, 342, (268, 150), True)
    plot_frame(info, HERE / "profiles.svg", synthetic=True)
    page.thumbnail((1450, 1200))
    page.save(HERE / "annotated.png", optimize=True)
    image = raster(
        mode="track", width=2400, field=372, pan=(1, 1), left=0.32, right=-0.10
    )
    raw, mm = machine(image, 372, (-0.03, 0.008))
    view = preview(image, raw, [FIT] * 4 + [TEST] * 2 + [MOVING] * 2, 2400 / 372)
    view = view.crop((0, 620, 2400, 1180))
    view.thumbnail((1450, 800))
    view.save(HERE / "motion.png", optimize=True)
    print(
        json.dumps(
            {
                "check_rms": info["check_rms_mm"],
                "lengths": info["pen"]["length_mm"],
                "max_corner_error": float(
                    np.max(np.linalg.norm(FRAME - info["pen"]["corners_mm"], axis=1))
                ),
                "reference_sample": mm.tolist(),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    publish()
