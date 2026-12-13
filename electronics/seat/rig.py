"""Isolated pocket test stand, millimetres. Run with the repository CAD environment."""

import itertools
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
RIM = 375
FLOOR = RIM - 288
WIDTH = 340
DEPTH = 190
COLOURS = {
    "fixed": "#354957",
    "cell": "#97aebb",
    "shoe": "#b9c6ca",
    "moving": "#c6a47a",
    "stop": "#d17a37",
    "rod": "#4b6678",
    "fabric": "#267f73",
    "beam": "#f4c35a",
}


def box(x, y, z, w, l, h):
    return cq.Workplane("XY").box(w, l, h).translate((x, y, z))


def zrod(x, y, start, end, diameter):
    return (
        cq.Workplane("XY", origin=(x, y, start))
        .circle(diameter / 2)
        .extrude(end - start)
    )


def xrod(x, y, width, diameter):
    return cq.Workplane("YZ", origin=(x, y, RIM)).circle(diameter / 2).extrude(width)


def build():
    # Origin on fixed base top, underneath the loaded end of the cell.
    parts = {}

    def add(name, material, shape):
        parts[name] = (material, shape)

    fixed = box(0, 0, -9, 440, 300, 18)
    moving = box(0, 0, 50.5, WIDTH, DEPTH, 9)
    cell = box(0, 53, 23, 30, 130, 22)
    for sign in (-1, 1):
        add(f"runner_{sign}", "fixed", box(sign * 180, 0, -24, 30, 300, 12))
        add(f"cleat_{sign}", "moving", box(sign * 156.5, 0, 62.5, 15, 190, 15))
        side = box(sign * 167, 0, 225, 6, 190, 340)
        for y in (-75.5, 75.5):
            side = side.cut(xrod(-180, y, 360, 4.4))
            if sign == 1:
                add(f"rod_{y}", "rod", xrod(-174, y, 348, 4))
            outer = 170.5 if sign == 1 else -172.5
            add(
                f"retainer_{sign}_{y}",
                "rod",
                xrod(outer, y, 2, 10).cut(xrod(outer - 1, y, 4, 4)),
            )
        add(f"cheek_{sign}", "moving", side)

    for name, y, z, material in [("top", 0, 43, "moving"), ("bottom", 106, 3, "fixed")]:
        plate = box(0, y, z, 80, 50, 6)
        pad = box(0, y, 37 if y == 0 else 9, 30, 24, 6)
        for x in (-7.5, 7.5):
            clearance = zrod(x, y, -20, 60, 6.6)
            plate = plate.cut(clearance)
            pad = pad.cut(clearance)
            cell = cell.cut(zrod(x, y, 0, 40, 6))
            if y == 0:
                moving = moving.cut(zrod(x, y, 40, 60, 14))
            else:
                fixed = fixed.cut(zrod(x, y, -20, 10, 14))
        for x, dy in itertools.product((-30, 30), (-16, 16)):
            hole = zrod(x, y + dy, -20, 60, 4.5)
            plate = plate.cut(hole)
            if y == 0:
                moving = moving.cut(hole)
            else:
                fixed = fixed.cut(hole)
        add(name + "_plate", "shoe", plate)
        add(name + "_pad", "shoe", pad)
    add("L6D_envelope", "cell", cell)
    for x, y in itertools.product((-130, 130), (-70, 70)):
        fixed = fixed.cut(zrod(x, y, -20, 5, 6.6))
        moving = moving.cut(zrod(x, y, 40, 60, 14))
        stem = zrod(x, y, -27, 66, 6)
        for z in (42, 58):
            stem = stem.union(zrod(x, y, z, z + 2, 24))
        add(f"catch_{x}_{y}", "stop", stem)
    add("table", "moving", moving)
    add("base", "fixed", fixed)

    # Fabric wall centre surfaces, shown slightly thickened. Rod loops omitted.
    cross = [(-75.5, 371), (26.5, FLOOR), (55.5, FLOOR), (75.5, 371)]
    inner = [(74.5, 371), (54.5, FLOOR + 1), (27.5, FLOOR + 1), (-74.5, 371)]

    def panel(x, w, profile):
        return cq.Workplane("YZ", origin=(x, 0, 0)).polyline(profile).close().extrude(w)

    add("sling", "fabric", panel(-158, 316, cross + inner))
    for x in (-159, 158):
        add(f"end_{x}", "fabric", panel(x, 1, cross))
    for x in (-135, 0, 135):
        axis = cq.Workplane("XZ", origin=(x, 70, RIM - 64)).circle(0.7).extrude(121)
        add(f"optical_axis_{x}", "beam", axis)
    return parts


def check(parts):
    for name, (_, s) in parts.items():
        if not s.val().isValid():
            raise ValueError(name)
    # Detect collisions in the rigid envelope. Beam axes are illustrative.
    rigid = {n: s.val() for n, (kind, s) in parts.items() if kind != "beam"}
    tested = 0
    for (a, s), (b, t) in itertools.combinations(rigid.items(), 2):
        if s.distance(t) < 1e-5 and s.intersect(t).Volume() > 1e-5:
            raise ValueError(f"{a} crosses {b}")
        tested += 1
    for name, minimum in [("sling", 31.9), ("catch_130_70", 1.99)]:
        if rigid["table"].distance(rigid[name]) < minimum:
            raise ValueError(name)
    if not (WIDTH <= 350 and DEPTH <= 250 and FLOOR - 55 >= 30):
        raise ValueError("platform geometry")
    print(f"{tested} solid pairs checked. No positive overlap.")
    print("Ø4 rod span between cheek centres 334 mm. 32 mm nominal floor gap.")


if __name__ == "__main__":
    parts = build()
    check(parts)
    stand = cq.Assembly(name="seat_trial")
    for name, (material, shape) in parts.items():
        col = COLOURS[material]
        rgb = [int(col[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        stand.add(shape, name=name, color=cq.Color(*rgb))
    stand.export(str(HERE / "stand.step"))
