"""Gravity-mounted entry guides for the Rail 350. Millimetres, +Y into the slot."""

from math import atan, ceil, degrees
from pathlib import Path

import cadquery as cq
from rig import block

HERE = Path(__file__).resolve().parent
SLOT = 312
PANEL = 4
LIFT = 1.9
TOP = 56.6
EDGE = 150.8
PLAY = 0.8
STRAIGHT = 105
JAW = 4.3
DROP = 1.6
OUT = 186
WIDTHS = tuple(295 + 0.5 * i for i in range(9))


def choice(max_width):
    """Choose up, never down. Verify remaining clearance at the narrowest station."""
    if not 295 <= max_width <= 299:
        raise ValueError("Measure stock before choosing a guide")
    return ceil(2 * max_width) / 2


def limit(width, opening):
    """Edge slope bound where a rigid sheet spans the full parallel section.

    Uses W/cos(theta)+L*tan(theta) <= opening. End contact beyond the
    straight, sheet flex and any movement of the stops are outside this bound.
    """
    if width <= 0 or opening <= width:
        raise ValueError("insufficient clearance")
    lo, hi = 0.0, opening / STRAIGHT
    for _ in range(55):
        t = (lo + hi) / 2
        if width * (1 + t * t) ** 0.5 + STRAIGHT * t <= opening:
            lo = t
        else:
            hi = t
    return degrees(atan(lo))


def box(a, b, c, d, e, f):
    return block((a + b) / 2, (c + d) / 2, (e + f) / 2, b - a, d - c, f - e)


def guide(width=297, slot=SLOT, jaw=JAW):
    """Right hand. Broad upper land on the print bed. Mirror this for left."""
    wall = (width + PLAY) / 2
    end = slot / 2
    if not (295 <= width <= 299 and 311 <= slot <= 313 and 4 <= jaw <= 4.5):
        raise ValueError("check stock and opening")
    # Leave 0.8 next to the deck and at least 0.15 to the resting arm.
    # Rear shoulder thickness falls from 1.7 to 1.2 as the jaw opens.
    tongue = box(EDGE, end, -42, -34.3, 52, TOP)
    latch = box(EDGE, end, -40 + jaw, -34.3, 52 - DROP, TOP)
    # Wide flange against the fascia and a toe reaching below the vent ends.
    foot = box(wall, OUT, -43, -40, 35, TOP)
    foot = foot.union(box(151, 158, -43, -40, 9, 36))
    cheek = box(wall, wall + 4, -56, -41, 35, TOP)

    def extrude(xy, z):
        return (
            cq.Workplane("XY", origin=(0, 0, z)).polyline(xy).close().extrude(TOP - z)
        )

    brace = extrude([(wall + 2, -80), (OUT, -42), (OUT - 4, -42), (wall + 2, -74)], 47)
    # Gentle 4 mm flare at each entrance. 105 mm working length per rail.
    rail = (
        extrude(
            [
                (wall, -41),
                (wall, -145),
                (wall + 4, -163),
                (wall + 8, -163),
                (wall + 4, -145),
                (wall + 4, -41),
            ],
            47,
        )
        .edges("|Z and <Y")
        .fillet(1.6)
    )
    return foot.union(cheek).union(brace).union(rail).union(tongue).union(latch)


def pair(width=297, **fit):
    p = guide(width, **fit)
    return {"fenceR": (p, "sun", None), "fenceL": (p.mirror("YZ"), "sun", None)}


def flat(p):
    b = p.val().BoundingBox()
    return p.rotate((0, 0, 0), (1, 0, 0), 180).translate((-b.xmin, b.ymax, TOP))
