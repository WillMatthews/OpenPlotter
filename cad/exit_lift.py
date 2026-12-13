"""Cam-operated exit drive for the folding catcher, all coordinates in mm."""

from functools import lru_cache
from math import cos, radians, sin

import auxiliary as aux
import cadquery as cq
import feedback
import tray
import treads
from batch import covers
from rig import OUT, block, check, round_x, tube
from verify import check_stl

DEST = OUT / "exit_lift"
Y = tray.EXIT_Y
PRESS = 62.4
ROD = 80.1
ECC = 2.8
R = 5.7
CENTRE = 170.5
SPAN = 179


def height(angle):
    if not 0 <= angle <= 180:
        raise ValueError("use 0 to 180 degrees")
    return max(0.0, ROD - ECC * cos(radians(angle)) + R - 83.6)


@lru_cache(maxsize=1)
def floor():
    # Keep the existing ribbed pan, short journal stump and hinge seat.
    item = tray.half().cut(block(172, Y, 62, 22, 40, 44))
    item = item.union(block(170, Y, 44, 14, 36, 8))
    cheek = block(162.5, Y, 68, 3, 34, 42)
    cheek = cheek.cut(round_x(162.5, Y, ROD, 5, 4.3))
    slot = (
        cq.Workplane("YZ", origin=(160, Y, PRESS + 2.5)).slot2D(14, 8.8, 90).extrude(5)
    )
    item = item.union(cheek.cut(slot))
    for s in (-1, 1):
        rail = block(168.55, Y + s * 15.65, 68, 15.1, 4.7, 42)
        rail = rail.cut(block(CENTRE, Y + s * 14, 70, 6.6, 4, 46))
        item = item.union(rail)
    return item


@lru_cache(maxsize=1)
def slider():
    body = block(CENTRE, Y, 68.9, 12, 26, 33)
    body = body.cut(block(CENTRE, Y, 76.8, 15, 19, 13.6))
    body = body.cut(round_x(CENTRE, Y, PRESS, 14, 12.1))
    for s in (-1, 1):
        body = body.union(block(CENTRE, Y + s * 14, 68.9, 6, 3, 33))
        body = body.cut(round_x(174, Y + s * aux.LUG, PRESS, 8, 2.5))
    return body


def eccentric(a):
    cy = Y + ECC * sin(radians(a))
    cz = ROD - ECC * cos(radians(a))
    return round_x(CENTRE, cy, cz, 8, 2 * R).cut(round_x(CENTRE, Y, ROD, 10, 4.1))


@lru_cache(maxsize=1)
def guards():
    old = covers()
    left = old["exit_coverL"][0].cut(round_x(-202, Y, ROD, 6, 5))
    left = left.cut(round_x(-202, Y + 7, ROD, 6, 3.4))
    right = old["exit_coverR"][0].cut(block(202, Y, 64, 6, 23, 26))
    # Bridge motor and wires. Leave underside open for service.
    hood = block(209, Y, 68, 16, 27, 26).cut(block(208, Y, 66, 16, 23, 24))
    return {
        "exit_coverL": (left, "ink", "front"),
        "exit_coverR": (right.union(hood), "ink", "front"),
    }


def install(items, lift=5.0):
    from math import acos, degrees

    if not 0 <= lift <= 5:
        raise ValueError("travel outside exit stroke")
    angle = degrees(acos(min(1, max(-1, (ROD + R - 83.6 - lift) / ECC)))) if lift else 0
    return at(items, 180 if lift == 5 else angle)


def at(items, angle):
    result = items.copy()
    h = height(angle)
    z = PRESS + h
    origin = (SPAN, Y, z)
    result.update(guards())
    result.update(feedback.sensor("exit", origin))
    result["exit_shaft"] = (tube(0, Y, z, SPAN * 2, 8, 6), "grey", None)
    result["exit_rod"] = (round_x(-16, Y, ROD, 396, 4), "grey", None)
    knob = tube(-209, Y, ROD, 10, 22, 4.1)
    for q in (-7, 7):
        knob = knob.cut(round_x(-209, Y + q, ROD, 12, 3.4))
    knob = knob.rotate((0, Y, ROD), (1, Y, ROD), angle)
    result["exit_knob"] = (knob, "sun", None)
    if angle in (0, 180):
        pin = round_x(-206, Y + 7, ROD, 16, 3).union(round_x(-216, Y + 7, ROD, 4, 6))
        result["exit_lock"] = (pin, "grey", None)
    for name, wp, col in [
        ("cradle", aux.cradle(), "ink"),
        ("motor", aux.motor(), "grey"),
        ("insert", aux.insert(), "sun"),
    ]:
        result["exit_" + name] = (wp.translate(origin), col, None)
    cam = eccentric(angle)
    for s, side in ((1, "R"), (-1, "L")):

        def pair(name, part, col="bone", *, s=s, side=side):
            result[name + side] = (part if s > 0 else part.mirror("YZ"), col, None)

        pair("tray_floor", floor())
        pair("exit_slide", slider().translate((0, 0, h)), "slate")
        pair("exit_bush", tube(CENTRE, Y, z, 8, 12, 8), "grey")
        pair("exit_collar", tube(158.85, Y, z, 4, 12, 8), "ink")
        pair("exit_cam", cam, "sun")
        pair("exit_stop", tube(158.75, Y, ROD, 4, 8, 4), "grey")
        del result["tray_drive" + side]
        for name, (part, col, _) in treads.wheel(False, 16, 3, 10).items():
            pair("exit_" + name, part.translate((140, Y, z)), col)
        yp = Y + s * aux.LUG
        screw = round_x(176.5, yp, z, 10, 2.45).union(round_x(183, yp, z, 3, 5.5))
        result["exit_stud_" + side] = (screw, "grey", None)
    return result


def sweep(items):
    """Prove clearance for the translating carriage, including motor and PCB.

    The circular cam moves within the rectangular follower port. Check the
    two contact surfaces analytically, excluding intended sliding contacts.
    """
    from math import hypot

    from sweep import prove, solids

    down = solids(at(items, 0))
    fixed = {
        n: p
        for n, p in down.items()
        if not n.startswith("exit_")
        or n.startswith(("exit_cover", "exit_rod", "exit_stop", "exit_knob"))
    }
    intervals = 0
    for name, p in down.items():
        if name in fixed or name.startswith(("exit_cam", "exit_lock")):
            continue
        b = p.BoundingBox()

        def lifted(d, *, p=p):
            return p.translate((0, 0, d))

        for label, obstacle in fixed.items():
            if label in ("sheet", "active", "finished"):
                continue
            bounds = obstacle.BoundingBox()
            if (
                bounds.zmin > b.zmax + 5.01
                or bounds.zmax < b.zmin - 0.01
                or bounds.xmin > b.xmax + 0.01
                or bounds.xmax < b.xmin - 0.01
                or bounds.ymin > b.ymax + 0.01
                or bounds.ymax < b.ymin - 0.01
            ):
                continue
            intervals += prove(lifted, obstacle, 1, 0, 5, f"{name}/{label}")

    # Shaft and knob are cylinders turning concentrically. Cam surface in Y
    # sweeps +/- 8.5, inside a 19 wide aperture. Lower wall is closest at rest.
    if (
        ECC + R >= 9.5
        or ROD - ECC - R <= 70
        or 83.6 - 70 < 2 * R
        or ROD + ECC + R >= 91
    ):
        raise ValueError("cam window")
    for name in ("tray_wingR", "tray_idlerR", "tray_pinR"):
        part = down[name]
        b = part.BoundingBox()
        rate = radians(
            max(
                hypot(x - 156, z - 50)
                for x in (b.xmin, b.xmax)
                for z in (b.zmin, b.zmax)
            )
        )

        def wing(a, *, part=part):
            return part.rotate((156, 0, 50), (156, 1, 50), -a)

        intervals += prove(wing, down["tray_floorR"], rate, 0, 90, name)
    return intervals


def export():
    DEST.mkdir(parents=True, exist_ok=True)
    items = tray.tray()
    for a in (0, 45, 90, 135, 180):
        parts = at(items, a)
        check(parts)
        print("pose", a, "lift", height(a), flush=True)
    print("proved intervals", sweep(items), flush=True)
    model = cq.Assembly(name="CamCatcher")
    for name, (wp, _, _) in parts.items():
        model.add(wp, name=name)
        if name not in (
            "tray_floorL",
            "tray_floorR",
            "exit_slideR",
            "exit_camR",
            "exit_coverR",
            "exit_coverL",
            "exit_knob",
        ):
            continue
        obj = wp
        if name.startswith(("exit_slide", "exit_cam", "exit_knob")):
            obj = wp.rotate((0, 0, 0), (0, 1, 0), 90)
        elif name.startswith("exit_cover"):
            obj = wp.rotate((0, 0, 0), (1, 0, 0), 180)
        b = obj.val().BoundingBox()
        path = DEST / (name + ".stl")
        cq.exporters.export(
            obj.translate((-b.xmin, -b.ymin, -b.zmin)), str(path), tolerance=0.02
        )
        check_stl(path)
    print("parts", len(parts), flush=True)
    model.export(str(DEST / "exit.step"))


if __name__ == "__main__":
    export()
