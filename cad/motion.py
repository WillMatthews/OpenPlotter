"""Integrated rail and pen clearance study. +X right, +Y rear."""

from math import asin, degrees, pi

import cadquery as cq
from case import cabinet_frame
from rig import OUT, block, check
from verify import check_stl

DEST = OUT / "motion"
PEN_Y = -9
LIMIT = 130
AZ = 84
PITCH = 20 / pi


def vertical(x, y, bottom, h, od, bore=0):
    w = cq.Workplane("XY", origin=(x, y, bottom)).circle(od / 2)
    if bore:
        w = w.circle(bore / 2)
    return w.extrude(h)


def y_hole(x, y, z, length, d):
    return (
        cq.Workplane("XZ", origin=(x, y + length / 2, z)).circle(d / 2).extrude(length)
    )


def collar(diameter):
    if not 7 <= diameter <= 12:
        raise ValueError("barrel must be 7 to 12 mm")
    # Sliding guide below the shoulder. The upper split neck takes a cable tie.
    part = vertical(0, PEN_Y, 71, 16, 14, diameter + 0.25)
    part = part.union(vertical(0, PEN_Y, 87, 2, 19, diameter + 0.25))
    part = part.union(vertical(0, PEN_Y, 89, 7, 15, diameter + 0.25))
    return part.cut(block(0, PEN_Y - 6, 81, 1, 12, 36))


def carriage():
    plate = block(0, 33, 84, 40, 4, 26).cut(block(0, 33, 94, 12.4, 6, 8))
    for x in [-10, 10]:
        for z in [74, 94]:
            plate = plate.cut(y_hole(x, 33, z, 6, 3.4))
    web = block(0, 14, 78, 12, 36, 6)
    sleeve = vertical(0, PEN_Y, 74, 10, 20)
    part = plate.union(web).union(sleeve).cut(vertical(0, PEN_Y, 72, 14, 14.5))
    # Two side openings for a strap around the servo on the right.
    seat = block(21.25, 11, 78, 21.5, 42, 3)
    for x in (13, 29):
        seat = seat.cut(block(x, 4, 78, 2, 5, 5))
    return part.union(seat)


def link():
    # Return over the beam to the front belt strand.
    bracket = block(0, 33, 94.5, 12, 4, 9).union(block(0, 54, 98.5, 12, 46, 1))
    bracket = bracket.union(block(0, 75.5, 91, 12, 3, 16))
    for z in (86, 92):
        bracket = bracket.cut(y_hole(0, 75.5, z, 5, 2.5))
    return bracket


def moving(x, lift):
    def at(obj):
        return obj.translate((x, 0, 0))

    angle = degrees(asin((lift - 2) / 8.5))
    horn = (
        cq.Workplane("XZ", origin=(12.25, -8.25, 87.8)).slot2D(10.1, 1.6).extrude(1.5)
    )
    horn = horn.rotate((16.5, 0, 87.8), (16.5, 1, 87.8), angle)
    items = {
        "horn": horn,
        "block": block(0, 37.5, AZ, 45.4, 5, 27),
        "carriage": carriage(),
        "servo": block(22, 4.5, 85.5, 23, 24, 12),
        "adapter": collar(10).translate((0, 0, lift)),
        "barrel": vertical(0, PEN_Y, 63 + lift, 135, 10),
        "nib": vertical(0, PEN_Y, 54.4 + lift, 8.6, 1),
        "belt_link": link(),
    }
    return {n: (at(v), "grey", False) for n, v in items.items()}


def gantry():
    items = {
        "beam": block(0, 58, 84, 350, 20, 20),
        "guide": block(0, 44, 84, 350, 8, 12),
        "x_motor": block(-181, 86, 51, 42.3, 42.3, 40),
        "x_drive_shaft": vertical(-181, 86, 71, 24, 5),
    }
    for sign, side in [(-1, "left"), (1, "right")]:
        items[side + "_stand"] = block(sign * 158, 39, 32, 14, 10, 64).union(
            block(sign * 158, 52, 69, 14, 24, 10)
        )
        items[side + "_pulley"] = vertical(sign * 181, 86, 83, 8, 2 * PITCH, 5)
    for s, name in [(-1, "front"), (1, "back")]:
        items["belt_" + name] = block(0, 86 + s * (PITCH + 0.7), 87, 362, 1.4, 6)
    # Shelf plates attach to the lower T slot of the cross beam.
    for sign, side in [(-1, "left"), (1, "right")]:
        shelf = block(sign * 181, 86, 72.5, 45, 44, 3).union(
            block(sign * 174, 57, 72.5, 16, 14, 3)
        )
        shelf = shelf.cut(vertical(sign * 171, 58, 70, 6, 5.4))
        if sign < 0:
            shelf = shelf.cut(vertical(-181, 86, 70, 6, 23))
            for i in (-15.5, 15.5):
                for j in (-15.5, 15.5):
                    shelf = shelf.cut(vertical(-181 + i, 86 + j, 70, 6, 3.5))
        else:
            shelf = shelf.cut(vertical(181, 86, 70, 6, 5.2))
            items["idler_post"] = vertical(181, 86, 71, 23, 5)
        items[side + "_shelf"] = shelf
    return {n: (v, "grey", False) for n, v in items.items()}


def export():
    fixed = cabinet_frame()
    del fixed["insert"]
    fixed.update(gantry())
    for x in (-LIMIT - 2, 0, LIMIT):
        for lift in (0, 4):
            all_parts = {**fixed, **moving(x, lift)}
            check(all_parts)
    DEST.mkdir(parents=True, exist_ok=True)
    for name, part in (
        [(n, gantry()[n][0]) for n in ("left_shelf", "right_shelf", "left_stand")]
        + [("carriage", carriage()), ("belt_link", link())]
        + [(f"collar_{d}", collar(d)) for d in (8, 10, 12)]
    ):
        b = part.val().BoundingBox()
        stl = DEST / f"{name}.stl"
        cq.exporters.export(
            part.translate((-b.xmin, -b.ymin, -b.zmin)), str(stl), tolerance=0.02
        )
        check_stl(stl)
        cq.exporters.export(part, str(DEST / f"{name}.step"))
    model = cq.Assembly(name="OpenPlotter")
    for n, (v, _, _) in {**fixed, **moving(0, 0)}.items():
        model.add(v, name=n)
    model.export(str(DEST / "assembly.step"))
    print("Integrated motion samples passed")


if __name__ == "__main__":
    export()
