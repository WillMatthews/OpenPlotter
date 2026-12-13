"""Observe each keyed grit cam directly. Coordinates in mm, angles in degrees."""

import math
import sys
from functools import lru_cache
from math import cos, radians, sin, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "cad"), str(HERE.parents[1])]
import cadquery as cq
import release
import sweep
from case import on_bed
from rig import round_x, tube
from verify import check_stl

from electronics.limits import fit as lim

box = lim.box
X = 163
U = 13.5
MAKE = 28.5
V = release.SHOE + 7.75
HEAD_U = 21.7
HEAD_V = 10
TILT = release.HOME - MAKE
WIDTH = 0.5
TRIM = 0.5


def world(u, v):
    a = radians(TILT)
    return release.Y + v * cos(a) - u * sin(a), release.Z + u * cos(a) + v * sin(a)


def position(p):
    return p.rotate((0, 0, 0), (1, 0, 0), TILT).translate((0, release.Y, release.Z))


def height(angle, offset=0):
    d = radians(angle - MAKE)
    # Straight rear flank. The nearer edge of a 1 mm plunger tip
    # changes sides as the face passes through parallel.
    high = release.SHOE / cos(d) + U * tan(d) + WIDTH * abs(tan(d))
    return min(8.50, V + offset - high)


def pin(a, b, lo, hi, d):
    return cq.Workplane("XZ", origin=(X + b, hi, U + a)).circle(d / 2).extrude(hi - lo)


def both(one):
    return {
        n + "_" + side: p if side == "R" else p.mirror("YZ")
        for side in ("L", "R")
        for n, p in one.items()
    }


@lru_cache(maxsize=1)
def fixed():
    # Lower shoe has 0.20 bond space. Upper shoe contacts the cheek directly.
    bracket = box(160.45, 165.8, V, V + 1.6, 8.5, 19.10)
    bracket = bracket.union(box(163.2, 166, 6.6, 13.35, 19.10, 24.30))
    bracket = bracket.union(box(163.2, 165.8, 6.6, 13.35, 8.5, 11))
    slot = cq.Workplane("YZ", origin=(162, HEAD_V, HEAD_U)).slot2D(4, 2.3).extrude(5)
    bracket = bracket.cut(slot)
    shell = box(X - 2.15, X + 2.15, V - 4.9, V, U - 1.55, U + 4.85)
    shell = shell.union(box(X - 0.95, X + 0.95, V - 5.9, V - 4.9, U - 0.95, U + 0.95))
    for a, b, d in lim.PINHOLES:
        bracket = bracket.cut(pin(a, b, V - 1, V + 4, d))
        shell = shell.union(pin(a, b, V - 0.1, V + (2.7 if b else 1), d - 0.13))
    leads = box(X - 2.4, X + 2.4, V + 2.7, V + 4, U - 0.65, U + 4.25)
    return {"shoe": bracket, "case": shell, "leads": leads}


def assembly(left=0, right=0, trim=0):
    if abs(trim) > TRIM:
        raise ValueError("adjustment outside checked range")
    kit = {n: position(p.translate((0, trim, 0))) for n, p in fixed().items()}
    y, z = world(HEAD_U, HEAD_V)
    kit["washer"] = tube(163.05, y, z, 0.3, 5, 2.2)
    # Shank includes the smooth section in the washer and slotted flange.
    kit["bolt"] = (
        round_x(162.25, y, z, 1.3, 3.5)
        .union(round_x(164.45, y, z, 3.10, 2))
        .union(round_x(168.45, y, z, 4.9, 1.58))
    )
    items = both(kit)
    for side, angle in [("L", left), ("R", right)]:
        p = height(angle, trim)
        if p < 6.1:
            raise ValueError("bottomed")
        tip = position(
            box(
                X - 0.635, X + 0.635, V + trim - p, V + trim - 5.9, U - WIDTH, U + WIDTH
            )
        )
        items["tip_" + side] = tip if side == "R" else tip.mirror("YZ")
    return items


def pilots():
    y, z = world(HEAD_U, HEAD_V)
    return both({"hole": round_x(169, y, z, 6.4, 1.6)})


def cheeks(original):
    holes = pilots()
    return {
        n: original[n].cut(holes["hole_" + side].val())
        for side, n in [("L", "left_cheek"), ("R", "right_cheek")]
    }


def guides():
    y, z = world(HEAD_U, HEAD_V)
    q = box(161, 166, -25.5, -2, 54, 76.5)
    q = q.union(box(166, 173, -25.5, -23, 54, 76.5)).union(
        box(166, 173, -23, -2, 74, 76.5)
    )
    q = q.cut(round_x(164, y, z, 9, 1.65))
    # Small relief over the cheek corner.
    q = q.cut(round_x(167, -23, 74, 14, 2))
    return both({"guide": q})


def write():
    pieces = assembly()
    a = cq.Assembly(name="Cam_confirmation")
    for n, obj in pieces.items():
        col = (0.09, 0.49, 0.44) if n.startswith("shoe") else (0.21, 0.32, 0.40)
        if n.startswith(("bolt", "tip")):
            col = (0.97, 0.64, 0.18)
        a.add(obj, name=n, color=cq.Color(*col))
    a.export(str(HERE / "cam.step"))
    check = cq.importers.importStep(str(HERE / "cam.step")).solids().vals()
    if len(check) != len(pieces) or not all(q.isValid() for q in check):
        raise ValueError("STEP readback")
    printables = guides() | {
        "shoe_R": fixed()["shoe"],
        "shoe_L": fixed()["shoe"].mirror("YZ"),
    }
    for n, obj in printables.items():
        if n.startswith("guide"):
            if n.endswith("R"):
                obj = obj.rotate((0, 0, 0), (0, 1, 0), 180)
            obj = on_bed(obj, "side")
        else:
            obj = on_bed(obj.rotate((0, 0, 0), (1, 0, 0), -90), "flat")
        path = HERE / (n + ".stl")
        cq.exporters.export(obj, str(path), tolerance=0.01)
        check_stl(path)
    print("12 solids, 4 STLs verified", flush=True)


def moving_check(obs):
    # Check credible adjustment range against the actual moving pieces. Cam
    # and plunger share a deliberate rolling edge, solved analytically.
    tests = 0
    for shift in (-TRIM, 0, TRIM):
        pieces = assembly(trim=shift)
        for item in ("camR", "topR", "axleR", "right_arm"):
            s = obs[item]
            cam = item == "camR"
            limit = release.TRAVEL if cam else 5
            radius = radians(26 if cam else 72)

            def pose(t, s=s, cam=cam):
                return (
                    release.twist(s, t)
                    if cam
                    else release.twist(s, t, lim.PIVOT, lim.AXLE)
                )

            for key, p in pieces.items():
                if not key.endswith("_R") or (cam and key.startswith("tip")):
                    continue
                tests += sweep.prove(pose, p.val(), radius, 0, limit, key + "/" + item)
        errors = lim.compare(pieces, obs)
        if errors:
            raise ValueError((shift, errors))
    print(tests, "stroke intervals on the common mirrored geometry", flush=True)
    for angle in (0, 24.55, 25, 26, 27.5, 28.5, 29, 30):
        cam = release.twist(release.cam(), angle).val()
        for shift in (-TRIM, 0, TRIM):
            tip = assembly(right=angle, trim=shift)["tip_R"].val()
            if tip.intersect(cam).Volume() > 1e-6:
                raise ValueError(("penetration", shift, angle))
            if height(angle, shift) < 8.5 and tip.distance(cam) > 1e-5:
                raise ValueError(("lost follower", shift, angle))
    print("24 plunger positions checked", flush=True)


def installed():
    from runpy import run_path

    fascia = run_path(str(HERE.parent / "fascia/fit.py"))
    model = fascia["model"]
    for name in ("draw", "eject"):
        options = model.integration.POSES[name]
        scene = model.shelf.build(**options)
        if name == "eject":
            del scene["sheet"]
        obs = fascia["overlay"](model.build(scene))
        angle = options.get("grip", 0)
        lift = options.get("exit_mm", 5)
        fx = lim.actuators.assembly(angle, 127, 180 if lift else 0)
        obs.update({"stand_" + n: p[0].val() for n, p in fx.items()})
        obs.update(
            {"limit_" + n: p.val() for n, p in lim.build(angle, ex=lift).items()}
        )
        loom = fascia["loom"](94)[0] | fascia["anchors"](94)
        obs.update({"wire_" + n: p.val() for n, p in loom.items()})
        original = {n: obs[n] for n in ("left_cheek", "right_cheek")}
        if lim.compare(guides(), original):
            raise ValueError("guide seat")
        obs.update(cheeks(original))
        parts = assembly(angle, angle)
        errors = lim.compare(parts, obs)
        if errors:
            raise ValueError(errors)
        print(
            name,
            len(parts),
            "detector parts against",
            len(obs),
            "shelf entries",
            flush=True,
        )
        if name == "draw":
            for hand, part in [("L", "left_cheek"), ("R", "right_cheek")]:
                volume = original[part].Volume() - obs[part].Volume()
                if abs(volume - 6.2 * math.pi * 0.8**2) > 0.001:
                    raise ValueError(("pilot engagement", hand, volume))
            sweep.carriage_sweep(
                {n: p.val() for n, p in parts.items()}, sweep.installed()[1]
            )
            moving_check(obs)
    write()


if __name__ == "__main__":
    installed()
