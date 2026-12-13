"""Check the assembled pocket version with extended deck and lining envelope."""

from functools import lru_cache

import basket as b
import cadquery as cq
import integration
import numpy as np
import pocket_lift
import pocket_stops
from motion import vertical
from rig import OUT, block, check, tube

DEST = OUT / "shelf"


def profile(points, x, width):
    return cq.Workplane("YZ", origin=(x, 0, 0)).polyline(points).close().extrude(width)


@lru_cache(maxsize=1)
def shell():
    u = -b.REAR
    v = -b.FRONT
    z = b.RIM - 4
    a = -b.FOLD_REAR
    c = -b.FOLD_FRONT
    low = b.FLOOR
    inside = [(u, z), (a, low), (c, low), (v, z)]
    body = profile(
        inside
        + [(v - 0.7, z), (c - 0.7, low - 0.7), (a + 0.7, low - 0.7), (u + 0.7, z)],
        -159,
        318,
    )
    end = profile(inside, 159, 0.7)
    parts = {
        "pocket": (body, "slate", None),
        "gussetR": (end, "slate", None),
        "gussetL": (end.mirror("YZ"), "slate", None),
    }
    for key, y in (("rear", u), ("front", v)):
        tape = tube(0, y, b.RIM, 300, 5.2, 4.4)
        tape = tape.union(block(0, y, z + 0.8, 300, 0.6, 1.6))
        parts[key + "_hem"] = (tape, "slate", None)
    parts["floor_strip"] = (
        block(0, -85.5, low - 1.55, 310, 23, 1).edges("|Z").fillet(3),
        "teal",
        None,
    )
    return parts


def mounting(base):
    parts = {}
    for x in (-165, 165):
        for y in (-12, -31):
            base = base.cut(vertical(x, y, -13, 10, 2.5))
            cone = cq.Solid.makeCone(2.85, 1.2, 1.65, cq.Vector(x, y, -15.95))
            screw = vertical(x, y, -14.3, 10.3, 2.4).union(cone)
            parts[f"hang_fix_{x}_{y}"] = (screw, "grey", None)
    parts["base"] = (base, "wood", None)
    return parts


def hanging(length):
    x, d, _ = b.drape(length, 1800 * b.WIDTH * 0.103**3 / 12, samples=61)
    # Polyline through the face of a 0.1 paper strip. Resolve the turning
    # direction at every vertex for a constant thickness along the free length.
    theta = np.arctan2(np.gradient(d), np.gradient(x))
    theta[0] = 0
    coords = np.stack([b.EXIT_Y - x, b.MID - d], axis=1)
    delta = np.stack([-np.sin(theta), np.cos(theta)], axis=1) * 0.05
    upper = coords + delta
    lower = coords - delta
    y = b.EXIT_Y + 210 - length
    points = [
        (y, b.MID + 0.05),
        tuple(upper[0]),
        (b.EXIT_Y - 0.6, b.MID + 0.05),
        *map(tuple, upper[1:]),
        *map(tuple, lower[:0:-1]),
        (b.EXIT_Y - 0.6, b.MID - 0.05),
        tuple(lower[0]),
        (y, b.MID - 0.05),
    ]
    return profile(points, -148.5, 297)


def build(**opts):
    parts = pocket_stops.install(pocket_lift.install(integration.build(**opts)))
    parts.update(mounting(parts["base"][0]))
    parts.update(shell())
    deck = parts["deck"][0].union(block(0, -46.5, 53.1, 300, 15, 2))
    parts["deck"] = (deck, "cream", None)
    if opts.get("rear", 3) == 3:
        parts["sheet"] = (hanging(146), "paper", None)
    return parts


def export():
    DEST.mkdir(exist_ok=True, parents=True)
    for name in ("draw", "registered", "handoff", "eject"):
        items = build(**integration.POSES[name])
        print(name, len(items), flush=True)
        if name == "eject":
            # Endpoint only. Check actual capture and release in transport.
            del items["sheet"]
        check(items)
        if name == "draw":
            assembly = cq.Assembly(name="Shelf")
            for n, (p, _, _) in items.items():
                assembly.add(p, name=n)
            assembly.export(str(DEST / "shelf.step"))
            for n in ("base", "deck"):
                cq.exporters.export(items[n][0], str(DEST / (n + ".step")))


if __name__ == "__main__":
    export()
