"""Two top-removable paper datums on the 350 mm hand-fed cabinet."""

from pathlib import Path

import cadquery as cq
import case
import electrics
from manual import model
from rig import block, check, round_x
from verify import check_stl

HERE = Path(__file__).resolve().parent
X = 120
DECK = 54.1
FACE = 198
WALL = 206
WIDTH = 14
Z = 113.5
CAP = 134.5
RISE = 60
SLOT = 196.8


def key(x):
    blade = block(
        x, (FACE + WALL) / 2, (DECK + Z + 4) / 2, WIDTH, WALL - FACE, Z + 4 - DECK
    )
    handle = block(x, 198, (Z + CAP) / 2, WIDTH, 24, CAP - Z).edges("|X").fillet(3)
    return (
        blade.union(handle)
        .cut(round_x(x, 198, 124, 18, 11))
        .cut(block(x, 202, 84, 18, 4, 38).edges("|X").fillet(1.7))
    )


def roof(data):
    for s, t in ((-1, "L"), (1, "R")):
        p, col, bed = data["roof" + t]
        p = p.cut(block(s * X, (SLOT + 208) / 2, 110, WIDTH + 2, 208 - SLOT, 9))
        data["roof" + t] = (p, col, bed)


def test():
    data = model.build(x=-132, lift=4, rear=FACE)
    roof(data)
    sweeps = {}
    for sign, k in ((-1, "L"), (1, "R")):
        x = sign * X
        # Union of two conservative prisms contains the entire straight pull.
        blade = block(x, 202, (DECK + Z + 4 + RISE) / 2, WIDTH, 8, Z + 4 + RISE - DECK)
        cap = block(x, 198, (Z + CAP + RISE) / 2, WIDTH, 24, CAP + RISE - Z)
        sweeps[k] = (blade.union(cap),)
        for target in ("sheet", "deck", "back" + k):
            if key(x).val().distance(data[target][0].val()) > 1e-5:
                raise ValueError(target)
    electrics.ensure_clear(sweeps, data)
    for s, t in ((-1, "L"), (1, "R")):
        data["key_" + t] = (key(s * X), "sun", None)
    check(data)
    return data


def export():
    data = test()
    model3 = cq.Assembly(name="OpenPlotter_registration")
    colors = {"sun": "ef6324", "ink": "283e48", "bone": "e8dfcd", "cream": "fafafa"}
    for k in ("roofL", "roofR", "deck", "backL", "backR", "key_L", "key_R", "sheet"):
        part, col, _ = data[k]
        if k == "sheet":
            col = "ink"
        rgb = bytes.fromhex(colors[col])
        model3.add(part, name=k, color=cq.Color(*(v / 255 for v in rgb)))
        if k in ("roofL", "roofR", "key_R"):
            dest = HERE / ("stop.stl" if k == "key_R" else k + ".stl")
            flat = case.on_bed(part, "side" if k == "key_R" else "top")
            cq.exporters.export(flat, str(dest), tolerance=0.01, angularTolerance=0.08)
            check_stl(dest)
    model3.export(str(HERE / "square.step"))
    if len(cq.importers.importStep(str(HERE / "square.step")).solids().vals()) != 8:
        raise ValueError("STEP inventory")
    plate = (
        data["roofL"][0]
        .union(data["roofR"][0])
        .union(block(0, 158.3, 110, 0.4, 95.4, 4))
    )
    p = case.on_bed(plate, "top")
    path = HERE / "roof.dxf"
    face = cq.Workplane("XY").add(p.val()).section(2).translate((0, 0, -2))
    cq.exporters.exportDXF(face, str(path))
    reload = cq.importers.importDXF(str(path)).wires().toPending().extrude(4)
    if (
        abs(
            p.val().Volume()
            + reload.val().Volume()
            - 2 * p.intersect(reload).val().Volume()
        )
        > 0.01
    ):
        raise ValueError("profile")
    print(
        len(data),
        "installed pieces, both pulls clear, mm3 per stop",
        key(X).val().Volume(),
    )


if __name__ == "__main__":
    export()
