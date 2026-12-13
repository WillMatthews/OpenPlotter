"""Single hand-driven M1 nip. All dimensions in mm. No powered parts."""

from math import cos, pi, radians, sin

import cadquery as cq
from rig import (
    AXLE,
    GRIT_OD,
    NIP,
    OUT,
    PAPER,
    PIVOT,
    SHAFT_Z,
    SPRING,
    TRACK,
    block,
    check,
    lever,
    round_x,
    side,
    tube,
)
from verify import check_stl

DEST = OUT / "jig"
# Place the right-hand M1 pinch centre on X0. Mirror only the other bearing support.
ARM_X = 156 - TRACK
CHEEK_X = 171 - TRACK
DECK_TOP = NIP - 0.2
AXLE_LENGTH = 100
PIN_HEIGHT = 23
SHIM = 1.5
END_PLAY = 0.1
HUB_X = CHEEK_X + 5 + SHIM + END_PLAY + 4
DECK_HOLES = (29, 41)
SCRAP = 15


def vertical(x, y, z, h, d):
    return cq.Workplane("XY", origin=(x, y, z)).circle(d / 2).extrude(h)


def along_y(x, y, z, length, d):
    return (
        cq.Workplane("XZ", origin=(x, y + length / 2, z)).circle(d / 2).extrude(length)
    )


def baseplate():
    plate = block(0, 0, -4, 86, 106, 8).edges("|Z").fillet(4)
    holes = [(s * CHEEK_X, y) for s in (-1, 1) for y in (-16, 23)]
    holes += [(0, s * y) for s in (-1, 1) for y in DECK_HOLES]
    for x, y in holes + [(ARM_X, SPRING)]:
        plate = plate.cut(vertical(x, y, -9, 10, 4.5)).cut(vertical(x, y, -9, 5.5, 8.4))
    return plate


def deck():
    part = block(0, 35, (DECK_TOP - 4) / 2, 15, 22, DECK_TOP - 4)
    part = part.union(block(0, 29, DECK_TOP - 2, 15, 40, 4))
    part = part.edges("|X and >Z").fillet(1)
    for y in DECK_HOLES:
        part = part.cut(vertical(0, y, -1, 21, 3.2))
    return part


def clevis():
    """Slide a square or hex M4 nut into the open front, then capture with screw."""
    part = block(ARM_X, SPRING, 14, 10.5, 13, 28)
    part = part.cut(vertical(ARM_X, SPRING, -1, 20, 4.5))
    part = part.cut(block(ARM_X, SPRING - 2, 5.75, 7.35, 13, 3.5))
    part = part.cut(block(ARM_X, SPRING, 24, 3.2, 15, 12))
    return part.cut(round_x(ARM_X, SPRING, PIN_HEIGHT, 12, 2.5))


def wheel():
    # The through bore leaves room to use a full-length M1 shaft.
    center = HUB_X + 1.85
    part = tube(center, 0, SHAFT_Z, 12, 40, 8.4).edges().fillet(0.5)
    part = part.cut(round_x(HUB_X - 0.5, 0, SHAFT_Z, 9.4, 16.2))
    # Radial key access for the collar locking screw.
    part = part.cut(along_y(HUB_X, -14, SHAFT_Z, 20, 4.5))
    # A slit doubles as the index mark. Recess both ends of the M3 clamp bolt.
    part = part.cut(block(center, 0, SHAFT_Z + 12, 15, 1.6, 25))
    z = SHAFT_Z + 14
    part = part.cut(along_y(center, 0, z, 42, 3.4))
    part = part.cut(along_y(center, 16, z, 18, 7))
    nut = cq.Workplane("XZ", origin=(center, -7, z)).polygon(6, 6.7).extrude(15)
    return part.cut(nut)


def assembly(lift=0, gap=4, feed=0):
    if not 0 <= gap <= 9 or not 0 <= lift <= 8:
        raise ValueError("outside clevis or lift limits")
    pieces = {}

    def put(name, part, color="grey", bed=None):
        pieces[name] = (part, color, bed)

    put("base", baseplate(), "slate", "invert")
    put("shaft", round_x(0, 0, SHAFT_Z, AXLE_LENGTH, 8))
    put("grit", tube(0, 0, SHAFT_Z, 8, GRIT_OD, 8), "gold")
    for sign, label in ((1, "R"), (-1, "L")):

        def pair(name, part, color="grey", bed=None, *, label=label, sign=sign):
            put(name + label, part if sign == 1 else part.mirror("YZ"), color, bed)

        pair("cheek", side(False).translate((-TRACK, 0, 0)), "blue", "outside")
        pair("bearing", tube(CHEEK_X + 1.5, 0, SHAFT_Z, 7, 22, 8))
        pair(
            "shim",
            tube(CHEEK_X + 5 + SHIM / 2, 0, SHAFT_Z, SHIM, 11.5, 8.3),
            "slate",
            "side",
        )
        pair("collar", tube(HUB_X, 0, SHAFT_Z, 8, 16, 8))
        for y in (-16, 23):
            pair(f"cheek_screw_{y}", vertical(CHEEK_X, y, -3.5, 20, 3.2))
            pair(f"cheek_head_{y}", vertical(CHEEK_X, y, -7.5, 4, 7))
        for y in DECK_HOLES:
            pair(f"deck_screw_{y}", vertical(0, sign * y, -3.5, 20, 3.2))
            pair(f"deck_head_{y}", vertical(0, sign * y, -7.5, 4, 7))
    put("rear", deck(), "bone", "side")
    put("front", deck().mirror("XZ"), "bone", "side")
    put("wheel", wheel(), "orange", "outside")
    put("clamp", along_y(HUB_X + 1.85, -3, SHAFT_Z + 14, 20, 3))
    put("clamp_head", along_y(HUB_X + 1.85, 8.5, SHAFT_Z + 14, 3, 5.5))
    lock = (
        cq.Workplane("XZ", origin=(HUB_X + 1.85, -7, SHAFT_Z + 14))
        .polygon(6, 6.35)
        .extrude(4)
    )
    put("clamp_nut", lock.cut(along_y(HUB_X + 1.85, -9, SHAFT_Z + 14, 5, 3)))
    put("pivot", round_x(26.5, PIVOT, AXLE, 35, 5))
    put("pivot_head", round_x(6.5, PIVOT, AXLE, 5, 8.5))
    put("pivot_lock", tube(36, PIVOT, AXLE, 5, 9.3, 5))
    put("pivot_bush", tube(20, PIVOT, AXLE, 6, 10, 5.25), "slate", "side")

    def move(name, part, color="grey", bed=None):
        if lift:
            part = part.rotate((0, PIVOT, AXLE), (1, PIVOT, AXLE), -lift)
        put(name, part, color, bed)

    move("arm", lever().translate((-TRACK, 0, 0)), "orange", "side")
    move("pinch", tube(0, 0, AXLE, 11, 16, 4), "black")
    move("axle", round_x(2, 0, AXLE, 30, 4))
    move("axle_head", round_x(19, 0, AXLE, 4, 7))
    move("axle_lock", tube(-9, 0, AXLE, 5, 8.1, 4))
    move("washer", tube(-6, 0, AXLE, 1, 6, 4.2), "slate", "side")
    move("pinch_bush", tube(7.25, 0, AXLE, 3.5, 6, 4.2), "slate", "side")
    move("top_pin", round_x(16, SPRING, AXLE, 14, 3))
    move("top_head", round_x(7.5, SPRING, AXLE, 3, 5.5))
    move("top_lock", tube(18.9, SPRING, AXLE, 3.8, 6.4, 3))
    put("clevis", clevis().translate((0, 0, gap)), "blue", "flat")
    put("preload_screw", vertical(ARM_X, SPRING, -3.5, 20, 4))
    put("preload_head", vertical(ARM_X, SPRING, -7.5, 4, 7))
    # Across flats 7.00, corners along Y in the front-access pocket.
    nut = (
        cq.Workplane("XY", origin=(ARM_X, SPRING, gap + 4))
        .polygon(6, 7 / cos(pi / 6))
        .extrude(3.2)
    )
    nut = nut.rotate((ARM_X, SPRING, 0), (ARM_X, SPRING, 1), 30)
    put("preload_nut", nut.cut(vertical(ARM_X, SPRING, gap + 3, 6, 4)))
    # Threaded pilots are represented by the screw minor diameter.
    put("lower_pin", round_x(ARM_X + 0.25, SPRING, gap + PIN_HEIGHT, 10, 2.5))
    put("lower_head", round_x(ARM_X + 6.75, SPRING, gap + PIN_HEIGHT, 3, 5.5))
    # Conservative cylindrical spring envelope, with 9 mm reserved for each hook.
    pin = gap + PIN_HEIGHT
    height = AXLE + (PIVOT - SPRING) * sin(radians(lift)) - pin
    put("spring", vertical(ARM_X, SPRING, pin + 9, height - 18, 7), "black")
    put("scrap", block(0, feed, NIP + PAPER / 2, SCRAP, 160, PAPER), "paper")
    return pieces


def flat(part, bed, name):
    if bed == "invert":
        part = part.rotate((0, 0, 0), (1, 0, 0), 180)
    if bed in ("side", "outside"):
        angle = -90 if bed == "outside" and name.endswith("L") else 90
        part = part.rotate((0, 0, 0), (0, 1, 0), angle)
    b = part.val().BoundingBox()
    return part.translate((-b.xmin, -b.ymin, -b.zmin))


def export():
    pieces = assembly()
    check(pieces)
    # Relative motion of the split clamp is tested against the whole fixture.
    for angle in (90, 180, 270):
        turned = pieces.copy()
        for name in ("wheel", "clamp", "clamp_head", "clamp_nut"):
            part, color, bed = pieces[name]
            turned[name] = (
                part.rotate((0, 0, SHAFT_Z), (1, 0, SHAFT_Z), angle),
                color,
                bed,
            )
        check(turned)
    for gap in (0, 9):
        for angle in (0, 4, 8):
            check(assembly(lift=angle, gap=gap, feed=pi * GRIT_OD))
    DEST.mkdir(exist_ok=True, parents=True)
    model = cq.Assembly(name="NipJig")
    colors = {
        "blue": "steelblue",
        "slate": "slategray",
        "orange": "coral",
        "gold": "goldenrod",
        "bone": "ivory",
        "paper": "white",
        "black": "black",
        "grey": "gray70",
    }
    for name, (part, color, bed) in pieces.items():
        model.add(part, name=name, color=cq.Color(colors[color]))
        if bed:
            path = DEST / f"{name}.stl"
            cq.exporters.export(
                flat(part, bed, name), str(path), tolerance=0.02, angularTolerance=0.16
            )
            check_stl(path)
    model.export(str(DEST / "jig.step"))
    imported = cq.importers.importStep(str(DEST / "jig.step")).solids().vals()
    if len(imported) != len(pieces) or not all(s.isValid() for s in imported):
        raise ValueError("jig STEP failed round trip")
    print(f"{len(pieces)} valid solids, one turn {pi * GRIT_OD:.3f} mm")


if __name__ == "__main__":
    export()
