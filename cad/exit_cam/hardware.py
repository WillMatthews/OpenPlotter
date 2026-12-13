"""Constant-width cam on the existing 4 mm rod, with front service access."""

from functools import cache
from math import cos, radians, sin
from pathlib import Path

import cadquery as cq
import exit_lift as old
import motion
import pocket_lift as pocket
import pocket_stops
import tray
from electrics import ensure_clear
from exit_cam import law
from rig import check, round_x, tube

HERE = Path(__file__).resolve().parent
X, Y, Z = old.CENTRE, old.Y, old.ROD
A = law.SERVICE


def spin(p, a):
    return p.rotate((0, Y, Z), (1, Y, Z), a)


def radial(x, angle, d, base, length):
    return spin(motion.vertical(x, Y, Z + base, length, d), -angle)


@cache
def lobe():
    # Analytic circular dwells and two smooth rising/falling arcs.
    w = cq.Workplane("YZ", origin=(X - 4, Y, Z)).moveTo(*law.point(10))
    for offset in (0, 180):
        w = w.spline(
            [law.point(t + offset) for t in range(11, 131)], includeCurrent=True
        )
        w = w.threePointArc(law.point(160 + offset), law.point(190 + offset))
    return (
        w.close()
        .extrude(8)
        .cut(round_x(X, Y, Z, 10, 4.1))
        .cut(radial(X, law.SET, 2.5, 0, 12))
    )


@cache
def dial():
    p = tube(-209, Y, Z, 10, 22, 4.1)
    for a in (90, 270, 90 + law.STROKE):
        p = p.cut(
            round_x(-209, Y + 7 * sin(radians(a)), Z + 7 * cos(radians(a)), 12, 3.4)
        )
    return p.cut(radial(-209, 0, 2.5, 0, 13))


def service(d, offset=0, length=35):
    return motion.y_hole(X, Y - length / 2, Z - offset, length, d)


@cache
def baseline(h):
    return pocket_stops.install(pocket.install(old.install(tray.tray(), h)))


def pose(angle, pin=False):
    h = round(law.rise(angle), 6)
    data = baseline(h).copy()
    data.pop("exit_lock", None)
    if pin:
        if angle not in (0, law.STROKE):
            raise ValueError("lock only at rest")
        data["exit_lock"] = baseline(0)["exit_lock"]

    def setpart(k, p, col="sun", bed=None):
        data[k] = (p, col, bed)

    setpart("exit_knob", spin(dial(), angle), "sun", "side")
    setpart("dial_screw", spin(radial(-209, 0, 2.4, 2, 8), angle), "grey")
    for side in "LR":

        def hand(p, side=side):
            return p if side == "R" else p.mirror("YZ")

        setpart("exit_cam" + side, hand(spin(lobe(), angle)), "sun", "side")
        setpart("set" + side, hand(spin(radial(X, law.SET, 2.4, 2, 5), angle)), "grey")
        for name, offset in (("exit_slide", law.rise(A) - h), ("link", 0)):
            k = name + side
            p, col, _ = data[k]
            setpart(k, p.cut(hand(service(4.2, offset))), col, "side")
    return data


def audit():
    for angle in (0, 70, 140, A):
        d = pose(angle, pin=angle in (0, 140))
        check(d)
        print(angle, len(d), "parts", flush=True)
        if angle == A:
            # Driver inserted from front at Z80.1 up to the screw face.
            key = motion.y_hole(X, Y - 47, Z, 80, 2.0)
            ensure_clear({"keyR": (key,), "keyL": (key.mirror("YZ"),)}, d)
            print("80 mm driver clear", flush=True)
    print(
        "pocket lift intervals",
        pocket.sweep({k: v for k, v in pose(0).items() if not k.startswith("set")}),
        flush=True,
    )


if __name__ == "__main__":
    audit()
