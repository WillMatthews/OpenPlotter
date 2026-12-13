"""FEETECH FS90 trial seat and front rolling cable loop. Millimetres."""

from functools import cache
from math import pi

import cadquery as cq
import motion as m
import sweep
from case import cabinet_frame, on_bed
from rig import OUT, block, check
from verify import check_stl

DEST = OUT / "pen_drive"
R = 19.0
FIX = 20.0
LEAD = 174.0
END = 27.0
FRONT = -29.0
LOW = 102.0
HIGH = LOW + 2 * R
EARS = (8.35, 35.35)
Z = m.HORN_Z


@cache
def body():
    # 23 mm from rear to top of box. Circular cap extends to 27.3.
    p = block(21.85, 10.5, Z, 23.2, 23, 12.5)
    p = p.union(block(21.85, 4.4, Z, 32.6, 2.4, 11.8))
    p = p.union(m.y_hole(16.5, -3.15, Z, 4.3, 12.5))
    p = p.union(m.y_hole(22.75, -3.15, Z, 4.3, 6.25))
    # Exposed spline to horn hub. The mating section inside the horn is omitted.
    p = p.union(m.y_hole(16.5, -6.4, Z, 2.2, 4.8))
    for x in EARS:
        p = p.cut(m.y_hole(x, 4.4, Z, 5, 2))
    return p


@cache
def seat():
    # Remove only the old strap shelf. Keep the block and original sleeve.
    p = m.carriage().cut(block(22.25, 10, 78, 24, 42, 4))
    p = p.union(block(24.75, 15.5, 78, 36.5, 33, 3))
    for i, x in enumerate(EARS):
        p = p.union(block(x, 8.6, 84, 3.3, 6, 15))
        p = p.cut(m.y_hole(x, 8.6, Z, 8, 1.65))
    return p


@cache
def mast():
    # Seat the upright on the right edge. Guide the fixed-on-carriage pigtail
    # from the back of the servo to the high tangent above the sill.
    p = block(40.5, 2, 110, 4.5, 6, 61)
    p = p.union(block(40.5, -14, 140, 4.5, 38, 4))
    p = p.union(block(34.875, FRONT, HIGH + 3, 15.75, 8, 4))
    # Recess the landing for a cable that leaves to the left.
    p = p.cut(block(31.5, FRONT, HIGH, 12, 6, 2.2))
    return p


def bend(x):
    """Moving end travels with the pen. The bend moves at half speed."""
    if not sweep.LEFT <= x <= sweep.RIGHT:
        raise ValueError("outside X travel")
    return (FIX + x + END - LEAD) / 2


def length(x):
    u = bend(x)
    return FIX - u + pi * R + x + END - u


def ribbon(x):
    # 5.2 wide by 2 thick envelope. Full half circle and two tangent legs.
    a = x + END
    b = bend(x)
    p = (
        cq.Workplane("XZ", origin=(0, FRONT + 2.6, 0))
        .moveTo(FIX, LOW - 1)
        .lineTo(b, LOW - 1)
        .threePointArc((b - R - 1, LOW + R), (b, HIGH + 1))
        .lineTo(a, HIGH + 1)
        .lineTo(a, HIGH - 1)
        .lineTo(b, HIGH - 1)
        .threePointArc((b - R + 1, LOW + R), (b, LOW + 1))
        .lineTo(FIX, LOW + 1)
        .close()
        .extrude(5.2)
    )
    return p


@cache
def additions():
    parts = {"seat": seat(), "fs90": body(), "mast": mast()}
    for i, x in enumerate(EARS):
        parts["screw" + str(i)] = m.y_hole(x, 7.2, Z, 8, 1.6).union(
            m.y_hole(x, 2.3, Z, 1.8, 3.8)
        )
    return parts


@cache
def guide(left, right):
    # Half-millimetre lateral freedom per side. Bond to the inclined sill.
    from math import radians, tan

    y1, y2 = FRONT - 4.5, FRONT + 4.5

    def base(y):
        return 112 + (y - 110) * tan(radians(7)) + 0.15

    a = LOW - 1.1
    return (
        cq.Workplane("YZ", origin=(left, 0, 0))
        .polyline(
            [
                (y1, base(y1)),
                (y2, base(y2)),
                (y2, a + 3.2),
                (y2 - 1.4, a + 3.2),
                (y2 - 1.4, a),
                (y1 + 1.4, a),
                (y1 + 1.4, a + 3.2),
                (y1, a + 3.2),
            ]
        )
        .close()
        .extrude(right - left)
    )


def track():
    return {"railL": guide(-161, -2.1), "railR": guide(-1.9, 161)}


def pose(x, lift):
    moving = m.moving(x, lift, 12)
    del moving["servo"], moving["carriage"]
    moving.update(
        sweep.pack({n: p.translate((x, 0, 0)) for n, p in additions().items()})
    )
    moving["loop"] = (ribbon(x), "orange", False)
    moving.update(sweep.pack(track()))
    return moving


def trial():
    import pocket_lift

    fixed = cabinet_frame()
    del fixed["insert"]
    fixed.update(m.gantry())
    fixed["right_hanger"] = (pocket_lift.link(), "grey", False)
    fixes, slide = sweep.installed()
    fixed.update(sweep.pack(fixes))
    for x in (0, -132, 130):
        for lift in (0, 4):
            moving = pose(x, lift)
            moving.update(
                sweep.pack({n: p.translate((x, 0, 0)) for n, p in slide.items()})
            )
            print(x, lift, flush=True)
            check(moving | fixed)
    # Sweep only new rigid parts here. The roller apex and leg tips
    # move monotonically so one box contains every nominal cable position.
    x0 = bend(sweep.LEFT) - R - 1
    x1 = sweep.RIGHT + END
    box = block((x0 + x1) / 2, FRONT, (HIGH + LOW) / 2, x1 - x0, 5.2, HIGH - LOW + 2)
    # Include bulging beyond the ideal tangent from the elastica study.
    bulge = block(0, FRONT, (100.9 + 177) / 2, 320, 5.2, 177 - 100.9)
    obstacles = sweep.solids(fixed | sweep.pack(track()))
    for n, obj in obstacles.items():
        if n not in track() and bulge.val().distance(obj) < 0.1:
            raise ValueError("bowed cable vs " + n)
        if box.val().distance(obj) < 0.09:
            raise ValueError("cable vs " + n)
        for name, part in additions().items():
            sweep.prove(
                lambda x, part=part: part.val().translate((x, 0, 0)),
                obj,
                1,
                sweep.LEFT,
                sweep.RIGHT,
                name + " vs " + n,
            )
    print("continuous X vs fixed geometry passed", flush=True)
    export()


def export():
    import gallery

    DEST.mkdir(parents=True, exist_ok=True)
    parts = pose(0, 0)
    beds = {"railL": "slope", "railR": "slope", "mast": "side", "seat": "front"}
    colors = {
        "mast": "mint",
        "loop": "orange",
        "railL": "ink",
        "railR": "ink",
        "fs90": "blue",
        "seat": "bone",
        "horn": "orange",
        "barrel": "ink",
        "adapter": "mint",
    }
    group = cq.Assembly(name="Pen")
    for n, (part, _, _) in parts.items():
        if part.solids().size() != 1:
            raise ValueError(n)
        group.add(part, name=n)
        if n in beds:
            path = DEST / (n + ".stl")
            if n == "seat":
                part = part.rotate((0, 0, 0), (1, 0, 0), 180)
            cq.exporters.export(
                on_bed(part, beds[n]), str(path), tolerance=0.02, angularTolerance=0.12
            )
            check_stl(path)
    path = DEST / "lift.step"
    group.export(str(path))
    solids = cq.importers.importStep(str(path)).solids().vals()
    if len(solids) != len(parts) or not all(p.isValid() for p in solids):
        raise ValueError("STEP")
    print(len(solids), "solids")
    detail = gallery.cut(
        gallery.pick(parts, "seat fs90 horn adapter screw0 screw1 barrel"),
        (14, 6, 84, 64, 70, 39),
    )
    gallery.pair(
        "pen_drive",
        gallery.panel(
            detail,
            "Pen lift",
            "FS90   /   27 mm ear centres",
            (0.46, -1, 0.48),
            colors=colors,
        ),
        gallery.panel(
            {n: v for n, v in pose(68, 4).items() if n != "railR" and n != "railL"},
            "Travelling lead",
            "19 mm radius   /   262 mm travel",
            (0.22, -1, 0.31),
            colors=colors,
        ),
    )


if __name__ == "__main__":
    trial()
