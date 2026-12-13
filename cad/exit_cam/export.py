"""Rebuild the seven replacements, assemble the new exit and check the profiles."""

from math import cos, radians, sin

import cadquery as cq
from case import on_bed
from exit_cam import hardware as h
from verify import check_stl

FILES = ("exit_camR", "exit_knob", "linkR", "linkL", "exit_slideL", "exit_slideR")
PALETTE = {
    "sun": "EC7538",
    "bone": "DFD7C8",
    "ink": "1A3743",
    "grey": "8C9E9F",
    "slate": "386577",
}


def export():
    data = h.pose(0, pin=True)
    product = cq.Assembly(name="Pocket_140")
    for k, (p, col, _) in data.items():
        rgb = bytes.fromhex(PALETTE.get(col, "839697"))
        product.add(p, name=k, color=cq.Color(*(c / 255 for c in rgb)))
        if k not in FILES:
            continue
        if k.endswith("R"):
            p = p.rotate((0, 0, 0), (0, 1, 0), 180)
        path = h.HERE / (k + ".stl")
        cq.exporters.export(
            on_bed(p, "side"), str(path), tolerance=0.01, angularTolerance=0.07
        )
        check_stl(path)
        print(path.name, flush=True)
    target = h.HERE / "exit.step"
    product.export(str(target))
    solids = cq.importers.importStep(str(target)).solids().vals()
    if len(solids) != len(data) or not all(s.isValid() for s in solids):
        raise ValueError("readback")
    # Project the exported surface vertices back onto the follower normal.
    p = h.lobe()
    v, _ = p.val().tessellate(0.01, 0.07)
    error = 0
    for i in range(1401):
        a = radians(i / 10)
        actual = max((p.y - h.Y) * sin(a) + (p.z - h.Z) * cos(a) for p in v)
        error = max(error, abs(actual - h.law.support(i / 10)[0]))
    if error > 0.01:
        raise ValueError(error)
    print(len(solids), "solids, maximum projection error", error)


if __name__ == "__main__":
    export()
