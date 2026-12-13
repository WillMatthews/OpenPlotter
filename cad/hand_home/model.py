"""MKS 350 mm hand feed. ESE-11SV1 pointing right at the pen plate."""

import math
from functools import cache
from pathlib import Path

import cadquery as cq
from case import on_bed
from motion import vertical
from rig import block, check, round_x
from verify import check_stl

HERE = Path(__file__).resolve().parent
TRIP = -132.0
EDGE = -18.0
FREE, MAKE, FULL = 8.5, 7.75, 6.1
PLANE = TRIP + EDGE - MAKE
Y, Z = 32.25, 83.5
NUTS = (-168, -154)
ADJUST = 0.50
LO, HI = -133, 130.3
PINS = [(y, z, 1.15) for y in (-1.65, 1.65) for z in (0.15, 3.4)] + [(0, 2.45, 1.30)]


def box(a, b, c, d, e, f):
    return block((a + b) / 2, (c + d) / 2, (e + f) / 2, b - a, d - c, f - e)


@cache
def carrier():
    # Inverted on the bed. The screw heads bear on the same flat face.
    part = box(-174, -148, 48, 67, 92, 96)
    part = part.union(box(-174, PLANE, 27, 50, 92, 96))
    part = part.union(box(PLANE - 1.6, PLANE, 27, 38, 80.5, 93))
    for y in (27, 36):
        part = part.union(box(-164, PLANE, y, y + 2, 80.5, 93))
    for y, z, diam in PINS:
        part = part.cut(round_x(PLANE - 0.8, Y + y, Z + z, 4, diam))
    for x in NUTS:
        part = part.cut(vertical(x, 58, 91, 6, 3.5))
    # Flat underside of the saddle takes the pair. Lace through the two slots.
    part = part.union(box(-170, -165, 30, 35, 87.7, 93))
    for y in (29, 36):
        part = part.cut(block(-167.5, y, 94, 2.8, 1.6, 6))
    return part


@cache
def fixed():
    body = box(PLANE, PLANE + 4.9, Y - 2.15, Y + 2.15, Z - 1.55, Z + 4.85)
    body = body.union(block(PLANE + 5.4, Y, Z, 1, 1.9, 1.9))
    for y, z, d in PINS:
        a = 1 if y == 0 else 2.7
        body = body.union(
            round_x(PLANE - a / 2 + 0.025, Y + y, Z + z, a + 0.05, d - 0.13)
        )
    data = {
        "carrier": (carrier(), "ink", "flip"),
        "switch": (body, "blue", None),
        "joints": (
            box(PLANE - 4, PLANE - 2.7, Y - 2.4, Y + 2.4, Z - 0.65, Z + 4.25),
            "grey",
            None,
        ),
    }
    for i, x in enumerate(NUTS):
        data[f"screw{i}"] = (
            vertical(x, 58, 92, 4, 3).union(vertical(x, 58, 96, 3, 5.5)),
            "grey",
            None,
        )
    for i, y in enumerate((Y - 1.65, Y + 1.65)):
        data[f"tail{i}"] = (
            round_x((-187 + PLANE - 4) / 2, y, Z + 3.4, 187 + PLANE - 4, 1.6),
            "orange" if i else "ink",
            None,
        )
    return data


def extension(x, offset=0):
    if not (LO <= x <= HI and abs(offset) <= ADJUST):
        raise ValueError("outside verified stroke or adjustment")
    value = min(FREE, x + EDGE - PLANE - offset)
    if not math.isfinite(value) or value < FULL:
        raise ValueError("plunger beyond full stroke")
    return value


def build(x=0, offset=0):
    """Installed overlay only. X is the physical pen coordinate, offset shifts the bracket."""
    tip = extension(x, offset)
    data = fixed() | {
        "tip": (round_x(PLANE + (tip + 5.9) / 2, Y, Z, tip - 5.9, 1.27), "sun", None)
    }
    return {
        "home_" + k: (p.translate((offset, 0, 0)), colour, bed)
        for k, (p, colour, bed) in data.items()
    }


def print_part():
    return on_bed(carrier().rotate((0, 0, 0), (1, 0, 0), 180), None)


def export():
    mesh = HERE / "carrier.stl"
    cq.exporters.export(print_part(), str(mesh), tolerance=0.01, angularTolerance=0.08)
    check_stl(mesh)
    parts = build(TRIP)
    check(parts)
    result = cq.Assembly(name="MKS_contact")
    shades = {
        "ink": "193943",
        "orange": "d26931",
        "grey": "a8b1af",
        "blue": "3c768e",
        "sun": "eeaa3f",
    }
    for k, (p, col, _) in parts.items():
        result.add(
            p, name=k, color=cq.Color(*(v / 255 for v in bytes.fromhex(shades[col])))
        )
    path = HERE / "home.step"
    result.export(str(path))
    solids = cq.importers.importStep(str(path)).solids().vals()
    if len(solids) != len(parts) or not all(p.isValid() for p in solids):
        raise ValueError("STEP readback")
    print(
        "STEP",
        len(solids),
        "solids,",
        round(carrier().val().Volume() / 1000, 2),
        "cm3",
        flush=True,
    )


if __name__ == "__main__":
    export()
