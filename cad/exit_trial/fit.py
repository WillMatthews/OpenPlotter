"""Captive, nonmagnetic insert in an externally unchanged exit tube."""

import sys
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(ROOT)]
import actuators
import cadquery as cq
import exit_lift
import integration
import shelf
from rig import block, check, round_x, tube
from verify import check_stl

PAPER = run_path(str(ROOT / "electronics/paper/fit.py"))
START = -161
BAR = 250
Y = exit_lift.Y


def cup():
    # Local X0 is the end of the bar. The undercut-free lip prints last.
    body = tube(-2.75, 0, 0, 13.5, 5.9, 3)
    return body.cut(round_x(2.5, 0, 0, 5, 5.1))


def sleeve():
    return tube(0, 0, 0, 23, 5.85, 3.5)


def trim(z):
    return {
        "weight": round_x(START + BAR / 2, Y, z, BAR, 5),
        "seatL": cup().translate((START, Y, z)),
        "seatR": cup().mirror("YZ").translate((START + BAR, Y, z)),
        **{f"spacer{i}": sleeve().translate((110 + 23 * i, Y, z)) for i in range(3)},
    }


def pose(name):
    options = integration.POSES[name]
    items = shelf.build(**options)
    if name == "eject":
        del items["sheet"]
    # Flat ejection pose omits the draped trailing sheet as in shelf.export.
    parts = {n: p for n, (p, *_) in items.items()}
    board = block(*PAPER["SITES"]["exit"])
    parts["exit_sensor"] = board
    parts["exit_arm"] = PAPER["brackets"]()["exit_arm"][0]
    parts["exit_beam"] = PAPER["paths"]()["exit"]
    shaft = parts["exit_shaft"].val()
    added = trim(shaft.Center().z)
    # Verify the whole stack is inside the original bore with the end fittings
    # in place. Check all machine parts against the actual material volumes.
    check({n: (p, "", None) for n, p in added.items()})
    bounds = {n: p.val().BoundingBox() for n, p in parts.items()}
    for k, p in added.items():
        b = p.val().BoundingBox()
        for n, obstacle in parts.items():
            if (
                PAPER["distances"](b, bounds[n]) <= 1e-6
                and p.val().intersect(obstacle.val()).Volume() > 1e-6
            ):
                raise ValueError((name, k, n))
    end_gaps = (
        added["seatL"].val().distance(parts["exit_sense_cap"].val()),
        added["spacer2"].val().distance(parts["exit_insert"].val()),
    )
    if any(abs(v - 0.5) > 1e-6 for v in end_gaps):
        raise ValueError(("axial stack", end_gaps))
    for k in ("exit_sensor", "exit_arm", "exit_beam"):
        if shaft.distance(parts[k].val()) < 0.949:
            raise ValueError(("optical", k))
    print(
        name,
        len(parts),
        "obstacles, shaft to sensor",
        round(shaft.distance(board.val()), 3),
        "mm",
        flush=True,
    )
    return parts | added


def controls():
    # Pin and dog are alternatives. The original knob is retained in both.
    for angle in (0, 45, 90, 135, 180):
        h = exit_lift.height(angle)
        from tray import tray

        original = exit_lift.at(tray(), angle)
        group = {
            n: original[n]
            for n in (
                "exit_coverL",
                "exit_rod",
                "exit_knob",
                "exit_shaft",
                "exit_sense_cap",
                "exit_insert",
            )
        }
        group.update({n: (p, "", None) for n, p in trim(exit_lift.PRESS + h).items()})
        if angle in (0, 180):
            check(group | {"exit_lock": original["exit_lock"]})
        fixture = {
            n: p
            for n, p in actuators.assembly(out=angle).items()
            if n.startswith("exit_")
        }
        check(group | fixture)
        print("control", angle, flush=True)


def export(parts):
    group = cq.Assembly(name="ExitTrim")
    for n in ("exit_shaft", *trim(0)):
        group.add(
            parts[n],
            name=n,
            color=cq.Color("goldenrod" if n in ("exit_shaft", "weight") else "teal"),
        )
    dest = HERE / "shaft.step"
    group.export(str(dest))
    saved = cq.importers.importStep(str(dest)).solids().vals()
    if len(saved) != 7 or not all(s.isValid() for s in saved):
        raise ValueError("STEP readback")
    for n, p in (("cup", cup()), ("spacer", sleeve())):
        part = p.rotate((0, 0, 0), (0, 1, 0), -90)
        path = HERE / (n + ".stl")
        cq.exporters.export(
            part.translate((0, 0, -part.val().BoundingBox().zmin)),
            str(path),
            tolerance=0.01,
            angularTolerance=0.1,
        )
        check_stl(path)


if __name__ == "__main__":
    controls()
    for name in ("draw", "registered", "handoff", "eject"):
        parts = pose(name)
        if name == "draw":
            export(parts)
