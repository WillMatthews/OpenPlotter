"""Integrated rail and pen clearance study. +X right, +Y rear."""

from math import asin, degrees, pi

import cadquery as cq
from case import cabinet_frame
from rig import OUT, block, check
from verify import check_stl

DEST = OUT / "motion"
PEN_Y = -9
LIMIT = 130
AZ = 82
PULLEY_Y = 88
BELT_Z = 87
BELT_T = 1.4
HORN_LENGTH = 8.05
HORN_Z = 87.8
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
    plate = block(0, 33, AZ, 36, 4, 26)
    for x in (-10, 10):
        for z in (AZ - 10, AZ + 10):
            plate = plate.cut(y_hole(x, 33, z, 6, 3.4))
    for x in (-3, 3):
        plate = plate.cut(y_hole(x, 33, 91, 6, 2))
    web = block(0, 14, 78, 12, 36, 6)
    sleeve = vertical(0, PEN_Y, 75.5, 8.5, 20)
    part = plate.union(web).union(sleeve).cut(vertical(0, PEN_Y, 72, 14, 14.5))
    # Strap slots lie beyond the servo sides. The old slots sat under the body.
    seat = block(22.25, 11, 78, 23.5, 42, 3)
    for y in (-8.75, 17.75):
        seat = seat.cut(block(24, y, 78, 5, 2, 5))
    return part.union(seat)


def belt_face():
    """Low-Y face of the front strand, including backing thickness."""
    return PULLEY_Y - PITCH - BELT_T


def link():
    # Two bolts attach the link to the front of the carriage plate.
    front = block(0, 29.75, 92, 12, 2.5, 12)
    for x in (-3, 3):
        front = front.cut(y_hole(x, 29.75, 91, 5, 2.8))
    rear = belt_face()
    strap = block(0, (rear + 28.5) / 2, 97.25, 12, rear - 28.5, 1.5)
    jaw = block(0, rear - 1.75, 89, 12, 3.5, 18)
    for z in (82, 92):
        jaw = jaw.cut(y_hole(0, rear - 1.75, z, 5, 2))
    return front.union(strap).union(jaw)


def clamp():
    y = belt_face() + BELT_T + 1.5
    jaw = block(0, y, 87, 12, 3, 14)
    for z in (82, 92):
        jaw = jaw.cut(y_hole(0, y, z, 5, 2.8))
    return jaw


def bearing_block():
    # Include the two return lips of a nominal 45.4 x 27 MGN12H block.
    body = block(0, 40, AZ, 45.4, 10, 27).cut(block(0, 43, AZ, 48, 6, 12.5))
    for x in (-10, 10):
        for z in (AZ - 10, AZ + 10):
            body = body.cut(y_hole(x, 36.5, z, 4, 2.5))
    return body


def arm(lift):
    # A round contact at the end of a slot follows the underside of the shoulder.
    angle = degrees(asin((lift - 2) / HORN_LENGTH))
    horn = (
        cq.Workplane("XZ", origin=(16.5 - HORN_LENGTH / 2, -8.25, HORN_Z))
        .slot2D(HORN_LENGTH + 1.4, 1.4)
        .extrude(1.5)
    )
    horn = horn.union(y_hole(16.5 - HORN_LENGTH, -9, HORN_Z, 1.5, 2.4))
    horn = horn.union(y_hole(16.5, -8.625, HORN_Z, 2.25, 5))
    return horn.rotate((16.5, 0, HORN_Z), (16.5, 1, HORN_Z), angle)


def pen_body(lift, diameter):
    # The axial nose envelope avoids the left wheel during switch overtravel.
    nose = vertical(0, PEN_Y, 54.9 + lift, 15.5, min(8, diameter))
    return nose.union(vertical(0, PEN_Y, 70.4 + lift, 127.6, diameter))


def moving(x, lift, diameter=10):
    def at(obj):
        return obj.translate((x, 0, 0))

    items = {
        "horn": arm(lift),
        "block": bearing_block(),
        "carriage": carriage(),
        "servo": block(22, 4.5, 85.5, 23, 24, 12),
        "adapter": collar(diameter).translate((0, 0, lift)),
        "barrel": pen_body(lift, diameter),
        "nib": vertical(0, PEN_Y, 54.4 + lift, 0.5, 1),
        "belt_link": link(),
        "belt_clamp": clamp(),
    }
    return {n: (at(v), "grey", False) for n, v in items.items()}


def stand():
    # Same block on both sides. Lower shelf clears the block lips at overtravel.
    body = block(157.5, 39.5, 32, 12, 8, 64)
    body = body.union(block(157.5, 50.25, 62, 12, 29.5, 8))
    body = body.union(block(157.5, 55.75, 69, 12, 18.5, 6))
    for x in (154.5, 160.5):
        body = body.cut(vertical(x, 39.5, -1, 20, 2.5))
    return body.cut(vertical(157.5, 58, 57, 16, 5.4))


def shelf(sign):
    part = block(sign * 181, PULLEY_Y, 70.5, 43.5, 44, 3).union(
        block(sign * 173.5, 58, 70.5, 17, 18, 3)
    )
    part = part.cut(vertical(sign * 169, 58, 68, 6, 5.4))
    if sign < 0:
        part = part.cut(vertical(-181, PULLEY_Y, 68, 6, 23))
        for i in (-15.5, 15.5):
            for j in (-15.5, 15.5):
                part = part.cut(vertical(-181 + i, PULLEY_Y + j, 68, 6, 3.5))
    else:
        part = part.cut(vertical(181, PULLEY_Y, 68, 6, 5.2))
    return part


def gantry():
    items = {
        "beam": block(0, 58, AZ, 350, 20, 20),
        "guide": block(0, 44, AZ, 350, 8, 12),
        "x_motor": block(-181, PULLEY_Y, 49, 42.3, 42.3, 40),
        "x_drive_shaft": vertical(-181, PULLEY_Y, 69, 24, 5),
        "idler_post": vertical(181, PULLEY_Y, 69, 26, 5),
        "idler_spacer": vertical(181, PULLEY_Y, 72, 10, 8, 5.2),
        "belt_front": block(0, belt_face() + BELT_T / 2, BELT_Z, 362, BELT_T, 6),
        "belt_back": block(0, PULLEY_Y + PITCH + BELT_T / 2, BELT_Z, 362, BELT_T, 6),
    }
    for sign, side in [(-1, "left"), (1, "right")]:
        x = sign * 181
        items[side + "_stand"] = stand() if sign == 1 else stand().mirror("YZ")
        pulley = vertical(x, PULLEY_Y, 83, 8, 2 * PITCH, 5)
        for z in (82, 91):
            pulley = pulley.union(vertical(x, PULLEY_Y, z, 1, 16, 5))
        if sign < 0:
            pulley = pulley.union(vertical(x, PULLEY_Y, 75, 7, 12, 5))
        items[side + "_pulley"] = pulley
        items[side + "_shelf"] = shelf(sign)
        wrap = vertical(x, PULLEY_Y, 84, 6, 2 * (PITCH + BELT_T), 2 * PITCH)
        wrap = wrap.intersect(block(sign * 191, PULLEY_Y, 87, 20, 20, 8))
        items["belt_front"] = items["belt_front"].union(wrap)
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
        + [("carriage", carriage()), ("belt_link", link()), ("belt_clamp", clamp())]
        + [(f"collar_{d}", collar(d)) for d in (8, 10, 12)]
    ):
        cq.exporters.export(part, str(DEST / f"{name}.step"))
        if name in {"left_stand", "belt_link"}:
            part = part.rotate((0, 0, 0), (0, 1, 0), 90)
        b = part.val().BoundingBox()
        stl = DEST / f"{name}.stl"
        cq.exporters.export(
            part.translate((-b.xmin, -b.ymin, -b.zmin)), str(stl), tolerance=0.02
        )
        check_stl(stl)
    model = cq.Assembly(name="OpenPlotter")
    for n, (v, _, _) in {**fixed, **moving(0, 0)}.items():
        model.add(v, name=n)
    model.export(str(DEST / "assembly.step"))
    print("Integrated motion samples passed")


if __name__ == "__main__":
    export()
