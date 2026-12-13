"""Exact hidden line removal for assembly plates. Output coordinates in mm."""

import json
from pathlib import Path

import batch
import cadquery as cq
import case
import feeder
import jig
import motion
import rig
import tray
from OCP.BRepLib import BRepLib
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape

CACHE = Path(__file__).parent / "mesh" / "views"
FRONT = ((0, -1, 0), (1, 0, 0))
RIGHT = ((1, 0, 0), (0, 1, 0))
TOP = ((0, 0, 1), (1, 0, 0))
ISO = ((1, -2, 1.5), (2, 1, 0))


def project(items, view, offsets=None):
    offsets = offsets or {}
    v, h = view
    algo = HLRBRep_Algo()
    for name, (wp, *_) in items.items():
        shape = wp.val()
        algo.Add(shape.translate(offsets.get(name, (0, 0, 0))).wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(), gp_Dir(*v), gp_Dir(*h))))
    algo.Update()
    algo.Hide()
    hl = HLRBRep_HLRToShape(algo)
    curves = []
    for wrapped in [hl.VCompound(), hl.Rg1LineVCompound(), hl.OutLineVCompound()]:
        if wrapped.IsNull():
            continue
        BRepLib.BuildCurves3d_s(wrapped, 1e-6)
        for edge in cq.Shape.cast(wrapped).Edges():
            c = edge._geomAdaptor()
            points = GCPnts_QuasiUniformDeflection(
                c, 0.03, c.FirstParameter(), c.LastParameter()
            )
            if not points.IsDone():
                raise ValueError("edge discretization")
            line = []
            for i in range(1, points.NbPoints() + 1):
                p = points.Value(i)
                line.append((round(p.X(), 4), round(p.Y(), 4)))
            if len(line) > 1:
                curves.append(line)
    if not curves:
        raise ValueError("empty projection")
    return curves


def save(name, parts, view=ISO, offsets=None):
    print(name, flush=True)
    curves = project(parts, view, offsets)
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / f"{name}.json").write_text(json.dumps(curves))


def selected(parts, keys):
    return {k: parts[k] for k in keys.split()}


def build():
    j = jig.assembly()
    del j["scrap"]
    save("jig", j)
    save("jigfront", j, FRONT)
    save(
        "jigside",
        selected(
            j,
            "base shaft grit arm pinch clevis front rear spring lower_pin top_pin pivot",
        ),
        RIGHT,
    )
    ax = selected(j, "axle axle_head arm pinch_bush pinch washer axle_lock")
    save(
        "axle",
        ax,
        ISO,
        {
            "axle": (23, 0, 0),
            "axle_head": (23, 0, 0),
            "pinch_bush": (-5, 0, 0),
            "pinch": (-10, 0, 0),
            "washer": (-15, 0, 0),
            "axle_lock": (-20, 0, 0),
        },
    )
    m = rig.assembly()
    save("m1front", m, FRONT)
    save("m1top", {n: p for n, p in m.items() if n != "deck"}, TOP)
    save("m1side", m, RIGHT)
    save("econ", rig.assembly(economy=True), RIGHT)
    x = motion.gantry()
    save("xfront", x, FRONT)
    save("xtop", x, TOP)
    pen = motion.moving(0, 0)
    save("pinside", pen, RIGHT)
    save("pinfront", pen, FRONT)
    del pen["barrel"], pen["nib"]
    save(
        "lift",
        pen,
        ISO,
        {
            "block": (0, 20, 0),
            "servo": (24, 0, 0),
            "adapter": (0, 0, 48),
            "horn": (16, -23, 0),
            "belt_link": (0, 18, 30),
            "belt_clamp": (0, 42, 30),
        },
    )
    frame = case.shell()
    off = {}
    for name in frame:
        if name.startswith(("foot", "side", "lip")):
            off[name] = ((36 if "R" in name else -36), 0, 0)
        if name.startswith(("key", "light", "fascia")):
            off[name] = (0, -45, 0)
        if name.startswith(("window", "insert", "sill")):
            off[name] = (0, 0, 65)
    save("shell", frame, ISO, off)
    save("casefront", frame, FRONT)
    f = feeder.feeder()
    save(
        "feedside",
        {
            k: v
            for k, v in f.items()
            if not k.endswith(("drive", "axle"))
            and k not in ("magazineR", "transferR", "backR")
        },
        RIGHT,
    )
    save("feedfront", f, FRONT)
    t = tray.tray()
    save("trayfront", t, FRONT)
    save("trayopen", tray.tray(90), FRONT)
    save("traytop", t, TOP)
    a = batch.assembled()
    save("fullside", a, RIGHT)
    save("full", a)


if __name__ == "__main__":
    build()
