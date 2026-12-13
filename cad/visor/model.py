"""Removable smoked front screen for the 350 mm hand machine."""

from functools import cache
from pathlib import Path

import cadquery as cq
from case import incline, on_bed
from glazing import model as glass
from motion import vertical
from pen_wire.wire import box
from verify import check_stl

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "mesh" / "visor"
X = glass.X
Y = glass.SCREWS[-1]
BASE = 98
WIDTH = 400
HEIGHT = 60
DEPTH = 5


@cache
def support():
    # Reuse the front retainer seat, its pilot and M3 screw. The inner key
    # drops into the empty storage recess to prevent yaw about that screw.
    foot = box(175.5, 204, -130, -107, 3.8, 6.8)
    foot = foot.union(box(175.5, 179.7, -130, -107, 0.1, 4.4))
    foot = incline(foot.cut(vertical(X, Y, 3, 5, 3.4)))
    # Return above and outside the left and right servo paths.
    reach = box(198.5, 204, -44, -8, 101.6, 105.8)
    # A closed end, roof and floor retain the pane without drilling acrylic.
    post = box(192, 204, -52, -40, 95.5, 162).edges("|X").fillet(2.3)
    slot = box(190, 201.5, -49, -43, 98, 159.4)
    return foot.union(reach).union(post).cut(slot)


def pieces():
    items = {"visor": (box(-200, 200, -48.5, -43.5, 98, 158), "smoke", None)}
    for sign, t in ((1, "R"), (-1, "L")):
        items["socket" + t] = (glass.handed(support(), sign), "ink", None)
    return items


def fit(data):
    result = data.copy()
    for t in "LR":
        del result["turn" + t + "2"]
    result.update(pieces())
    return result


def write():
    CACHE.mkdir(parents=True, exist_ok=True)
    scene = cq.Assembly(name="Lift_off_screen")
    show = pieces() | {
        k: v
        for k, v in glass.parts().items()
        if k.startswith(("pinL2", "pinR2", "lip"))
    }
    from hand.power import BORE
    from pen_wire.wire import post

    p, c, b = show["lipR"]
    show["lipR"] = p.cut(post(*BORE, 87, 101, 4)), c, b
    for k, (p, col, _) in show.items():
        hue = {
            "ink": (0.11, 0.16, 0.2, 1),
            "grey": (0.65, 0.68, 0.69, 1),
            "bone": (0.9, 0.87, 0.78, 1),
            "smoke": (0.16, 0.23, 0.26, 0.5),
        }[col]
        scene.add(p, name=k, color=cq.Color(*hue))
        if k.startswith("socket") or k == "visor":
            cq.exporters.export(
                p,
                str(CACHE / (col + "-" + k + ".stl")),
                tolerance=0.01,
                angularTolerance=0.08,
            )
        if k.startswith("socket"):
            flat = on_bed(
                p if k == "socketR" else p.rotate((0, 0, 0), (0, 0, 1), 180), "side"
            )
            path = HERE / (k + ".stl")
            cq.exporters.export(flat, str(path), tolerance=0.01, angularTolerance=0.08)
            check_stl(path)
    step = HERE / "visor.step"
    scene.export(str(step))
    parts = cq.importers.importStep(str(step)).solids().vals()
    if len(parts) != 7 or not all(p.isValid() for p in parts):
        raise ValueError("STEP readback")
    print("7 solids, socket mm3", support().val().Volume(), flush=True)


if __name__ == "__main__":
    write()
