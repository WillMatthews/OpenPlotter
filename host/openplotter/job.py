"""Geometry in mm. Machine zero is the front left of the printable rectangle."""

from dataclasses import dataclass
from math import hypot, isfinite
from pathlib import Path

import vpype as vp
from PIL import Image, ImageDraw
from vpype_cli import execute

WIDTH, HEIGHT = 260, 195
MM = 96 / 25.4
DRAW, MOVE = 20, 40
DWELL = 0.08
Point = tuple[float, float]


@dataclass
class Layer:
    number: int
    color: str
    paths: list[list[Point]]


def prepare(path: Path, layer="all", fit=True, *, sort=True) -> list[Layer]:
    # vpype flattens curves in source units. Re-read small drawings at the
    # intended plot resolution before fitting to avoid magnifying coarse chords.
    scale = 1.0
    for _ in range(2):
        sampled_at = scale
        doc = vp.read_svg_by_attributes(
            str(path), ["stroke"], quantization=0.2 * MM / sampled_at, crop=False
        )
        if not doc.layers:
            raise ValueError("no vector paths in SVG")
        x, y, right, bottom = doc.bounds()
        w, h = right - x, bottom - y
        if not all(isfinite(v) for v in (x, y, w, h)) or max(w, h) <= 0:
            raise ValueError("empty or non-finite drawing")
        if not fit:
            break
        scale = min(
            WIDTH * MM / w if w else float("inf"),
            HEIGHT * MM / h if h else float("inf"),
        )
        if scale <= sampled_at:
            break
    if not fit and (w > WIDTH * MM + 1e-7 or h > HEIGHT * MM + 1e-7):
        raise ValueError("drawing exceeds 260 by 195 mm at original size")
    doc.translate(-(x + w / 2), -(y + h / 2))
    doc.scale(scale)
    # Fit the complete drawing for registration, then skip the expensive
    # merge and sort work on colours the operator did not select.
    if layer != "all":
        for i in list(doc.layers):
            if str(i) != str(layer):
                del doc.layers[i]
        if not doc.layers:
            raise ValueError("no drawable paths for selected layer")
    pipeline = "linemerge --tolerance 0.02mm linesimplify --tolerance 0.005mm"
    doc = execute(pipeline + (" linesort" if sort else ""), doc)
    layers = []
    for i, lines in doc.layers.items():
        paths = []
        for line in lines:
            points = []
            for v in line:
                p = (
                    round(WIDTH / 2 + v.real / MM, 3),
                    round(HEIGHT / 2 - v.imag / MM, 3),
                )
                if not points or p != points[-1]:
                    points.append(p)
            if len(points) > 1:
                paths.append(points)
        if paths:
            color = lines.property(vp.METADATA_FIELD_COLOR)
            layers.append(Layer(i, str(color or "#202931")[:7], paths))
    if not layers:
        raise ValueError("no drawable paths for selected layer")
    return layers


def program(layer: Layer, *, draw_speed: int = DRAW):
    if type(draw_speed) is not int or not 1 <= draw_speed <= MOVE:
        raise ValueError(f"choose whole mm/s between 1 and {MOVE}")
    commands = ["G21 G90 G94"]
    ink = travel = 0.0
    pos = (0.0, 0.0)

    def pen(z):
        commands.extend([f"G53 G1 Z{z} F2400", f"G4 P{DWELL:.3f}"])

    def move(point, draw):
        nonlocal ink, travel, pos
        x, y = point
        if not (isfinite(x) and isfinite(y) and 0 <= x <= WIDTH and 0 <= y <= HEIGHT):
            raise ValueError(f"point outside machine limits: {point}")
        length = hypot(x - pos[0], y - pos[1])
        if draw:
            ink += length
        else:
            travel += length
        commands.append(
            f"G53 G1 X{x + 2:.3f} Y{y:.3f} F{60 * (draw_speed if draw else MOVE)}"
        )
        pos = point

    pen(4)
    for line in layer.paths:
        move(line[0], False)
        pen(0)
        for point in line[1:]:
            move(point, True)
        pen(4)
    move((0.0, 0.0), False)
    commands.append("G4 P0.1")
    seconds = (
        ink / draw_speed
        + travel / MOVE
        + len(layer.paths) * 2 * (DWELL + 4 / 40)
        + DWELL
        + 0.1
    )
    return commands, ink, seconds


def preview(layers, path):
    image = Image.new("RGB", (297 * 6, 210 * 6), "white")
    draw = ImageDraw.Draw(image)
    for layer in layers:
        for line in layer.paths:
            draw.line(
                [((x + 18.5) * 6, (HEIGHT - y + 12) * 6) for x, y in line],
                fill=layer.color,
                width=2,
            )
    image.save(path)
