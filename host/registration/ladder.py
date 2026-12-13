"""A single reversal, sampled at seven stations beside each wheel track."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from openplotter import job, virtual
from PIL import ImageDraw, ImageOps
from scipy import ndimage

from sim.registration_camera import optics
from sim.registration_camera.__main__ import load

from .chart import chart

EDGES = (-116, 116)
STATIONS = tuple(7.5 + 30 * i for i in range(7))
TURN = 193
GAP = 8
HALF = 3
SPAN = (268, 150)


def pattern():
    # Logical coordinates in mm, X rightwards, Y towards rear. Do not optimise.
    paths = []

    def tick(x, y):
        paths.append([(130 + x - HALF, y), (130 + x + HALF, y)])

    for y in STATIONS:
        for x in EDGES:
            tick(x - GAP, y)
            tick(x + GAP, y)
    tick(0, TURN)
    for y in reversed(STATIONS):
        for x in EDGES:
            tick(x, y)
    return job.Layer(1, "#10263c", paths)


def commands():
    blocks, _, _ = job.program(pattern())
    return [*blocks, "M2"]


def make(folder):
    lines = commands()
    run = virtual.run(lines)
    if (
        run.position != virtual.PARK
        or sum(m.drawing and m.start != m.end for m in run.moves) != 43
    ):
        raise ValueError("Unexpected virtual plot. Check the planner.")
    folder.mkdir(parents=True)
    (folder / "ladder.nc").write_text("\n".join(lines) + "\n", encoding="ascii")
    job.preview([pattern()], folder / "pen.png")
    print(f"43 marks, virtual time {run.seconds:.1f} s, final position {run.position}")


def profiles(im, optic, xy, across, offset):
    probe = np.empty((len(xy), len(across), len(offset), 2))
    probe[..., 0] = xy[:, 0, None, None] + across[None, :, None]
    probe[..., 1] = xy[:, 1, None, None] + offset
    uv = optic.forward(probe)
    if (uv < 1).any() or (uv > np.asarray(im.size) - 1).any():
        raise ValueError("Clipped stroke search")
    grey = ndimage.map_coordinates(
        np.asarray(im), np.moveaxis(uv[..., ::-1] - 0.5, -1, 0), order=1, output=float
    )
    return np.percentile(grey, 85, axis=2, keepdims=True) - grey


def centres(im, optic, xy):
    """Sample 11 vertical profiles in the central 2 mm of each 6 mm tick."""
    offset = np.linspace(-3, 3, 121)
    ink = profiles(im, optic, xy, np.linspace(-1, 1, 11), offset)
    peak = ink.max(axis=2)
    dark = ink > peak[..., None] * 0.45
    width = dark.sum(axis=2)
    runs = np.sum(np.diff(dark.astype(int), axis=2) > 0, axis=2)
    good = (
        (peak > 80)
        & (width >= 3)
        & (width <= 18)
        & (runs == 1)
        & ~dark[..., :10].any(axis=2)
        & ~dark[..., -10:].any(axis=2)
    )
    if not good.all():
        x, y = xy[np.argwhere(~good)[0, 0]]
        raise ValueError(
            f"Missing, split or broad mark near page X {x + 148.5:g}, Y {y + 105:g} mm from top left"
        )
    weights = np.maximum(ink - 6, 0) * (
        np.abs(offset - offset[ink.argmax(axis=2)][..., None]) < 0.65
    )
    shifts = (weights @ offset) / weights.sum(axis=2)
    if np.ptp(shifts, axis=1).max() > 0.15:
        raise ValueError("Unstable mark centre. Inspect smearing or tilt.")
    # A single continuous line through all three probes could yield a
    # spurious perfect result. Require a clear strip between adjacent marks.
    groups = xy[:-1].reshape(-1, 3, 2)
    gaps = ((groups[:, 1:] + groups[:, :-1]) / 2).reshape(-1, 2)
    gap_ink = profiles(im, optic, gaps, np.linspace(-2, 2, 41), offset)
    blank = gap_ink.max(axis=2) < 65
    runs = np.lib.stride_tricks.sliding_window_view(blank, 5, axis=1)
    if not runs.all(axis=2).any(axis=1).all():
        raise ValueError("Joined marks. Check pen lift, ink spread and loading.")
    return np.median(shifts, axis=1), np.ptp(shifts, axis=1)


def analyse(image, *, field=None, span=SPAN, bound=None):
    if bound is not None and not 0 < bound <= 3:
        raise ValueError("Use a positive mark bound within the 3 mm search window")
    border = 0
    if field is None:
        # For a flatbed scanned to full page, extend only the blank search margin.
        if abs(image.width / image.height - 297 / 210) > 0.02:
            raise ValueError("Use full A4 landscape or specify phone --field-mm")
        border = round(16 * image.width / 297)
        image = ImageOps.expand(image, border, 255)
        field = 297 * image.width / (image.width - 2 * border)
    optic, info = optics.grid(image, field, span)
    xy = np.array(
        [(x + d, 102 - y) for y in STATIONS for x in EDGES for d in (-GAP, 0, GAP)]
        + [(0, 102 - TURN)]
    )
    delta, scatter = centres(image, optic, xy)
    # Positive error is always towards the rear (+ machine Y), opposite photo Y.
    a, back, b = (-delta[:-1].reshape(len(STATIONS), 2, 3)).transpose(2, 0, 1)
    out = (a + b) / 2
    diff = back - out
    rows = []
    for j, y in enumerate(STATIONS):
        row = {"command_y": y}
        for k, edge in enumerate(("left", "right")):
            row.update(
                {
                    f"{edge}_{key}": float(value[j, k])
                    for key, value in [
                        ("first", a),
                        ("last", b),
                        ("out", out),
                        ("back", back),
                        ("change", diff),
                    ]
                }
            )
        row["common"] = float(diff[j].mean())
        row["differential"] = float(diff[j, 1] - diff[j, 0])
        rows.append(row)
    info.update(
        field_mm=field,
        padding_px=border,
        units="mm, +Y towards rear",
        rows=rows,
        turn_error_mm=float(-delta[-1]),
        span_error_out_mm=(out[-1] - out[0]).tolist(),
        span_error_back_mm=(back[-1] - back[0]).tolist(),
        max_abs_change_mm=float(abs(diff).max()),
        max_abs_bracket_mm=float(abs(b - a).max()),
        max_abs_differential_mm=max(abs(r["differential"]) for r in rows),
        max_profile_range_mm=float(scatter.max()),
        conditional_allowance_mm=None
        if bound is None
        else {
            "mark": bound,
            "change_common_or_span": 2 * bound,
            "differential": 4 * bound,
        },
    )
    result = image.convert("RGB")
    draw = ImageDraw.Draw(result)
    scale = image.width / field
    for pt, check in zip(info["centres_px"], optics.CHECK):
        x, y = pt
        r = scale * 2.3
        draw.ellipse(
            (x - r, y - r, x + r, y + r),
            outline="#8647b9" if check else "#148581",
            width=2,
        )
    for i, (x, y) in enumerate(xy):
        points = optic.forward(np.array([[x - 1, y + delta[i]], [x + 1, y + delta[i]]]))
        draw.line(
            [tuple(p) for p in points],
            fill="#eb6b29" if i % 3 == 1 else "#00b7d6",
            width=max(1, round(scale * 0.15)),
        )
    return info, result


def read(path, folder, **options):
    image, source = load(path)
    info, view = analyse(image, **options)
    folder.mkdir(parents=True)
    (folder / "result.json").write_text(
        json.dumps(source | info, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    with (folder / "rows.csv").open("w", newline="", encoding="utf8") as handle:
        writer = csv.DictWriter(handle, fieldnames=info["rows"][0].keys())
        writer.writeheader()
        writer.writerows(info["rows"])
    chart(info, folder / "profile.svg")
    view.save(folder / "alignment.png")
    print("Estimated changes (mm, positive towards rear). No qualification verdict.")
    print("     Y     Left    Right   Common      R-L")
    for row in info["rows"]:
        print(
            f"{row['command_y']:6.1f}"
            + "".join(
                f"{row[k]:+9.3f}"
                for k in ["left_change", "right_change", "common", "differential"]
            )
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    generate = sub.add_parser(
        "make", help="Generate ordered manual NC file and pen preview"
    )
    generate.add_argument("folder", type=Path)
    scan = sub.add_parser("read", help="Measure a completed scan or phone image")
    scan.add_argument("image", type=Path)
    scan.add_argument("folder", type=Path)
    scan.add_argument(
        "--field-mm", type=float, help="Camera field width, omit for A4 flatbed scans"
    )
    scan.add_argument("--span", type=float, nargs=2, default=SPAN, metavar=("X", "Y"))
    scan.add_argument("--bound-mm", type=float, help="Independent error bound per mark")
    args = parser.parse_args()
    try:
        if args.mode == "make":
            make(args.folder)
        else:
            read(
                args.image,
                args.folder,
                field=args.field_mm,
                span=args.span,
                bound=args.bound_mm,
            )
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
