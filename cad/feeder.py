"""Removable rear magazine study. Run from the project root with CadQuery."""

from math import pi, sqrt

import cadquery as cq
from case import cabinet_frame, on_bed
from rig import NIP, OUT, PAPER, block, check, round_x, tube
from verify import check_stl

DEST = OUT / "feeder"
SHEETS = 10
WIDTH, LENGTH = 297, 210
# YZ centre of the circular bend. Both guides share this centre.
BEND_Y = 211
STACK_FACE = 240
RADIUS = STACK_FACE + PAPER / 2 - BEND_Y
BEND_Z = NIP + PAPER / 2 + RADIUS
STACK_Z = 120
PICK_Z, PAD_Z = 137, 106
TRANSFER_Y = 145
CHEEK_X = 150.5
TYRE_RADIUS = 10
PICK_FLAT = 5
ROLL_Y = STACK_FACE - TYRE_RADIUS
DECK_Z = NIP - 0.2
# The lowered wheel runs on stock backed by the actual deck.
TRANSFER_DOWN = DECK_Z + PAPER + TYRE_RADIUS
TRANSFER_LIFT = 3.2
REGISTER_Y = 198
RAMP_REAR, RAMP_FRONT, FLAT_END = 193, 25, 12
TONGUE = 205.25
EXIT_Z = 92
GUIDE_GAP = 1.25
GUIDE_OUTSET = 0.20
REST_GAP = 0.14
REST_REAR = 249


def bend(x, width, inner, outer, *, start=TONGUE, end=EXIT_Z):
    """Extrude a pair of concentric quarter circles with straight tangents."""

    def arc(radius):
        return BEND_Y + radius / sqrt(2), BEND_Z - radius / sqrt(2)

    return (
        cq.Workplane("YZ", origin=(x, 0, 0))
        .moveTo(start, BEND_Z - inner)
        .lineTo(BEND_Y, BEND_Z - inner)
        .threePointArc(arc(inner), (BEND_Y + inner, BEND_Z))
        .lineTo(BEND_Y + inner, end)
        .lineTo(BEND_Y + outer, end)
        .lineTo(BEND_Y + outer, BEND_Z)
        .threePointArc(arc(outer), (BEND_Y, BEND_Z - outer))
        .lineTo(start, BEND_Z - outer)
        .close()
        .extrude(width)
    )


def feed_path():
    """Continuous nominal sweep with the paper lying on the transfer deck."""
    turn = bend(
        -WIDTH / 2,
        WIDTH,
        RADIUS - PAPER / 2,
        RADIUS + PAPER / 2,
        end=STACK_Z + LENGTH,
    )
    lower = [
        (REGISTER_Y - LENGTH, NIP),
        (FLAT_END, NIP),
        (RAMP_FRONT, DECK_Z),
        (RAMP_REAR, DECK_Z),
        (TONGUE, NIP),
    ]
    upper = [(y, z + PAPER) for y, z in reversed(lower)]
    run = (
        cq.Workplane("YZ", origin=(-WIDTH / 2, 0, 0))
        .polyline(lower + upper)
        .close()
        .extrude(WIDTH)
    )
    return turn.union(run)


def cheek():
    # The horizontal foot bolts to the structural board through the rear opening.
    wall = (
        cq.Workplane("YZ", origin=(CHEEK_X, 0, 0))
        .polyline(
            [
                (210, 0),
                (252, 0),
                (252, 248),
                (232, 248),
                (232, 171),
                (211, 153),
                (211, 114),
                (210, 114),
            ]
        )
        .close()
        .extrude(5)
    )
    wall = wall.union(block(CHEEK_X + 12, 213.5, 4, 24, 77, 8))
    for y in (183, 198):
        wall = wall.cut(
            cq.Workplane("XY", origin=(163, y, -1)).circle(2.25).extrude(10)
        )
    for z in (PICK_Z, PAD_Z):
        wall = wall.cut(round_x(CHEEK_X + 2.5, ROLL_Y, z, 7, 8.2))
    return wall


def relay_tower():
    part = block(158.5, TRANSFER_Y, 38, 12, 26, 76)
    slot = (
        cq.Workplane("YZ", origin=(150, TRANSFER_Y, NIP + 11.5))
        .slot2D(13, 8.4, 90)
        .extrude(16)
    )
    for y in (TRANSFER_Y - 8, TRANSFER_Y + 8):
        part = part.cut(
            cq.Workplane("XY", origin=(158.5, y, -1)).circle(1.6).extrude(20)
        )
    return part.cut(slot)


def feeder(loaded=True, transfer_up=True):
    """Merge into cabinet_frame() using dict.update. Two original backs are replaced."""
    items = {}

    def add(name, part, color="bone", bed=None):
        items[name] = (part, color, bed)

    back = block(0, 208, 54, 408, 4, 108).cut(block(0, 208, 54.5, 306, 8, 11))
    back = back.cut(block(0, 208, 4, 352, 8, 10))
    # Lower and upper guide surfaces are separated by GUIDE_GAP.
    outside = RADIUS + GUIDE_OUTSET
    inside = outside - GUIDE_GAP
    for sign, side in ((1, "R"), (-1, "L")):

        def pair(prefix, part, color="bone", bed="side", *, side=side, sign=sign):
            add(prefix + side, part if sign == 1 else part.mirror("YZ"), color, bed)

        pair("back", back.intersect(block(103, 208, 54, 205.6, 8, 112)), bed="front")
        pair("magazine", cheek())
        pair("transfer", relay_tower(), "slate")
        pair("outer", bend(0.15, CHEEK_X - 0.15, outside, outside + 2), "slate")
        pair("inner", bend(0.15, CHEEK_X - 0.15, inside - 2, inside), "slate")

    add("stack_back", block(0, 250, 207, 301, 2, 174), "bone")
    add("stack_retainer", block(0, 237, 165, 301, 3, 12), "slate")
    add("separator_bridge", block(0, 248.1, PAD_Z, 301, 4, 18), "ink")
    add(
        "stack_platen",
        block(0, STACK_FACE + SHEETS * PAPER + 1, 197, 296, 2, 149),
        "slate",
    )
    # Hold the pack against a straight front datum even while the D roller is parked.
    datum = block(0, STACK_FACE - 1, PICK_Z, 301, 2, 28)
    for x in (-80, 80):
        datum = datum.cut(block(x, STACK_FACE, PICK_Z, 24, 8, 20))
    add("stack_datum", datum, "slate")
    rest_width = REST_REAR - STACK_FACE - REST_GAP
    add(
        "stack_rest",
        block(0, REST_REAR - rest_width / 2, 119, 301, rest_width, 2),
        "ink",
    )
    if loaded:
        add(
            "stock",
            block(
                0,
                STACK_FACE + SHEETS * PAPER / 2,
                STACK_Z + LENGTH / 2,
                WIDTH,
                SHEETS * PAPER,
                LENGTH,
            ),
            "paper",
        )

    stages = (
        ("pick", ROLL_Y, PICK_Z),
        ("separate", ROLL_Y, PAD_Z),
        ("relay", TRANSFER_Y, TRANSFER_DOWN + (TRANSFER_LIFT if transfer_up else 0)),
    )
    for stage, y, z in stages:
        length = 334 if stage == "relay" else 316
        add(stage + "_axle", round_x(0, y, z, length, 8), "grey")
        # The drive package is a space reservation pending donor parts.
        add(stage + "_drive", block(length / 2 + 16, y, z, 32, 14, 14), "ink")
        for sign, suffix in ((-1, "L"), (1, "R")):
            x = sign * 80
            tyre = tube(x, y, z, 20, 2 * TYRE_RADIUS, 8)
            if stage == "pick":
                # Parked flat. The active circular arc is turned towards the page to pick.
                tyre = tyre.cut(block(x, y + PICK_FLAT + 5, z, 24, 10, 22))
            if stage == "separate":
                add(
                    "pad" + suffix,
                    block(x, STACK_FACE + PAPER + 1, z, 20, 2, 15),
                    "sun",
                )
                add("pad_back" + suffix, block(x, 244.1, z, 24, 4, 18), "slate")
            add(stage + "_tyre" + suffix, tyre, "black")
    return items


def validate(parts):
    full = cabinet_frame()
    full.update(parts)
    check(full)
    if WIDTH >= 2 * CHEEK_X or STACK_FACE + SHEETS * PAPER + 2 >= 249:
        raise ValueError("paper exceeds magazine envelope")
    if not PAPER < REST_GAP < 2 * PAPER:
        raise ValueError("change stack rest shims for this paper caliper")
    if max(part.val().BoundingBox().ymax for part, _, _ in full.values()) > 260.001:
        raise ValueError("feeder deeper than 300 mm from the case front")
    # Test the continuous paper envelope with the transfer down, unobstructed
    # by the rest of the stack. Also test the registered sheet with relay up.
    feeding = full.copy()
    del feeding["stock"]
    feeding.update(feeder(loaded=False, transfer_up=False))
    path = feed_path()
    wheel_z = feeding["relay_tyreR"][0].val().BoundingBox().zmin
    deck_z = feeding["deck"][0].val().BoundingBox().zmax
    if abs(wheel_z - deck_z - PAPER) > 1e-5:
        raise ValueError("transfer wheel misses deck-backed paper or pinches deck")
    # The complete circular envelope catches clashes even during pickup rotation.
    for label, x in (("L", -80), ("R", 80)):
        feeding["pick_tyre" + label] = (
            tube(x, ROLL_Y, PICK_Z, 20, 2 * TYRE_RADIUS, 8),
            "black",
            None,
        )
    check(dict(feeding, feed_path=(path, "paper", None)))
    for rear in (REGISTER_Y, REGISTER_Y - 195):
        sheet = block(0, rear - LENGTH / 2, NIP + PAPER / 2, WIDTH, LENGTH, PAPER)
        check(dict(full, active=(sheet, "paper", None)))
    pitch = PAD_Z - BEND_Z + RADIUS * pi / 2 + BEND_Y - TRANSFER_Y
    if not 0 < pitch < LENGTH or not 0 < TRANSFER_Y < LENGTH:
        raise ValueError("sheet cannot span transfer stations")
    print(f"Pad to relay {pitch:.2f} mm, relay to grit {TRANSFER_Y} mm")


def export():
    parts = feeder()
    validate(parts)
    DEST.mkdir(parents=True, exist_ok=True)
    model = cq.Assembly(name="RearMagazine")
    for name, (part, _, bed) in parts.items():
        model.add(part, name=name)
        if bed:
            # Lay each magazine on the broad inboard face, avoiding a cantilevered wall.
            if name == "magazineR":
                part = part.rotate((0, 0, 0), (0, 1, 0), 180)
            flat = on_bed(part, bed)
            stl = DEST / f"{name}.stl"
            cq.exporters.export(flat, str(stl), tolerance=0.02)
            check_stl(stl)
    model.export(str(DEST / "feeder.step"))
    print(f"Verified {len(parts)} feeder solids")


if __name__ == "__main__":
    export()
