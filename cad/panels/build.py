"""Produce full-width stock profiles from the installed hand and pocket panels."""

import csv
from pathlib import Path

import cadquery as cq
import case
import ezdxf
import shelf
from rig import check

HERE = Path(__file__).resolve().parent
PAIRS = ("roof", "back", "apron", "throat", "fascia", "sill")


def join(data, stem):
    """Continue just the material on the centre edge across the 0.4 mm joint."""
    left, right = (data[stem + s][0] for s in "LR")
    a = left.val().BoundingBox().xmax
    b = right.val().BoundingBox().xmin
    if abs(b - a - 0.4) > 1e-4:
        raise ValueError((stem, a, b))
    faces = left.faces(">X").vals()
    out = left
    v = left.val().Volume() + right.val().Volume()
    for face in faces:
        if face.normalAt().x < 0.99999:
            raise ValueError(stem)
        plug = cq.Solid.extrudeLinear(
            face.outerWire(), face.innerWires(), cq.Vector(b - a, 0, 0)
        )
        out = out.union(plug)
        v += face.Area() * (b - a)
    out = out.union(right)
    if abs(out.val().Volume() - v) > 0.001 or len(out.solids().vals()) != 1:
        raise ValueError(stem)
    return out


def install(data):
    cut = {}
    replaced = set()
    forward = data["fasciaL"][0].val().Center().y < -60
    if forward:
        # Keep ends on the batch shell. Sliding them with the apron fouls the guide bar.
        for end in ("endL", "endR"):
            cut[end] = data[end]
            replaced.add(end)
    for name in PAIRS:
        p = join(data, name)
        replaced.update(name + s for s in "LR")
        if not forward and name == "fascia":
            for end in ("endL", "endR"):
                p = p.union(data[end][0])
                replaced.add(end)
        cut[name] = (p, *data[name + "L"][1:])
    for name in ("lipL", "lipR", "sideL", "sideR"):
        cut[name] = data[name]
        replaced.add(name)
    check({k: v for k, v in data.items() if k not in replaced} | cut)
    return cut


def make(kind):
    data = case.cabinet_frame() if kind == "hand" else shelf.build()
    cut = install(data)
    return profiles(kind, cut)


def profiles(kind, cut):
    folder = HERE / kind
    folder.mkdir(exist_ok=True)
    rows = []
    for name, (p, color, bed) in cut.items():
        flat = case.on_bed(p, bed)
        bb = flat.val().BoundingBox()
        profile = (
            cq.Workplane("XY")
            .add(flat.val())
            .section(bb.zlen / 2)
            .translate((0, 0, -bb.zlen / 2))
        )
        face = profile.val()
        print(
            kind,
            name,
            round(bb.xlen, 2),
            round(bb.ylen, 2),
            round(bb.zlen, 2),
            face.ShapeType(),
            len(profile.wires().vals()),
            flush=True,
        )
        cq.exporters.exportDXF(profile, str(folder / (name + ".dxf")))
        path = folder / (name + ".dxf")
        doc = ezdxf.readfile(path)
        if doc.units != 4 or any(
            e.dxftype() not in ("CIRCLE", "LINE", "ARC") for e in doc.modelspace()
        ):
            raise ValueError((path, doc.units))
        readback = cq.importers.importDXF(str(path))
        if (
            len(readback.faces().vals()) != 1
            or not readback.val().isValid()
            or len(readback.wires().vals()) != len(profile.wires().vals())
        ):
            raise ValueError(path)
        rebuilt = readback.wires().toPending().extrude(round(bb.zlen))
        if (
            rebuilt.val().Volume()
            + flat.val().Volume()
            - 2 * rebuilt.intersect(flat).val().Volume()
        ) > 0.01:
            raise ValueError(("geometry drift", path))
        rows.append(
            [
                name,
                color,
                round(bb.xlen, 2),
                round(bb.ylen, 2),
                round(bb.zlen),
                len(readback.wires().vals()) - 1,
                round(sum(e.Length() for e in readback.edges().vals()), 1),
            ]
        )
    with (folder / "stock.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "part",
                "colour",
                "width_mm",
                "height_mm",
                "stock_mm",
                "internal_cuts",
                "length_mm",
            ]
        )
        w.writerows(rows)
    return cut


if __name__ == "__main__":
    for option in ("hand", "pocket"):
        make(option)
