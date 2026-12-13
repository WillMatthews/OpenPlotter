"""400 mm rail, sleeved bearings and optional socketed controls. Millimetres."""

import sys
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from math import asin, degrees, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAD = HERE.parent
DOC = CAD.parent / "docs" / "lean"
sys.path[:0] = [str(CAD), str(DOC / "controller")]
import cadquery as cq
import electrics as e
from manual import model as manual
from motion import vertical
from rig import AXLE, MY, PIVOT, SPRING, block, round_x, tube


def load(name, path):
    spec = spec_from_file_location(name, path / "fit.py")
    obj = module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


parts = load("lean_rails", DOC)
socket = load("lean_socket", DOC / "controller")
OD = sqrt(13**2 + 15**2 - 12**2)
CLOSE = degrees(asin((8 - OD / 2) / PIVOT))
CLIPS = ((-112, 180), (-181, 138))


def put(obj, c="grey", bed=None):
    return obj, c, bed


def fixings(items):
    # Replace head-only allowances with core shanks into the tapped ends.
    for sign in (-1, 1):
        for name, x, z, d in (("stand", 157.5, 58, 25), ("shelf", 169, 69, 14)):
            key = f"{name}_head_{sign}"
            head = items.pop(key)[0]
            items[key] = put(head.union(vertical(sign * x, 58, z, d, 4)))
    # Motor pilots, 3 mm X shelf and 3 + 5 mm Y stack.
    for index, (i, j) in enumerate(
        (i, j) for i in (-15.5, 15.5) for j in (-15.5, 15.5)
    ):
        x, y = -181 + i, 88 + j
        key = f"motor_head_{i}_{j}"
        items[key] = put(items.pop(key)[0].union(vertical(x, y, 64, 8, 2.4)))
        items["x_motor"] = put(
            items["x_motor"][0].cut(vertical(x, y, 63, 7, 2.5)), "black"
        )
        y, z = MY + i, 26 + j
        items["motor"] = put(items["motor"][0].cut(round_x(166, y, z, 6, 2.5)), "black")
        items[f"y_screw{index}"] = put(
            round_x(170, y, z, 12, 2.4).union(round_x(177.5, y, z, 3, 5.5))
        )
        items[f"motor_shim{index}"] = put(
            parts.shim().translate((0, i, j)), "ink", "side"
        )


def pair(items, sign, side, angle):
    label = side[0].upper()

    def tilt(p):
        return p.rotate((0, PIVOT, AXLE), (1, PIVOT, AXLE), angle)

    key = side + "_"
    for name in (key + "arm", "axle" + label, "top" + label, "top_lock" + label):
        obj, *other = items[name]
        items[name] = (tilt(obj), *other)
    for name in ("axle_lock", "axle_washer"):
        k = name + label
        items[k] = put(tilt(items[k][0].translate((sign * 0.5, 0, 0))))
    del items[key + "pinch"]
    items[key + "spacer"] = put(tilt(tube(sign * 150, 0, AXLE, 4, 6, 4)))
    items[key + "sleeve"] = put(tilt(tube(sign * 143, 0, AXLE, 10, OD, 13)), "black")
    for i, x in enumerate((140.5, 145.5)):
        items[key + "624_" + str(i)] = put(tilt(tube(sign * x, 0, AXLE, 5, 13, 4)))
    from release import follower

    y, z = follower(-angle)
    low = items["spring" + label][0].val().BoundingBox().zmin
    items["spring" + label] = put(
        vertical(sign * 156, SPRING, low, z - 9 - low, 6 + 2 * (y - SPRING)), "black"
    )


@cache
def mechanism():
    items = manual.frame().copy()
    v = parts.variant()
    del items["beam"]
    for k in ("x_drive_shaft", "20T", "motor", "motor_boss", "motor_shaft", "guide"):
        items[k] = put(v[k][0], items[k][1] if k in items else "grey")
    for k in ("endL", "endR"):
        items["rail_" + k] = put(v[k][0], "ink", "front")
    items.update({k: v[k] for k in v if k.startswith("rail_screw")})
    fixings(items)
    # Six case screws and bought spacers from the hand cabinet's edge schedule.
    for sign, side in ((-1, "L"), (1, "R")):
        for i, y in enumerate((-20, 84, 190)):
            p = items["base"][0].cut(round_x(sign * 194, y, -6, 14, 3.2))
            items["base"] = put(p, "wood")
            items[f"case_spacer{side}{i}"] = put(
                tube(sign * 202, y, -6, 4, 8, 4.3), "ink"
            )
            items[f"case_screw{side}{i}"] = put(
                round_x(sign * 199, y, -6, 20, 3.1).union(
                    round_x(sign * 210.5, y, -6, 3, 8)
                )
            )
    return items


@cache
def body():
    out = {}
    for key, (p,) in socket.placed().items():
        bb = p.val().BoundingBox()
        col = (
            "mint"
            if bb.xlen > 25 and bb.ylen > 40
            else "slate"
            if bb.zmax > 16
            else "grey"
        )
        out[key] = put(p, col)
    return out


def socketed(items):
    for key in (*e.controller(), *e.power_path()):
        if not key.startswith("board_screw") and key != "sled":
            del items[key]
    items.update(body())
    # USB exits the 16 mm left port. Second bend from rearward to left.
    x, y, z = -90.8, 4.14, 22.84
    items["usb_plug"] = put(block(x, y + 9, z, 11, 18, 6), "black")
    path = (
        cq.Workplane("XY", origin=(0, 0, z))
        .moveTo(x, y)
        .radiusArc((x - 16, y - 16), 16)
        .lineTo(-122, y - 16)
        .radiusArc((-138, y), 16)
        .lineTo(-138, 144)
        .radiusArc((-154, 160), -16)
        .lineTo(-218, 160)
    )
    items["usb"] = put(
        cq.Workplane("XZ", origin=(x, y, z)).circle(2).sweep(path), "sun"
    )
    for key, x, y, w, d, lo, hi in [
        ("J3", -29, 60.17, 6, 12.4, 15.9, 35.9),
        ("J4", -29, 34.67, 6, 12.4, 15.9, 35.9),
        ("J5", -109.3, 59.73, 3, 5.3, 11.3, 31.3),
        ("J6", -109.3, 43.19, 3, 10.3, 11.3, 31.3),
        ("J7", -71, 40.46, 3, 8, 11.3, 31.3),
    ]:
        p = block(x, y, (lo + hi) / 2, w, d, hi - lo)
        if key in ("J5", "J6", "J7"):
            p = p.cut(block(x, y, 14, 2.64, d - 0.10, 7))
        items[key] = put(p, "cream")
    loom(items)


def sled():
    # Integral buck pedestal and two channels for a 2.5 mm tie across the PCB.
    ext = block(-75, 118, 1.5, 90, 52, 3).edges("|Z").fillet(3)
    p = e.carrier().union(ext).union(block(-105.5, 128, 7, 34, 18, 8))
    for y in (117, 139):
        p = p.cut(block(-105.5, y, 1.5, 4, 3, 6))
    return p.cut(block(-105.5, 128, 0, 4, 24, 2))


def loom(items):
    items["sled"] = put(sled(), "ink", "flat")
    for name, x, w in [("J1", -36.54, 10), ("J2", -57.62, 20)]:
        items[name] = put(block(x, 97.25, 14, w, 17.5, 6), "sun")
    items["J1_tail"] = put(parts.y_hole(-36.54, 119.5, 14, 27, 5), "sun")
    for name, pos in [("J1_board", 139.5), ("J1_supply", 152.5)]:
        items[name] = put(block(-36.54, pos, 14, 12, 13, 12), "gold")
    path = (
        cq.Workplane("XY", origin=(0, 0, 14))
        .moveTo(-36.54, 159)
        .lineTo(-36.54, 164)
        .radiusArc((-52.54, 180), -16)
        .lineTo(-137, 180)
        .radiusArc((-153, 164), -16)
        .lineTo(-153, 154)
        .radiusArc((-169, 138), 16)
        .lineTo(-194, 138)
    )
    items["dc_supply"] = put(
        cq.Workplane("XZ", origin=(-36.54, 159, 14)).circle(2.5).sweep(path), "sun"
    )
    path = (
        cq.Workplane("XY", origin=(0, 0, 14))
        .moveTo(-57.62, 106)
        .lineTo(-57.62, 110)
        .radiusArc((-75.62, 128), -18)
        .lineTo(-89, 128)
    )
    items["J2_bundle"] = put(
        cq.Workplane("XZ", origin=(-57.62, 106, 14)).circle(3).sweep(path), "sun"
    )
    items["dc_inlet_allowance"] = e.power_path()["dc_inlet_allowance"]
    items["buck"] = put(block(-105.5, 128, 14, 33, 16, 5.7), "mint")
    items["buck_pad"] = put(block(-105.5, 128, 11.075, 33, 16, 0.15), "grey")
    for i, (alias, (x, y)) in enumerate(zip(e.CLIPS, CLIPS)):
        for stem in ("saddle_screw_", "tie_saddle_"):
            k = stem + str(i)
            piece, col, bed = items[k]
            items[k] = (
                piece.translate((-alias[0], -alias[1], 0))
                .rotate((0, 0, 0), (0, 0, 1), 90)
                .translate((x, y, 0)),
                col,
                bed,
            )
        base = items["base"][0]
        items["base"] = put(
            base.union(vertical(alias[0], alias[1] - 4.5, -9, 9, 2.5)).cut(
                vertical(x + 4.5, y, -9, 10, 2.5)
            ),
            "wood",
        )
    p = items["riser_112"][0].cut(block(-138, 112, 22.84, 15, 15, 14))
    items["riser_112"] = put(p.cut(block(-75, 112, 10, 104, 15, 26)), "wood")
    items["riser_198"] = put(
        items["riser_198"][0].cut(block(-49, 198, 17, 94, 15, 38)), "wood"
    )


@cache
def frame(pcb):
    items = mechanism().copy()
    if pcb:
        socketed(items)
    return items


def build(x=0, lift=4, rear=105, pcb=True, angle=CLOSE):
    result = frame(pcb).copy()
    for sign, side in ((-1, "left"), (1, "right")):
        pair(result, sign, side, angle)
    result.update(
        {
            k: v
            for k, v in manual.build(x, lift, rear).items()
            if k not in manual.frame()
        }
    )
    return result
