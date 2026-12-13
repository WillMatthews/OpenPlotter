"""Bench geometry for a hand-fed, end-supported MGN12 rail. No stock CAD edits."""

import sys
from math import asin, degrees, sqrt
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "cad"))
import cadquery as cq
import rig
import sweep
from case import on_bed
from motion import vertical, y_hole
from rig import block, tube
from verify import check_stl


def end():
    # Tap the existing stand and motor shelf pitches M5 from below.
    piece = block(174, 58, 82, 46, 20, 20)
    for x in (157.5, 169):
        piece = piece.cut(vertical(x, 58, 71, 16, 4.2))
    # Nominal 16 holes at 25 mm pitch, 12.5 at each rail end.
    for x in (162.5, 187.5):
        piece = piece.cut(y_hole(x, 54, 82, 14, 2.5))
    return piece


def shim():
    return tube(169.5, rig.MY, rig.MOTOR_Z, 3, 7, 3.5)


def variant():
    parts = sweep.gantry()
    del parts["beam"]
    # 21.5 mm shortest motor shaft. Flip the Y hub towards the bracket.
    parts.update(
        sweep.pack(
            {
                "x_drive_shaft": vertical(-181, 88, 69, 21.5, 5),
                "20T": tube(186, rig.MY, 26, 8, 2 * rig.SMALL, 5)
                .union(tube(181.5, rig.MY, 26, 1, 16, 5))
                .union(tube(190.5, rig.MY, 26, 1, 16, 5))
                .union(tube(177.5, rig.MY, 26, 7, 12, 5)),
                "motor_shaft": rig.round_x(178.75, rig.MY, 26, 21.5, 5),
                "motor": block(148, rig.MY, 26, 40, 42.3, 42.3),
                "motor_boss": tube(169, rig.MY, 26, 2, 22, 5),
                "endR": end(),
                "endL": end().mirror("YZ"),
            }
        )
    )
    for i in (-15.5, 15.5):
        for j in (-15.5, 15.5):
            parts[f"shim{i}{j}"] = (shim().translate((0, i, j)), "grey", False)
    guide = block(0, 44, 82, 400, 8, 12)
    for sign in (-1, 1):
        for x in (162.5 * sign, 187.5 * sign):
            guide = guide.cut(y_hole(x, 44, 82, 10, 3.6)).cut(y_hole(x, 41.5, 82, 4, 6))
            screw = y_hole(x, 42, 82, 3, 5.5).union(y_hole(x, 49.5, 82, 12, 2.4))
            parts[f"rail_screw{x}"] = (screw, "grey", False)
    parts["guide"] = (guide, "grey", False)
    return parts


def pinches():
    # Two 624ZZs per side with one nominally volume-preserving 10 mm sleeve.
    od = sqrt(13**2 + 15**2 - 12**2)
    tilt = degrees(asin((8 - od / 2) / rig.PIVOT))
    print(f"Upper OD {od:.3f}, closing angle {tilt:.3f}°")
    original = rig.assembly()
    result = {}
    for side, sign in (("left", -1), ("right", 1)):
        objs = {k: original[side + "_" + k][0] for k in ("arm", "head", "axle")}
        objs["pinch"] = tube(sign * 143, 0, rig.AXLE, 10, od, 4)
        objs["spacer"] = tube(sign * 150, 0, rig.AXLE, 4, 6, 4)
        for key, obj in objs.items():
            result[side + "_" + key] = obj.rotate(
                (0, rig.PIVOT, rig.AXLE), (1, rig.PIVOT, rig.AXLE), tilt
            )
    return sweep.pack(result)


def main():
    parts = variant() | pinches()
    with patch.object(sweep, "gantry", return_value=parts):
        sweep.main()
    for n, p, bed in [
        ("endR", end(), "front"),
        ("endL", end().mirror("YZ"), "front"),
        ("shim", shim(), "side"),
    ]:
        dest = HERE / (n + ".stl")
        cq.exporters.export(
            on_bed(p, bed), str(dest), tolerance=0.01, angularTolerance=0.1
        )
        check_stl(dest)
    group = cq.Assembly(name="RailEnds")
    for name, (p, *_) in parts.items():
        if (
            name.startswith(("end", "rail_screw", "guide", "motor", "shim", "20T"))
            or name.endswith(("_pinch", "_arm", "_head", "_axle", "_spacer"))
            and name != "idler_spacer"
        ):
            group.add(
                p,
                name=name,
                color=cq.Color(
                    "teal" if name.startswith(("end", "shim")) else "slategray"
                ),
            )
    out = HERE / "overlay.step"
    group.export(str(out))
    readback = cq.importers.importStep(str(out)).solids().vals()
    if len(readback) != 25 or not all(s.isValid() for s in readback):
        raise ValueError(("STEP", len(readback)))
    print("25 STEP solids and three print files checked")


if __name__ == "__main__":
    main()
