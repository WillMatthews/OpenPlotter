"""Independent pressure leaves mounted to the rear magazine. Installed mm."""

import sys
from math import atan, degrees, hypot
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]
import cadquery as cq
import treads
from case import on_bed
from rig import block, round_x
from verify import check_stl

from cad.pick_trial import model as m


def box(x0, x1, y0, y1, z0, z1):
    return block((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0)


def yz(x, w, points):
    return (
        cq.Workplane("YZ", origin=(x - w / 2, 0, 0)).polyline(points).close().extrude(w)
    )


def ypin(x, y0, y1, z, d):
    return cq.Workplane("XZ", origin=(x, y1, z)).circle(d / 2).extrude(y1 - y0)


def mount(x):
    high = m.ROOT_Y + m.LEAN * 14
    a = m.ROOT_Y - 0.15
    b = high - 0.15
    front = yz(x, 29, [(243.4, 215), (a, 215), (b, 229), (243.4, 229)])
    rear = yz(x, 29, [(a + 0.3, 215), (249, 215), (249, 229), (b + 0.3, 229)])
    p = {}
    for i in (-1, 1):
        u = x + i * 10.5
        h = ypin(u, 242, 252, 222, 3.4)
        rear = rear.cut(h)
        sink = cq.Solid.makeCone(
            3.25, 1.7, 1.55, cq.Vector(u, 243.4, 222), cq.Vector(0, 1, 0)
        )
        front = front.cut(h).cut(sink)
        bolt = cq.Solid.makeCone(
            3, 1.5, 1.5, cq.Vector(u, 243.5, 222), cq.Vector(0, 1, 0)
        )
        p["bolt" + str(i)] = ypin(u, 245, 255.5, 222, 2.95).union(bolt)
        nut = cq.Workplane("XZ", origin=(u, 254.9, 222)).polygon(6, 6.35).extrude(3.9)
        p["nut" + str(i)] = nut.cut(ypin(u, 250, 256, 222, 3))
    return p | {"clamp": front, "wedge": rear}


def back(x, w):
    p = box(x - w / 2, x + w / 2, 249, 251, 120, 294 if w > 100 else 242)
    for centre in (-80, 80) if w > 100 else (x,):
        for dx in (-10.5, 10.5):
            p = p.cut(ypin(centre + dx, 248, 252, 222, 3.4))
    return p


def station(x, face, slope):
    leaf = m.Leaf()
    v = leaf.at(face, slope)
    dy = v["slope"]
    # Projected shape, beam centreline, then 0.30 mm Y thickness.
    axis = [(m.ROOT_Y + 14 * m.LEAN, 229)]
    for u in [71 * j / 28 for j in range(29)] + [85]:
        axis.append((leaf.bend(u, v["force"])[0], 215 - u))
    strip = yz(
        x,
        12.7,
        [(a - 0.15, b) for a, b in axis] + [(a + 0.15, b) for a, b in reversed(axis)],
    )
    # Curved smooth shoe. Preserve minimum glue/tape space at the heel.
    nose = m.R - m.PAD
    body = box(x - 17, x + 17, -m.PAD, -0.35, -6.5, 6.5)
    body = body.intersect(round_x(x, nose, 0, 36, 2 * m.R))
    body = body.rotate((0, 0, 0), (1, 0, 0), degrees(atan(dy))).translate(
        (0, v["y"], 137)
    )
    return {"leaf": strip, "shoe": body}


def gate():
    # Front face of the stored page passes Y240 at the bottom of the lip.
    def y(z):
        return 240 - (z - 119.5) * m.SLOPE

    p = yz(
        0,
        301,
        [
            (y(119.5), 119.5),
            (y(151), 151),
            (y(151) - 1.5, 151),
            (y(119.5) - 1.5, 119.5),
        ],
    )
    for i in (-1, 1):
        p = p.cut(block(i * 80, 240, 137, 24, 8, 20))
    return p


def rail():
    p = box(-150.5, 150.5, 218.3, 238.3, 119.5, 124.5)
    # Optical arm clearance.
    p = p.cut(box(28, 46, 231, 240, 119, 125))
    screws = {}
    for i in (-1, 1):
        for y in (222, 233):
            p = p.cut(round_x(i * 146.5, y, 122, 10, 2.5))
            head = round_x(i * 157, y, 122, 3, 5.5)
            screws[f"screw_{i}_{y}"] = round_x(i * 149.5, y, 122, 12, 2.45).union(head)
    return {"rail": p} | screws


def panels(scene):
    out = {}
    for i, side in ((-1, "L"), (1, "R")):
        key = "magazine" + side
        p = scene[key]
        for y in (222, 233):
            p = p.cut(round_x(i * 153, y, 122, 7, 3.4))
        out[key] = p
    return out


def assembly(n=10, park=True, load=False):
    slope = m.SLOPE if park else 0
    depth = n * 0.1 * hypot(1, slope)
    lean = 210 * slope
    bottom = 240 - 0.5 * slope
    items = {
        "backplate": back(0, 301),
        "gate": gate(),
        "shim": box(30, 44, 237.8, 238.3, 125, 132),
    } | rail()
    if n:
        items["pack"] = yz(
            0,
            297,
            [
                (bottom, 120),
                (bottom + depth, 120),
                (bottom + depth - lean, 330),
                (bottom - lean, 330),
            ],
        )
    if load:
        if park:
            raise ValueError("use vertical load test")
        items["loader"] = box(-110, 110, 240 + depth, 241 + depth, 124, 352)
    for x in (-80, 80):
        components = mount(x) | station(
            x, 240 - 17.5 * slope + depth + int(load), slope
        )
        items.update({f"{k}_{x}": p for k, p in components.items()})
        for key, (p, *_) in treads.wheel(True).items():
            if not park and not load:
                p = p.rotate((0, 0, 0), (1, 0, 0), -180)
            items[f"tyre_{key}_{x}"] = p.translate((x, 230, 137))
    return items


def inspect(pieces, environment=None):
    others = {
        n: (p.val(), p.val().BoundingBox()) for n, p in (environment or {}).items()
    }
    errors = []
    for n, p in pieces.items():
        if len(p.solids().vals()) != 1 or not p.val().isValid():
            raise ValueError(n)
        s = p.val()
        a = s.BoundingBox()
        for key, (ob, b) in others.items():
            if (
                a.xmin >= b.xmax - 1e-6
                or a.xmax <= b.xmin + 1e-6
                or a.ymin >= b.ymax - 1e-6
                or a.ymax <= b.ymin + 1e-6
                or a.zmin >= b.zmax - 1e-6
                or a.zmax <= b.zmin + 1e-6
            ):
                continue
            if n.startswith("tyre_") and key.startswith("tyre_"):
                continue
            v = s.intersect(ob).Volume()
            if v > 1e-5:
                errors.append((n, key, v))
        others[n] = (s, a)
    return errors


def audit():
    fascia = run_path(str(HERE.parents[1] / "electronics/fascia/fit.py"))
    model = fascia["model"]
    scene = model.shelf.build()
    obs = fascia["overlay"](model.build(scene))
    old = {"stock", "stack_back", "stack_datum", "stack_platen"}
    keep = {
        n: cq.Workplane("XY").newObject([s])
        for n, s in obs.items()
        if n not in old
        and not n.startswith(("pick_hub", "pick_ring"))
        and s.BoundingBox().ymax > 208
        and s.BoundingBox().zmax > 105
    }
    from electronics.limits import fit as lim

    keep.update(panels(keep))
    keep["pad_window"] = model.PAPER["paths"]()["pad"]
    print(len(obs), len(keep), flush=True)
    sight = model.PAPER["paths"]()["stock"]
    # Check a rotating tyre envelope at tangent contact and the overrun
    # through the lower lip. Neither should enter fixed structure.
    swept = {f"wheel_{x}": round_x(x, 230, 137, 20, 20) for x in (-80, 80)}
    swept["one_sheet"] = box(-148.5, 148.5, 240, 240.1, 116, 120)
    fixed = {
        n: p
        for n, p in assembly().items()
        if not n.startswith(("pack", "tyre", "leaf", "shoe"))
    }
    bad = inspect(swept, fixed)
    if bad:
        raise ValueError(bad)
    for n, park, load in [
        (1, True, False),
        (10, True, False),
        (1, False, False),
        (10, False, False),
        (10, False, True),
    ]:
        switch = {
            k: p
            for k, p in lim.build(deg=0 if park or load else 180).items()
            if k.startswith("pick_")
        }
        p = assembly(n, park, load)
        errors = inspect(p, keep | switch)
        errors += inspect(
            {"stock_window": sight}, {k: s for k, s in p.items() if k != "pack"}
        )
        if p["pack"].val().intersect(sight.val()).Volume() < 0.09 * n:
            raise ValueError("stock outside beam")
        print(n, park, load, errors, flush=True)
        if errors:
            raise ValueError(errors)


def jig(n):
    # Keep installed coordinates until final rotation. Gravity along -Y.
    if n not in (1, 10):
        raise ValueError(n)
    table = back(0, 50)
    p = mount(0) | station(0, 240 + n * 0.1, 0)
    for i in (-1, 1):
        x = i * 19
        foot = block(x, 229.5, 220, 8, 39, 44).union(block(i * 25, 212, 220, 20, 4, 44))
        for z in (205, 235):
            table = table.cut(ypin(x, 248, 252, z, 3.4))
            foot = foot.cut(ypin(x, 236, 250, z, 2.5))
            p[f"fix_{i}_{z}"] = ypin(x, 239, 251, z, 2.4).union(
                ypin(x, 251, 254, z, 5.5)
            )
        p[f"foot_{i}"] = foot
    p.update(
        {
            "coupon": table,
            "balance": box(-38, 38, 210, 234, 90, 184),
            "pan": box(-30, 30, 234, 236, 109, 165),
            "anvil": box(-11, 11, 236, 240.1, 127, 147),
        }
    )
    if n == 10:
        p["foil"] = box(-11, 11, 240.1, 241, 127, 147)
    return {
        k: v.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 137, -210))
        for k, v in p.items()
    }


def publish():
    pair = jig(1)
    for entries in (pair, jig(10)):
        faults = inspect(entries)
        if faults:
            raise ValueError(faults)
    entries = assembly(10, False)
    for name, src in [("balance", pair), ("pickup", entries)]:
        group = cq.Assembly(name=name + "_trial")
        for n, p in src.items():
            colour = (
                (0.05, 0.49, 0.4)
                if n.startswith(("shoe", "wedge", "clamp", "foot", "anvil"))
                else (0.92, 0.54, 0.12)
                if n.startswith(("pack", "leaf", "foil"))
                else (0.45, 0.53, 0.60)
            )
            group.add(p, name=n, color=cq.Color(*colour))
        path = HERE / (name + ".step")
        group.export(str(path))
        read = cq.importers.importStep(str(path))
        if len(read.solids().vals()) != len(src):
            raise ValueError(path)
        print(name, len(src), flush=True)
    for name, part, bed in [
        ("anvil", pair["anvil"], None),
        ("foot", pair["foot_1"], None),
        ("wedge", entries["wedge_80"], "side"),
        ("clamp", entries["clamp_80"], "side"),
        ("shoe", entries["shoe_80"], "side"),
    ]:
        path = HERE / (name + ".stl")
        cq.exporters.export(
            on_bed(part, bed), str(path), tolerance=0.01, angularTolerance=0.1
        )
        check_stl(path)


if __name__ == "__main__":
    publish()
    audit()
