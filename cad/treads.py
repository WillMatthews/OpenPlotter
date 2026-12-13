"""Low-cost continuous ring treads. Lengths in mm. Geometry assumes no groove slip."""

import json
from math import acos, cos, pi, sin, sqrt

import cadquery as cq
from rig import OUT, check, round_x, tube
from scipy.optimize import brentq
from verify import check_stl

DEST = OUT / "treads"
FILLET = 2.0
BORE = 8.15


def fit(flat=7.6, fillet=FILLET, id_mm=15.0, section=2.0):
    def profile(d):
        r = 10 - d
        y = flat - d - fillet
        a = acos(y / (r - fillet))
        z = sqrt((r - fillet) ** 2 - y * y)
        # Ring centreline follows an outward parallel of the groove root.
        length = 2 * (z + fillet * a + r * (pi - a)) + pi * d
        return {
            "section_mm": d,
            "core_mm": r,
            "y": y,
            "z": z,
            "angle": a,
            "fillet": fillet,
            "centreline_mm": length,
            "stretch": length / (pi * (id_mm + section)) - 1,
            "full_radius_feed_mm": 20 * (pi - a),
        }

    def error(d):
        p = profile(d)
        return (1 + p["stretch"]) * d * d - section * section

    d = brentq(error, 1.0, 2.5)
    return profile(d)


def loop(p, x, offset):
    y, z, a = p["y"], p["z"], p["angle"]
    corner = p["fillet"] + offset
    radius = p["core_mm"] + offset
    return (
        cq.Workplane("YZ", origin=(x, 0, 0))
        .moveTo(y + corner, -z)
        .lineTo(y + corner, z)
        .threePointArc(
            (y + corner * cos(a / 2), z + corner * sin(a / 2)),
            (radius * cos(a), radius * sin(a)),
        )
        .threePointArc((-radius, 0), (radius * cos(a), -radius * sin(a)))
        .threePointArc(
            (y + corner * cos(a / 2), -z - corner * sin(a / 2)), (y + corner, -z)
        )
        .close()
    )


def hub(pickup=True, diam=20, count=5, width=20, bore=BORE):
    def solid(x, length, offset):
        if not pickup:
            return round_x(x, 0, 0, length, diam - 4 + offset * 2)
        return loop(fit(), x - length / 2, offset).extrude(length)

    item = solid(0, width, 0)
    pitch = width / count
    for j in range(count + 1):
        # Clear groove width 2.3. Use a full land between rings and a half at each end.
        land = pitch - 2.3
        if land < 0.8:
            raise ValueError("narrow groove lands")
        x = -width / 2 + j * pitch
        if j in (0, count):
            land /= 2
            x += (1 if j == 0 else -1) * land / 2
        item = item.union(solid(x, land, 0.65))
    return item.cut(round_x(0, 0, 0, width + 2, bore))


def ring(pickup=True, diam=20):
    if not pickup:
        return cq.Workplane("XY").newObject(
            [cq.Solid.makeTorus(diam / 2 - 1, 1, (0, 0, 0), (1, 0, 0))]
        )
    p = fit()
    radius = p["section_mm"] / 2
    start = (0, p["y"] + p["fillet"] + radius, -p["z"])
    return cq.Workplane("XY", origin=start).circle(radius).sweep(loop(p, 0, radius))


def wheel(pickup=True, diam=20, count=5, width=20):
    pieces = {"hub": (hub(pickup, diam, count, width), "grey", True)}
    section = ring(pickup, diam)
    for j in range(count):
        x = (j + 0.5) * width / count - width / 2
        pieces[f"ring{j}"] = (section.translate((x, 0, 0)), "black", False)
    return pieces


def export():
    DEST.mkdir(parents=True, exist_ok=True)
    report = fit()
    print(report, flush=True)
    model = cq.Assembly(name="Tyres")
    for i, (name, args) in enumerate(
        [("picker", ()), ("round", (False,)), ("exit", (False, 16, 3, 10))]
    ):
        pieces = wheel(*args)
        check({**pieces, "shaft": (tube(0, 0, 0, 22, 8, 6), "grey", False)})
        for n, (wp, _, printed) in pieces.items():
            model.add(wp.translate((0, 0, i * 25)), name=name + "_" + n)
            if printed:
                obj = wp.rotate((0, 0, 0), (0, 1, 0), 90)
                b = obj.val().BoundingBox()
                path = DEST / f"{name}.stl"
                cq.exporters.export(
                    obj.translate((-b.xmin, -b.ymin, -b.zmin)),
                    str(path),
                    tolerance=0.012,
                )
                check_stl(path)
        print(name, flush=True)
    target = DEST / "tyres.step"
    model.export(str(target))
    result = cq.importers.importStep(str(target)).solids().vals()
    if len(result) != 16 or not all(s.isValid() for s in result):
        raise ValueError("STEP readback")
    (DEST / "fit.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    export()
