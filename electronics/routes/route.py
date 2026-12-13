"""Check the four angle looms against the assembled machine."""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "installed"))
import build as model
import cadquery as cq
from usb import proposed

V = cq.Vector
R = 6
D = 4.5


def routes(boards):
    for i, key in enumerate(model.DRIVES):
        x = model.centre(boards["mux"][f"J{i + 2}"])[0]
        a, b, c = model.centre(boards[key + "_angle"]["J1"])
        b += 8.3
        z = 45 - 6 * i
        start = [(x, 177.5, 11.5), (x, 184, 11.5), (x, 184, z)]
        if i < 2:
            u = -190 + 11 * i
            rest = [(u, 184, z), (u, 254, z), (u, 254, c), (a, 254, c)]
        elif i == 2:
            rest = [(-137, 184, z), (-137, 170, z), (a, 170, z), (a, 170, c)]
        else:
            rest = [
                (-125, 184, z),
                (-125, 145, z),
                (-125, 145, 40),
                (-125, 121, 40),
                (-198, 121, 40),
                (-198, 121, 21),
                (-198, 41, 21),
                (-198, 41, c),
                (-198, -23, c),
                (a, -23, c),
            ]
        yield key, start + rest + [(a, b, c)]


def wire(points):
    edges = []
    prev = V(*points[0])
    for p, q, r in zip(points, points[1:], points[2:]):
        u, v, w = (V(*p) for p in (p, q, r))
        d = (u - v).normalized()
        e = (w - v).normalized()
        assert abs(d.dot(e)) < 1e-6
        a = v + d * R
        b = v + e * R
        if (prev - a).dot(d) < -1e-5:
            raise ValueError(("short segment", p, q, r))
        if (prev - a).Length > 1e-5:
            edges.append(cq.Edge.makeLine(prev, a))
        edges.append(
            cq.Edge.makeThreePointArc(a, v + (d + e) * (R - R / math.sqrt(2)), b)
        )
        prev = b
    end = V(*points[-1])
    assert (end - prev).dot(e) > 0
    edges.append(cq.Edge.makeLine(prev, end))
    return cq.Wire.assembleEdges(edges)


def nearby(edge_bb, bb, clear):
    return all(
        getattr(edge_bb, axis + "min") - clear < getattr(bb, axis + "max")
        and getattr(edge_bb, axis + "max") + clear > getattr(bb, axis + "min")
        for axis in "xyz"
    )


def run(pose, export=False):
    print(pose, flush=True)
    items = model.shelf.build(**model.integration.POSES[pose])
    if pose == "eject":
        del items["sheet"]
    mech, boards, reserved = model.build(items)
    obstacles = {
        k: v[0].val()
        for k, v in mech.items()
        if not k.startswith(("tie_saddle_", "saddle_screw_"))
    }
    for prefix, group in (
        ("component_", model.flat(boards)),
        ("", reserved),
        ("service_", proposed()),
    ):
        for key, part in group.items():
            if prefix + key in obstacles:
                raise ValueError(f"duplicate obstacle {prefix}{key}")
            obstacles[prefix + key] = part.val()
    print(len(obstacles), "obstacles before cable insertion", flush=True)
    for x, z in [(-190, 45), (-179, 39)]:
        obstacles["backL"] = obstacles["backL"].cut(
            cq.Workplane("XZ", origin=(x, 212, z)).circle(5).extrude(8).val()
        )
    boxes = {k: s.BoundingBox() for k, s in obstacles.items()}
    errors = []
    cables = {}
    for i, (name, points) in enumerate(routes(boards)):
        path = wire(points)
        print(name, round(path.Length(), 2), points[-1], flush=True)
        edges = [(e, e.BoundingBox()) for e in path.Edges()]
        tight = (1.0, "none within 1 mm")
        for k, s in obstacles.items():
            if k in (name + "_sense_connector", "mux_J" + str(i + 2)):
                continue
            allowance = D if k in cables else D / 2
            for edge, bb in edges:
                if not nearby(bb, boxes[k], allowance + 1.0):
                    continue
                gap = edge.distance(s) - allowance
                tight = min(tight, (gap, k))
                if gap < 1e-5:
                    errors.append((name, k, round(gap, 4)))
        print("minimum gap", tight, flush=True)
        if name in obstacles:
            raise ValueError(f"cable shadows {name}")
        obstacles[name] = path
        boxes[name] = path.BoundingBox()
        cables[name] = (points, path)
    if errors:
        raise ValueError(errors)
    if export:
        publish(cables, obstacles["backL"])
    return cables


def publish(cables, back):
    from case import on_bed
    from drawing import COLOURS, draw
    from verify import check_stl

    body = cq.Workplane().add(back)
    group = cq.Assembly(name="Feedback")
    group.add(body, name="backL", color=cq.Color("burlywood"))
    mesh = HERE / "backL.stl"
    cq.exporters.export(
        on_bed(body, "front"), str(mesh), tolerance=0.02, angularTolerance=0.1
    )
    check_stl(mesh)
    for colour, (name, (points, path)) in zip(COLOURS, cables.items(), strict=True):
        cable = cq.Workplane("XZ", origin=points[0]).circle(D / 2).sweep(path)
        expected = path.Length() * math.pi * (D / 2) ** 2
        if not math.isclose(cable.val().Volume(), expected, rel_tol=1e-5):
            raise ValueError(name + " sweep volume")
        rgb = [int(colour[j : j + 2], 16) / 255 for j in (1, 3, 5)]
        group.add(cable, name=name, color=cq.Color(*rgb))
    dest = HERE / "feedback.step"
    group.export(str(dest))
    solids = cq.importers.importStep(str(dest)).solids().vals()
    if len(solids) != 5 or not all(s.isValid() for s in solids):
        raise ValueError("invalid STEP")
    draw(cables)


if __name__ == "__main__":
    for pose in sys.argv[1:] or ["draw", "registered", "handoff", "eject"]:
        run(pose, export=pose == "draw")
