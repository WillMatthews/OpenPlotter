"""Passive slide make contact. Run from the root, mm in shelf coordinates."""

import sys
from functools import cache
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "cad")]
import cadquery as cq
from case import on_bed
from exit_cam import hardware as cam
from exit_cam import law
from verify import check_stl

from electronics.limits import fit as old

X, Y = -179.0, -52.0
LOW = old.exit_lift.PRESS + 9
PLANE = LOW + law.LIFT + old.DEPRESSED
MAKE = 7.75
FULL = 6.1
CENTER = -41.5
WIRE_Z = 88.5
MOUNT_X = -164.25
HOLES = (79.65, 83.75)


def pilot(z):
    return cam.motion.y_hole(MOUNT_X, -45.0, z, 4.6, 1.65)


def drilled(link):
    for z in HOLES:
        link = link.cut(pilot(z))
    return link


@cache
def fasteners():
    return {
        f"bolt{i}": cam.motion.y_hole(MOUNT_X, -44, z, 6, 1.6).union(
            cam.motion.y_hole(MOUNT_X, -40.2, z, 1.6, 3.8)
        )
        for i, z in enumerate(HOLES)
    }


@cache
def bracket():
    # Roof-down print. The L seats on the two exposed faces of the back rail.
    tongue = old.box(-184.5, -177.3, -55.35, -46.15, PLANE, PLANE + 1.6)
    for a, b, d in old.PINHOLES:
        tongue = tongue.cut(old.cyl(X - a, Y - b, PLANE - 1, PLANE + 3, d))
    leg = old.box(-180.5, -176.3, -47.1, -41, 77.8, PLANE + 1.6)
    foot = old.box(-177, -161.5, -43, -41, 77.5, PLANE + 1.6)
    for z in HOLES:
        foot = foot.cut(cam.motion.y_hole(MOUNT_X, -42, z, 4, 2.3))
    return tongue.union(leg).union(foot)


@cache
def pair():
    # Installation envelope of a pair of fine conductors held flat to each other.
    v = cq.Vector
    line = cq.Edge.makeLine
    turn = cq.Edge.makeThreePointArc
    r = 4.5
    q = r / sqrt(2)
    z = WIRE_Z
    a = v(-181, -49.6, z)
    b = v(-181, CENTER - r, z)
    c = v(-181 + r, CENTER, z)
    d = v(187 - r, CENTER, z)
    e = v(187, CENTER - r, z)
    f = v(187, -57, z)
    g = v(187, -61, z - 4)
    h = v(187, -61, 83.92)
    path = cq.Wire.assembleEdges(
        [
            line(a, b),
            turn(b, v(-181 + r - q, CENTER - r + q, z), c),
            line(c, d),
            turn(d, v(187 - r + q, CENTER - r + q, z), e),
            line(e, f),
            turn(f, v(187, -57 - sqrt(8), z - 4 + sqrt(8)), g),
            line(g, h),
        ]
    )
    body = cq.Workplane("XZ", origin=a).circle(1.25).sweep(path)
    return body, path.Length()


@cache
def original(travel):
    return old.build(ex=travel)


def parts(travel=5):
    if not 0 <= travel <= law.LIFT:
        raise ValueError("travel")
    result = {"shoe": bracket(), "pair": pair()[0]} | fasteners()
    # Same upright detector as right E_UP, rotated about Z. Pin pattern symmetric in Y.
    for key, p in original(5).items():
        if key.startswith("exit_up_"):
            result[key[8:]] = p.rotate(
                (185.15, -61, 0), (185.15, -61, 1), 180
            ).translate((X - 185.15, Y + 61, 4))
    result["tip"] = old.cyl(
        X, Y, max(PLANE - old.FREE, LOW + travel), PLANE - 5.9, 1.27
    )
    return result


def tolerance(error=0.0, onset=MAKE, extra=0.0):
    # Positive error moves the mounting plane away from the carrier.
    separation = old.DEPRESSED + error
    return {
        "down_gap": separation + law.LIFT - old.FREE,
        "rise_to_make": law.LIFT + separation - onset,
        "make_margin": onset - separation,
        "bottom_margin": separation - extra - FULL,
    }


@cache
def raised():
    return cam.pose(law.STROKE, pin=True)


def export():
    path = HERE / "shoe.stl"
    cq.exporters.export(
        on_bed(bracket().rotate((0, 0, 0), (1, 0, 0), 180), None),
        str(path),
        tolerance=0.01,
    )
    check_stl(path)
    assembly = cq.Assembly(name="Passive_exit")
    data = parts() | {
        k: v[0]
        for k, v in raised().items()
        if k
        in (
            "linkL",
            "exit_sense_carrier",
            "exit_slideL",
            "exit_camL",
            "setL",
            "exit_bushL",
        )
    }
    del data["pair"]
    data["linkL"] = drilled(data["linkL"])
    for k, p in data.items():
        col = {
            "tip": "e78731",
            "shoe": "168076",
            "case": "172f46",
            "exit_sense_carrier": "5480a0",
        }.get(k, "bcb6ab")
        assembly.add(p, name=k, color=cq.Color(*(v / 255 for v in bytes.fromhex(col))))
    out = HERE / "left.step"
    assembly.export(str(out))
    solids = cq.importers.importStep(str(out)).solids().vals()
    if len(solids) != len(data) or not all(s.isValid() for s in solids):
        raise ValueError("STEP readback")
    print("STEP", len(solids), "solids. Wire pair", pair()[1], "mm")


if __name__ == "__main__":
    export()
