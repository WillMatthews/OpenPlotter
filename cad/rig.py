"""OpenPlotter M1. Dimensions in mm. X across page, +Y toward wall, Z up."""

import sys
from math import asin, atan2, cos, hypot, pi, sin, sqrt
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).resolve().parent / "out"
SHAFT_Z = 46
GRIT_OD = 16.6  # nominal 16 mm hub + 0.30 mm radial grit layer, measure
TRACK = 143  # distance from centre
BEARING_POCKET = 22.1
PAPER = 0.10
NIP = SHAFT_Z + GRIT_OD / 2
AXLE = NIP + PAPER + 8
PIVOT = 27
SPRING = -25
MOTOR_Z = 26
BELT = 220
BIG, SMALL = 60 / pi, 20 / pi  # 2 mm pitch radii


def belt_length(c):
    delta = BIG - SMALL
    return 2 * sqrt(c * c - delta**2) + pi * (BIG + SMALL) + 2 * delta * asin(delta / c)


def motor_location():
    lo, hi = 40.0, 100.0
    if not belt_length(lo) < BELT < belt_length(hi):
        raise ValueError("belt outside design range")
    for _ in range(50):
        mid = (lo + hi) / 2
        if belt_length(mid) < BELT:
            lo = mid
        else:
            hi = mid
    return sqrt(mid**2 - (SHAFT_Z - MOTOR_Z) ** 2)


MY = motor_location()


def block(x, y, z, w, d, h):
    return cq.Workplane("XY").box(w, d, h).translate((x, y, z))


def round_x(x, y, z, length, diameter):
    return (
        cq.Workplane("YZ", origin=(x - length / 2, y, z))
        .circle(diameter / 2)
        .extrude(length)
    )


def tube(x, y, z, length, od, bore):
    return round_x(x, y, z, length, od).cut(round_x(x, y, z, length + 2, bore))


def side(drive):
    # Inner face at X166. 7 mm bearing recess opens outboard.
    part = block(171, 5, 37, 10, 56, 74)
    if drive:
        part = part.union(block(173.5, 68, 26, 5, 74, 52))
    part = part.cut(round_x(171, 0, SHAFT_Z, 12, 17))
    part = part.cut(round_x(173, 0, SHAFT_Z, 8, BEARING_POCKET))
    part = part.cut(round_x(171, PIVOT, AXLE, 12, 5.2))
    for y in (-16, 23):
        part = part.cut(cq.Workplane("XY", origin=(171, y, -1)).circle(1.6).extrude(21))
    if drive:
        for y, z, d in [(MY, MOTOR_Z, 23)] + [
            (MY + i, MOTOR_Z + j, 3.5) for i in (-15.5, 15.5) for j in (-15.5, 15.5)
        ]:
            slot = cq.Workplane("YZ", origin=(165, y, z)).slot2D(d + 5, d).extrude(13)
            part = part.cut(slot)
    return part


def lever():
    part = block(156, 0, AXLE, 8, 68, 14).edges("|X").fillet(4)
    part = part.cut(block(156, SPRING, AXLE, 3, 9, 18))
    for y, d in [(0, 4.2), (PIVOT, 5.2), (SPRING, 3.3)]:
        part = part.cut(round_x(156, y, AXLE, 12, d))
    return part


def belt(big, motor_y):
    # Tangent spans between two pitch circles, with thickness outside the pitch line.
    alpha = atan2(MOTOR_Z - SHAFT_Z, motor_y)
    beta = asin((big - SMALL) / hypot(motor_y, MOTOR_Z - SHAFT_Z))

    def loop(offset):
        def point(motor, angle):
            radius = (SMALL if motor else big) + offset
            return (
                (motor_y if motor else 0) + radius * cos(angle),
                (MOTOR_Z if motor else SHAFT_Z) + radius * sin(angle),
            )

        a, b = alpha + pi / 2 - beta, alpha - pi / 2 + beta
        return (
            cq.Workplane("YZ", origin=(183, 0, 0))
            .moveTo(*point(False, a))
            .lineTo(*point(True, a))
            .threePointArc(point(True, alpha), point(True, b))
            .lineTo(*point(False, b))
            .threePointArc(point(False, alpha + pi), point(False, a))
            .close()
            .extrude(6)
        )

    return loop(1.4).cut(loop(0))


def fit_coupon():
    sample = block(45, 15, 5, 90, 30, 10)
    for i, delta in enumerate((-0.1, 0, 0.1)):
        x = 15 + 30 * i
        sample = sample.cut(
            cq.Workplane("XY", origin=(x, 15, -1)).circle(8.5).extrude(12)
        )
        pocket = cq.Workplane("XY", origin=(x, 15, -1)).circle(
            (BEARING_POCKET + delta) / 2
        )
        sample = sample.cut(pocket.extrude(8))
    # Small index hole at tight end, oriented like printed cheeks
    return sample.cut(cq.Workplane("XY", origin=(4, 4, -1)).circle(1.5).extrude(12))


def assembly(lift=0, narrow=False, economy=False):
    # Both options share the printed bracket. Slide the motor in its slots.
    teeth, motor_y = (
        (20, sqrt(70**2 - (SHAFT_Z - MOTOR_Z) ** 2)) if economy else (60, MY)
    )
    if abs(motor_y - MY) > 2.5:
        raise ValueError("motor outside tension slots")
    big = teeth / pi
    width = 5 if narrow else 11
    track = 144 if narrow else TRACK
    inner = track - width / 2
    outer = track + width / 2
    if narrow and min(inner - 140, 148.5 - outer) < 1:
        raise ValueError("pinch face overlaps paper or ink margin")
    items = {}

    def add(name, part, color="grey", print_part=False):
        items[name] = (part, color, print_part)

    add("base", block(0, 85, -6, 400, 250, 12), "wood")
    add("shaft", round_x(0, 0, SHAFT_Z, 400, 8))
    add("motor", block(151, motor_y, MOTOR_Z, 40, 42.3, 42.3), "black")
    add("motor_shaft", round_x(183, motor_y, MOTOR_Z, 24, 5))
    add("20T", tube(186, motor_y, MOTOR_Z, 8, 2 * SMALL, 5), "gold")
    add(f"shaft_{teeth}T", tube(186, 0, SHAFT_Z, 8, 2 * big, 8), "gold")
    add("belt", belt(big, motor_y), "black")
    deck = block(0, 84, NIP - 1.2, 300, 246, 2)
    # Bare TCRT5000 faces up. Position the optical face 2.5 below the sheet.
    deck = deck.cut(block(0, 10, NIP, 11, 6.4, 8))
    add("edge_sensor", block(0, 10, NIP - 6, 10.2, 5.8, 7), "black")
    mount = block(0, 10, NIP - 6.2, 24, 10, 8).cut(block(0, 10, NIP - 6, 10.8, 6.4, 12))
    add("sensor_holder", mount, "blue", True)
    for s, hand in [(-1, "left"), (1, "right")]:

        def put(name, part, color="grey", printed=False, *, hand=hand, s=s):
            if lift and name in ("pinch", "axle", "arm", "spacer", "head"):
                part = part.rotate((0, PIVOT, AXLE), (1, PIVOT, AXLE), -lift)
            add(
                hand + "_" + name, part if s == 1 else part.mirror("YZ"), color, printed
            )

        put("cheek", side(s == 1), "blue", True)
        put("bearing", tube(172.5, 0, SHAFT_Z, 7, 22, 8))
        put("arm", lever(), "orange", True)
        put("pivot", round_x(165, PIVOT, AXLE, 26, 5))
        put("axle", round_x(147.5, 0, AXLE, 25, 4))
        put("head", round_x(162, 0, AXLE, 4, 7))
        put("spacer", tube((152 + outer) / 2, 0, AXLE, 152 - outer, 6, 4))
        put("pivot_spacer", tube(163, PIVOT, AXLE, 6, 9, 5))
        put("pinch", tube(track, 0, AXLE, width, 16, 4), "black")
        put("grit", tube(track, 0, SHAFT_Z, 8, GRIT_OD, 8), "gold")
        deck = deck.cut(block(s * TRACK, 0, NIP, 18, 24, 10))
    add("deck", deck, "cream")
    for y in (-30, 112, 198):
        add(f"riser_{y}", block(0, y, (NIP - 2.2) / 2, 296, 12, NIP - 2.2), "wood")
    return items


def check(items):
    solids = {}
    for name, (part, _, _) in items.items():
        if len(part.solids().vals()) != 1 or not part.val().isValid():
            raise ValueError(f"invalid part {name}")
        shape = part.val()
        box = shape.BoundingBox()
        for other, (old, b) in solids.items():
            if any(
                getattr(box, a + "max") <= getattr(b, a + "min") + 1e-6
                or getattr(b, a + "max") <= getattr(box, a + "min") + 1e-6
                for a in "xyz"
            ):
                continue
            if shape.intersect(old).Volume() > 1e-5:
                raise ValueError(f"interference {name} / {other}")
        solids[name] = shape, box


def export(economy=False):
    items = assembly(economy=economy)
    check(items)
    for lift in (4, 8):
        check(assembly(lift, economy=economy))
    for rear in (7.5, 105, 202.5):
        check(
            dict(
                items,
                paper=(
                    block(0, rear - 105, NIP + PAPER / 2, 297, 210, PAPER),
                    "cream",
                    False,
                ),
            )
        )
    check(assembly(narrow=True, economy=economy))
    OUT.mkdir(exist_ok=True)
    if not economy:
        for ext in ("step", "stl"):
            cq.exporters.export(fit_coupon(), str(OUT / f"bearing_coupon.{ext}"))
    model = cq.Assembly(name="OpenPlotter")
    colors = {
        "blue": "steelblue",
        "orange": "coral",
        "grey": "gray70",
        "gold": "goldenrod",
        "black": "black",
        "wood": "burlywood",
        "cream": "ivory",
    }
    for name, (part, color, printed) in items.items():
        model.add(part, name=name, color=cq.Color(colors[color]))
        if printed and not economy:
            cq.exporters.export(part, str(OUT / f"{name}.step"))
            # Place outer face on bed. Support the recessed bearing seat.
            flat = part
            if name != "sensor_holder":
                flat = part.rotate(
                    (0, 0, 0), (0, 1, 0), -90 if name.startswith("left") else 90
                )
            b = flat.val().BoundingBox()
            flat = flat.translate((-b.xmin, -b.ymin, -b.zmin))
            cq.exporters.export(
                flat, str(OUT / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1
            )
    if "--render" in sys.argv and not economy:
        meshes = OUT.parent / "mesh"
        meshes.mkdir(exist_ok=True)
        files = []
        for name, (part, color, _) in items.items():
            files.append(f"{color}-{name}.stl")
            cq.exporters.export(
                part, str(meshes / f"{color}-{name}.stl"), tolerance=0.02
            )
        (meshes / "manifest.txt").write_text("\n".join(files))
    filename = "economy.step" if economy else "rig.step"
    model.export(str(OUT / filename))
    motor_y = items["motor"][0].val().Center().y
    c = hypot(motor_y, SHAFT_Z - MOTOR_Z)
    length = 2 * c + 40 if economy else belt_length(c)
    if abs(length - (180 if economy else BELT)) > 0.001:
        raise ValueError("wrong pitch length")
    print(
        f"{filename}: {len(items)} solids, motor Y {motor_y:.3f}, belt {length:.3f} mm"
    )
    steps = 3200 if economy else 9600
    print(f"Nominal steps/mm {steps / (pi * GRIT_OD):.4f}")


if __name__ == "__main__":
    export()
    export(economy=True)
