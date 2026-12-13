"""FS90 wire trial. Global installed coordinates, moving parts at carriage X zero."""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "cad"), str(ROOT / "sim")]
import cadquery as cq
import pen_drive as d
from pen_lead import voltage
from rig import block

V = cq.Vector
BORE = (-193, -28)
TAIL = [
    (38, -29, 102),
    (45, -29, 102),
    (45, -46, 102),
    (-193, -46, 102),
    (*BORE, 102),
    (*BORE, 58),
    (-193, -33.05, 38),
    (-193, -33.05, 17),
    (-132, -33.05, 17),
    (-132, -33.05, 32.5),
    (-132, -14, 32.5),
    (-29.46, 40, 32.5),
    (-29.46, 56, 32.5),
    (-29.46, 56, 25.3),
]
PIG = [
    (44, -29, 140),
    (53, -29, 140),
    (53, -29, 111),
    (53, -14, 111),
    (23, -14, 111),
    (23, 2, 111),
    (23, 2, 120),
]


def factory(top):
    return [
        (10.25, 19.5, d.Z),
        (-25, 19.5, d.Z),
        (-25, 2, d.Z),
        (-25, 2, top),
        (23, 2, top),
        (23, 2, 147),
    ]


def box(a, b, c, e, f, g):
    return block((a + b) / 2, (c + e) / 2, (f + g) / 2, b - a, e - c, g - f)


def post(x, y, z0, z1, r):
    return cq.Workplane("XY", origin=(x, y, z0)).circle(r).extrude(z1 - z0)


def bored(lip):
    """Input and result in machine coordinates, Z drill before print reorientation."""
    return lip.cut(post(*BORE, 87, 101, 4))


def spine(points, r):
    v = [V(*p) for p in points]
    start = v[0]
    edges = []
    for a, b, c in zip(v, v[1:], v[2:]):
        u, w = (a - b).normalized(), (c - b).normalized()
        turn = math.acos(-u.dot(w)) / 2
        t = r * math.tan(turn)
        before = b + u * t
        if (start - before).dot(u) < 1e-5:
            raise ValueError(f"Bend won't fit before {b}")
        mid = b + (u + w).normalized() * (r / math.cos(turn) - r)
        end = b + w * t
        edges.extend(
            [
                cq.Edge.makeLine(start, before),
                cq.Edge.makeThreePointArc(before, mid, end),
            ]
        )
        start = end
    if (v[-1] - start).dot(w) < 1e-5:
        raise ValueError("No end tangent")
    edges.append(cq.Edge.makeLine(start, v[-1]))
    path = cq.Wire.assembleEdges(edges)
    if not path.isValid():
        raise ValueError("Invalid spine")
    return path


def wire(points, r, od):
    path = spine(points, r)
    along = V(*points[1]) - V(*points[0])
    part = (
        cq.Workplane(cq.Plane(origin=points[0], normal=along))
        .circle(od / 2)
        .sweep(path)
    )
    if abs(part.val().Volume() - math.pi * (od / 2) ** 2 * path.Length()) > 0.01:
        raise ValueError("Sweep volume")
    return part


def clamp(moves):
    x, z = (d.END, d.HIGH) if moves else (d.FIX, d.LOW)
    if moves:
        support = (
            box(x, x + 11, -36, -22, 141, 145.5)
            .union(box(35, 42.75, -32, 5, 142.5, 146.5))
            .union(box(38.25, 42.75, -1, 5, 79.5, 146.5))
        )
        support = support.union(
            cq.Workplane("YZ", origin=(38.65, 0, 0))
            .polyline([(4, 79.5), (21, 79.5), (21, 82.5), (5, 93.5), (4, 93.5)])
            .close()
            .extrude(4.1)
        )
        cap = box(x, x + 11, -36, -22, 136.5, 141).cut(
            box(x - 1, x + 12, -31.8, -26.2, 139, 142)
        )
    else:

        def base(y):
            return 112 + (y - 110) * math.tan(math.radians(7)) + 0.15

        support = box(x, x + 11, -36, -22, 97, 101).union(
            cq.Workplane("YZ", origin=(x, 0, 0))
            .polyline(
                [(-33.5, base(-33.5)), (-24.5, base(-24.5)), (-24.5, 98), (-33.5, 98)]
            )
            .close()
            .extrude(11)
        )
        cap = box(x, x + 11, -36, -22, 101, 105.5).cut(
            box(x - 1, x + 12, -31.8, -26.2, 100, 103)
        )
    pieces = {}
    for i, y in enumerate((-33.75, -24.25)):
        cx = x + 5.5
        support = support.cut(post(cx, y, z - 5, z + 5, 0.825))
        cap = cap.cut(post(cx, y, z - 6, z + 6, 1.15))
        a, b = (136.5, 144.5) if moves else (97.5, 105.5)
        head = (a - 1.6, a) if moves else (b, b + 1.6)
        pieces[f"screw_{i}"] = post(cx, y, a, b, 0.8).union(post(cx, y, *head, 1.9))
    pieces["support"] = support
    pieces["cap"] = cap
    pieces["land"] = box(x, x + 11, -31.6, -26.4, z - 1, z + 1)
    pieces["transition"] = (
        cq.Workplane("YZ", origin=(x + 11, -29, z))
        .rect(5.2, 2)
        .workplane(offset=6 if moves else 7)
        .circle(1.9)
        .loft()
    )
    return pieces


def rack():
    plate = (
        box(-31, 42.75, 5, 7.5, 104, 111)
        .union(box(-31, 42.75, 5, 7.5, 139, 146))
        .union(box(-31, -19, 5, 7.5, 104, 146))
        .union(box(13, 33, 5, 7.5, 104, 146))
    )
    parts = {}
    for i, (x, w, z, y) in enumerate(
        [(-25, 4, 107, 0), (-25, 4, 142, 0), (23, 7, 126, -0.8), (23, 7, 141, -0.8)]
    ):
        for s in (-1, 1):
            plate = plate.cut(block(x + w * s, 6, z, 2.4, 6, 3))
        loop = box(x - w - 0.45, x + w + 0.45, y - 0.7, 8.1, z - 0.8, z + 0.8).cut(
            box(x - w + 0.45, x + w - 0.45, y - 0.2, 7.5, z - 1, z + 1)
        )
        parts[f"lace_{i}"] = loop
    parts["rack"] = plate
    return parts


def outrigger():
    arm = box(38.25, 42.75, -18.5, -1, 104, 109.1)
    # Turn a flat lace up behind the cable without drilling into the mast.
    return arm.cut(box(39.25, 41.75, -19, -8, 105.5, 107.5)).cut(
        box(39.25, 41.75, -10.5, -8, 105.5, 110)
    )


def moving(top=165.5):
    return (
        clamp(True)
        | rack()
        | {"tab": outrigger()}
        | {
            "pigtail": wire(PIG, 7, 3.8),
            "stock": wire(factory(top), 7, 4.4),
            "plug": box(18.25, 27.75, -0.8, 4.8, 120, 147),
        }
    )


def lower():
    # Lay the strands side by side between the panel and the clevis.
    parts = {
        "tail": wire(TAIL[:8] + [(-181, -33.05, 17)], 6, 3.8),
        "lead": wire([(-140, -33.05, 17)] + TAIL[8:-2] + [(-29.46, 44, 32.5)], 6, 3.8),
    }
    # Spread the three wires onto 2.54 mm centres before the final turn.
    parts["socket_fan"] = (
        cq.Workplane("XZ", origin=(-29.46, 44, 32.5))
        .circle(1.9)
        .workplane(offset=-5)
        .rect(6.8, 1.8)
        .loft()
    )
    elbow = (-29.46, 49, 32.5)
    parts["socket_elbow"] = (
        cq.Workplane("XZ", origin=elbow)
        .rect(6.8, 1.8)
        .sweep(spine([elbow] + TAIL[-2:], 6))
    )
    parts["fan"] = (
        cq.Workplane("YZ", origin=(-181, -33.05, 17))
        .circle(1.9)
        .workplane(offset=9)
        .center(-0.7, 0)
        .rect(1.8, 5.2)
        .loft()
    )
    parts["flat"] = box(-172, -149, -34.65, -32.85, 14.4, 19.6)
    parts["gather"] = (
        cq.Workplane("YZ", origin=(-149, -33.75, 17))
        .rect(1.8, 5.2)
        .workplane(offset=9)
        .center(0.7, 0)
        .circle(1.9)
        .loft()
    )
    parts["pad"] = box(-171, -150, -35.8, -34.65, 12, 22)
    return parts


def bridge():
    angle = math.degrees(math.atan2(54, 102.54))
    part = (
        w_holder(0, 0, 0, -19.4)
        .rotate((0, 0, 0), (1, 0, 0), 180)
        .rotate((0, 0, 0), (0, 0, 1), angle)
    )
    return part.translate((-80.73, 13, 32.5))


def holder(x):
    return w_holder(x, -46, 102, 94.2)


def w_holder(x, y, z, floor):
    body = box(x - 5, x + 5, y - 4.5, y + 4.5, floor, z + 1)
    body = body.cut(box(x - 6, x + 6, y - 2.05, y + 2.05, z - 1.9, z + 2))
    return body.cut(box(x - 1.5, x + 1.5, y - 6, y + 6, z - 5.4, z - 3.4))


def fixed():
    j8 = box(-33.56, -25.36, 54.35, 57.65, 11.2, 25.3)
    for x in (-32, -29.46, -26.92):
        j8 = j8.cut(block(x, 56, 14.5, 1.6, 1.6, 7.5))
    return (
        clamp(False)
        | lower()
        | {"bridge": bridge()}
        | {f"holder_{i}": holder(x) for i, x in enumerate((-163, -81, 14))}
        | {"railL": d.guide(-161, -2.1), "railR": d.guide(-1.9, 20), "socket": j8}
    )


def report(top=165.5):
    lengths = {
        "stock": spine(factory(top), 7).Length(),
        "pigtail": spine(PIG, 7).Length() + 17,
        "flex": d.length(0),
        "tail": spine(TAIL, 6).Length() + 18 + 2 * (math.hypot(0.7, 9) - 9),
    }
    total = sum(lengths.values()) / 1000
    return lengths, total, voltage(total, 0.8)


def supply(
    factory_m=0.20,
    extension_m=1,
    factory_resistance=0.15,
    extension_resistance=0.095,
    contact=0.08,
    current=0.8,
    source=5.1,
):
    # Resistance per metre of one conductor. Contact allowance for the complete loop.
    if min(factory_m, extension_m, factory_resistance, extension_resistance) < 0:
        raise ValueError("Negative lead input")
    r = factory_m * factory_resistance + extension_m * extension_resistance
    return voltage(1, current, ohm_per_m=r, contacts=contact, supply=source)


if __name__ == "__main__":
    print(report())
    print(supply(), supply(source=5), supply(current=1))
