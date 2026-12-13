"""Write a dimensioned A4 test sheet and preview without contacting the plotter."""

import argparse
from math import acos, ceil, cos, hypot, pi, sin
from pathlib import Path

from .job import HEIGHT, WIDTH, Layer, Point, preview, program

FRAME = (250, 180)
DIAMETERS = (2, 5, 10, 20, 40, 80, 120, 150)


def circle(x: float, y: float, diameter: float) -> list[Point]:
    """Keep polygon sagitta below 0.005 mm and include the four axis extrema."""
    r = diameter / 2
    count = 4 * ceil(pi / (4 * acos(1 - 0.005 / r)))
    angles = (2 * pi * i / count for i in range(count))
    points = [(round(x + r * cos(t), 3), round(y + r * sin(t), 3)) for t in angles]
    return points + [points[0]]


def pattern(frame_only=False) -> Layer:
    """Build directly in mm so neither SVG fitting nor path merging alters the trial."""
    w, h = FRAME
    x, y = (WIDTH - w) / 2, (HEIGHT - h) / 2
    paths = [[(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]]
    if not frame_only:
        paths.extend(circle(90, 97.5, diameter) for diameter in DIAMETERS)
        paths.append(circle(230, 160, 10))  # single-pass line width reference
        repeat = circle(194, 160, 10)
        for row in range(80):
            # Interleaving forces both axes to travel away and back between passes.
            if row % 8 == 0:
                paths.append(repeat)
            y = 21 + row * 0.75
            stroke = [(180, y), (243, y)]
            paths.append(stroke if row % 2 == 0 else stroke[::-1])
        # A one-point path in program() lowers and lifts without drawing a line.
        for row in range(6):
            for col in range(8):
                paths.append([(180 + col * 9, 94 + row * 8)])
    return Layer(1, "#202931", paths)


def generate(out: Path, frame_only=False):
    sheet = pattern(frame_only)
    commands, ink, seconds = program(sheet)
    out.mkdir(parents=True, exist_ok=True)
    stem = "frame" if frame_only else "calibration"
    # Pillow needs two endpoints to make a stationary pen contact visible.
    visible = [line if len(line) > 1 else line * 2 for line in sheet.paths]
    preview([Layer(1, sheet.color, visible)], out / f"{stem}.png")
    (out / f"{stem}.nc").write_text("\n".join([*commands, "M2", ""]), encoding="ascii")
    print(
        f"{out / stem} (.nc and .png)    {ink:.1f} mm pen down    {seconds:.1f} s estimate"
    )
    print(f"Frame {FRAME[0]} × {FRAME[1]} mm    diagonal {hypot(*FRAME):.3f} mm")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("plots"))
    parser.add_argument(
        "--frame-only",
        action="store_true",
        help="just the scale and squareness rectangle",
    )
    args = parser.parse_args()
    generate(args.out, args.frame_only)


if __name__ == "__main__":
    main()
