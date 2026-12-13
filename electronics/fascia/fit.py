"""Panel-to-motion service lead. All dimensions in installed shelf coordinates."""

import math
import sys
from functools import reduce
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("installed", "routes")]
import build as model
import cadquery as cq
import route
import usb
from case import on_bed
from rig import block
from verify import check_stl

V = cq.Vector
R = 1.75
HOLE = (-190.5, 10.5)


def turn(a, b, c):
    return cq.Edge.makeThreePointArc(V(*a), V(*b), V(*c))


def line(a, b):
    return cq.Edge.makeLine(V(*a), V(*b))


def loom(bow=94):
    """Start on the free end of the existing single-layer fascia allowance at X−193."""
    q = math.sqrt(0.5)
    p = (-193, -80.9, 79)
    a = (-197.5, -76.4, 79)
    b = (-197.5, -67.4, 70)
    c = (-197.5, -67.4, 56)
    strip = cq.Wire.assembleEdges(
        [
            turn(p, (-193 - 4.5 * q, -76.4 - 4.5 * q, 79), a),
            turn(a, (-197.5, -76.4 + 9 * q, 70 + 9 * q), b),
            line(b, c),
        ]
    )
    first = cq.Workplane("YZ", origin=p).rect(1.2, 6.4).sweep(strip)
    throat = (
        cq.Workplane("XY", origin=c)
        .rect(1.2, 6.4)
        .workplane(offset=-8)
        .circle(R)
        .loft()
    )
    # Two 60 degree tangent arcs shift the bundle 7 mm inward to align with the bore.
    dz = 7 * math.sqrt(3) / 2
    d = (-197.5, -67.4, 48)
    e = (-194, -67.4, 48 - dz)
    f = (-190.5, -67.4, 48 - 2 * dz)
    g = (-190.5, -67.4, 18.5)
    h = (-190.5, -59.4, 10.5)
    i = (-190.5, bow - 9, 10.5)
    j = (-181.5, bow, 10.5)
    k = (-157.75, bow, 10.5)
    l = (-148.75, bow - 9, 10.5)
    m = (-148.75, 43, 10.5)
    n = (-143.75, 38, 10.5)
    o = (-137.5, 38, 10.5)
    trunk = cq.Wire.assembleEdges(
        [
            turn(d, (-190.5 - dz, -67.4, 44.5), e),
            turn(e, (-197.5 + dz, -67.4, f[2] + 3.5), f),
            line(f, g),
            turn(g, (-190.5, -59.4 - 8 * q, 18.5 - 8 * q), h),
            line(h, i),
            turn(i, (-181.5 - 9 * q, bow - 9 + 9 * q, 10.5), j),
            line(j, k),
            turn(k, (-157.75 + 9 * q, bow - 9 + 9 * q, 10.5), l),
            line(l, m),
            turn(m, (-143.75 - 5 * q, 43 - 5 * q, 10.5), n),
            line(n, o),
        ]
    )
    body = cq.Workplane("XY", origin=d).circle(R).sweep(trunk)
    fan = (
        cq.Workplane("YZ", origin=o)
        .circle(R)
        .workplane(offset=11.5)
        .center(1, 0)
        .rect(6.4, 1.2)
        .loft()
    )
    parts = {"turn": first, "gather": throat, "bundle": body, "fan": fan}
    for name, s in parts.items():
        if not s.val().isValid() or len(s.solids().vals()) != 1:
            raise ValueError(name)
    if abs(body.val().Volume() - math.pi * R**2 * trunk.Length()) > 0.01:
        raise ValueError("bundle")
    length = strip.Length() + 8 + trunk.Length() + math.hypot(11.5, 1)
    return parts, trunk, length


def clip():
    solid = block(0, 0, 5.15, 12, 10, 10.3).edges("|Z").fillet(1.25)
    groove = cq.Workplane("XZ", origin=(0, 6, 10.3)).circle(2).extrude(12)
    return solid.cut(groove).cut(block(0, 0, 5.8, 14, 3.1, 2.2))


def anchors(bow):
    m = clip()
    return {
        "front_retainer": m.translate((-190.5, -22, 0.2)),
        "rear_retainer": m.translate((-190.5, 53, 0.2)),
        "bow_retainer": m.rotate((0, 0, 0), (0, 0, 1), 90).translate((-166, bow, 0.2)),
    }


def overlay(result):
    mech, boards, reserved = result
    obstacles = {
        n: p.val()
        for n, (p, *_) in mech.items()
        if not n.startswith(("tie_saddle_", "saddle_screw_"))
    }
    # Connector references are also used for plug keepouts. Preserve both.
    electronic = model.flat(boards)
    obstacles.update({"component_" + n: p.val() for n, p in electronic.items()})
    obstacles.update({n: p.val() for n, p in (usb.proposed() | reserved).items()})
    drill = cq.Workplane("XZ", origin=(HOLE[0], -35, HOLE[1])).circle(6.25).extrude(6)
    obstacles["apronL"] = obstacles["apronL"].cut(drill.val())
    for x, z in [(-190, 45), (-179, 39)]:
        obstacles["backL"] = obstacles["backL"].cut(
            cq.Workplane("XZ", origin=(x, 212, z)).circle(5).extrude(8).val()
        )
    for name, points in route.routes(boards):
        spine = route.wire(points)
        obstacles["encoder_" + name] = (
            cq.Workplane("XZ", origin=points[0]).circle(route.D / 2).sweep(spine).val()
        )
    expected = len(mech) - 4 + len(electronic) + len(reserved) + 5 + 4
    if len(obstacles) != expected:
        raise ValueError(
            ("Incomplete hardware or aliased names", len(obstacles), expected)
        )
    return obstacles


FASCIA = 208 + math.hypot(18, 2.3) + 20
TRIAL = 94
BOWS = (72, 82, TRIAL, 99)


def gap_to(probe, obj):
    # OCC can report a positive surface distance for a solid entirely within
    # a compound. Test its constituent volumes separately for containment.
    return min(probe.distance(piece) for piece in obj.Solids())


def measure(obstacles, bounds, bow):
    parts, trunk, length = loom(bow)
    clips = anchors(bow)
    fitted = obstacles | {k: p.val().Solids()[0] for k, p in clips.items()}
    bounds = bounds | {k: fitted[k].BoundingBox() for k in clips}
    probes = [(k, s.val().Solids()[0], 0) for k, s in parts.items() if k != "bundle"]
    probes.extend((f"run{i}", e, R) for i, e in enumerate(trunk.Edges()))
    gaps = {}
    for clip in clips:
        for n, obj in obstacles.items():
            if not route.nearby(bounds[clip], bounds[n], 0.1):
                continue
            if gap_to(fitted[clip], obj) < 0.1:
                raise ValueError(("retainer contact", clip, n, bow))
    for section, probe, deduction in probes:
        bb = probe.BoundingBox()
        for n, ob in fitted.items():
            if not route.nearby(bb, bounds[n], 12 + deduction):
                continue
            if (section, n) in (("turn", "panel_wires"), ("fan", "motion_J7")):
                if probe.distance(ob) > 1e-5 or probe.intersect(ob).Volume() > 1e-5:
                    raise ValueError(("connector discontinuity", n))
                continue
            gap = gap_to(probe, ob) - deduction
            gaps[n] = min(gaps.get(n, math.inf), gap)
            if gap < 1e-5:
                raise ValueError((section, n, gap, bow))
    lead = reduce(lambda a, b: a.union(b), parts.values())
    if (
        not lead.val().isValid()
        or len(lead.solids().vals()) != 1
        or abs(lead.val().Volume() - sum(p.val().Volume() for p in parts.values()))
        > 0.001
    ):
        raise ValueError("sweep joint")
    print(
        f"Y{bow}   {length:.2f} mm extension   {length + FASCIA:.2f} mm between plug allowances",
        flush=True,
    )
    for n in (
        "fasciaL",
        "high_saddle_0",
        "left_stand",
        "exit_coverL",
        "exit_rod",
        "encoder_exit",
        "x_motor",
        "sideL",
        "apronL",
        "service_lead",
    ):
        if n in gaps:
            print(n, round(gaps[n], 3), end=" / ")
    print(flush=True)
    return lead


def publish(obstacles, lead):
    group = cq.Assembly(name="FasciaRoute")
    group.add(lead, name="panel_lead", color=cq.Color("darkorange"))
    for n, p in anchors(TRIAL).items():
        group.add(p, name=n, color=cq.Color("slategray"))
    for k in ("apronL", "motion_J7", "panel_wires", "panel_plug"):
        group.add(
            obstacles[k], name=k, color=cq.Color("wheat" if k == "apronL" else "orange")
        )
    dest = HERE / "fascia.step"
    group.export(str(dest))
    solids = cq.importers.importStep(str(dest)).solids().vals()
    if len(solids) != 8 or not all(p.isValid() for p in solids):
        raise ValueError(("STEP readback", len(solids)))
    for name, p in [
        ("retainer", clip()),
        ("apronL", on_bed(cq.Workplane().add(obstacles["apronL"]), "front")),
    ]:
        mesh = HERE / (name + ".stl")
        cq.exporters.export(p, str(mesh), tolerance=0.02, angularTolerance=0.1)
        check_stl(mesh)
    print("8 STEP solids and two bed-oriented meshes checked", flush=True)


def main():
    for pose in ("draw", "registered", "handoff", "eject"):
        items = model.shelf.build(**model.integration.POSES[pose])
        if pose == "eject":
            del items["sheet"]
        obstacles = overlay(model.build(items))
        bounds = {n: ob.BoundingBox() for n, ob in obstacles.items()}
        print(
            pose,
            len(obstacles),
            "obstacles including 4 encoder leads and the USB option",
            flush=True,
        )
        for bow in BOWS:
            lead = measure(obstacles, bounds, bow)
            if pose == "draw" and bow == TRIAL:
                publish(obstacles, lead)


if __name__ == "__main__":
    main()
