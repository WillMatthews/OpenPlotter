"""Lift-off glazing. Local axes are the existing 7 degree lid plane."""

from pathlib import Path

import cadquery as cq
import case
import motion
from rig import block
from verify import check_stl

HERE = Path(__file__).resolve().parent
SCREWS = (-18, -81, -118)
X = 187.5
Y = -51
TABLE = -0.5
LAND = 3.8
LEFT = -1
RIGHT = 1


def glass():
    return block(0, Y, TABLE + 1.5, 357, 99, 3)


def strip():
    return block(0, -118.5, TABLE + 1.5, 357, 28, 3)


def ledge():
    # Print underside down. Each lip, two supports and all stops are one piece.
    p = block(192, -73, -2, 24, 146, 4)
    p = p.union(block(179.75, -140.5, -2, 0.5, 11, 4))
    p = p.union(block(177.25, -67.5, -2.25, 5.5, 135, 3.5))
    # Sloping return on the visible outer edge.
    p = p.union(
        cq.Workplane("XZ", origin=(0, 0, 0))
        .polyline([(180, 0), (204, 0), (196, LAND), (180, LAND)])
        .close()
        .extrude(135)
    )
    for y, dy in ((-0.5, 1), (-102.5, 3), (-134, 2)):
        p = p.union(block(177.25, y, 0.75, 5.5, dy, 2.5))
    for y in SCREWS:
        p = p.cut(motion.vertical(X, y, LAND - 6.2, 7, 2.5))
    return p


def toggle():
    return (
        block(-4, 0, 1.5, 19, 10, 3)
        .edges("|Z")
        .fillet(4.9)
        .cut(motion.vertical(0, 0, -1, 5, 3.4))
        .edges(">Z")
        .fillet(0.4)
    )


def fastener():
    return motion.vertical(0, 0, -5, 8, 2.4).union(motion.vertical(0, 0, 3, 3, 5.5))


def handed(p, side):
    return p if side == RIGHT else p.mirror("YZ")


def parts(storage=False, release=False):
    pieces = {"window": (case.incline(glass()), "smoke", None)}
    if storage:
        pieces["insert"] = (case.incline(strip()), "smoke", None)
    lip = ledge()
    tab = toggle()
    screw = fastener()
    for s, t in ((LEFT, "L"), (RIGHT, "R")):
        pieces["lip" + t] = (case.incline(handed(lip, s)), "bone", "slope")
        for i, y in enumerate(SCREWS):
            open_tab = release or (i == 2 and not storage)
            for k, p, col in (("turn", tab, "ink"), ("pin", screw, "grey")):
                if k == "turn" and open_tab:
                    p = p.rotate((0, 0, 0), (0, 0, 1), 90)
                part = handed(p.translate((X, y, LAND)), s)
                pieces[k + t + str(i)] = (case.incline(part), col, None)
    return pieces


def export():
    data = parts(storage=True)
    data.update(
        {k: v for k, v in case.shell().items() if k.startswith(("roof", "sill"))}
    )
    assembly = cq.Assembly(name="OpenPlotter_lift_off")
    colors = {"ink": "293946", "bone": "e8dfcd", "smoke": "627880", "grey": "9dabae"}
    for k, (p, col, _) in data.items():
        assembly.add(
            p, name=k, color=cq.Color(*(v / 255 for v in bytes.fromhex(colors[col])))
        )
    dest = HERE / "glazing.step"
    assembly.save(str(dest))
    if len(cq.importers.importStep(str(dest)).solids().vals()) != len(data):
        raise ValueError("STEP readback")
    for k, p in (
        ("lipL", handed(ledge(), LEFT)),
        ("lipR", ledge()),
        ("turn", toggle()),
    ):
        path = HERE / (k + ".stl")
        cq.exporters.export(case.on_bed(p, None), str(path), tolerance=0.02)
        check_stl(path)
    print(len(data), "solids and three meshes reloaded")


if __name__ == "__main__":
    export()
