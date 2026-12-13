"""Optional nested D drive for the removable magazine. Dimensions in mm."""

import json
from math import pi

import cadquery as cq
import feeder as f
from batch import assembled
from rig import OUT, block, check, round_x, tube
from verify import check_stl

DEST = OUT / "auxiliary"
FACE = 3.8
# Prototype 26 long N20 body with nominal 10 mm projection.
LUG = 9.25
HOLE = 3.3
SMALL = 158
LONG = 167


def d_shape(start, end, clear=0):
    rod = round_x((start + end) / 2, 0, 0, end - start, 3 + 2 * clear)
    return rod.cut(block((start + end) / 2, 0, 3.1 + clear, end - start + 2, 5, 4))


def insert(clear=0.07):
    sleeve = round_x(-5.5, 0, 0, 11, 5.85).union(round_x(0.4, 0, 0, 0.8, 9))
    return sleeve.cut(d_shape(-12, 2, clear))


def cradle(slot=False):
    # Open top. Two slots take narrow ties around the gearbox and motor.
    item = block(-0.1, 0, 0, 4.8, 24, 17.8).cut(round_x(0, 0, 0, 8, 10.2))
    for s in (-1, 1):
        window = (
            cq.Workplane("YZ", origin=(-4, s * LUG, 0))
            .slot2D(HOLE + (3.6 if slot else 0.01), HOLE, 90)
            .extrude(8)
        )
        item = item.cut(window)
    bottom = block(15.5, 0, -7.1, 29, 16, 3.6)
    for s in (-1, 1):
        wall = block(18, s * 7.1, -2, 24, 1.8, 9)
        bottom = bottom.union(wall)
    for u in (9, 24):
        bottom = bottom.cut(block(u, 0, -7.1, 3.3, 18, 1.4))
    return item.union(bottom)


def motor():
    body = block(FACE + 13, 0, 0, 26, 12, 10).edges("|X").fillet(0.4)
    body = body.union(round_x(FACE - 0.65, 0, 0, 1.3, 5))
    body = body.union(round_x(FACE - 1.5, 0, 0, 3, 3)).union(
        d_shape(FACE - 10, FACE - 3)
    )
    # Narrow pins at the rear, side-exit wires still need bend allowance.
    for s in (-1, 1):
        body = body.union(block(FACE + 27.5, s * 4, 0, 3, 1, 2))
    return body


def locations(lift):
    return {
        "pick": (SMALL, f.ROLL_Y, f.PICK_Z),
        "separate": (SMALL, f.ROLL_Y, f.PAD_Z),
        "relay": (LONG, f.TRANSFER_Y, f.TRANSFER_DOWN + lift),
    }


def drives(lift=3.2):
    result = {}
    for key, xyz in locations(lift).items():
        x, y, z = xyz
        slot = key == "relay"
        for name, wp, col in [
            ("motor", motor(), "grey"),
            ("insert", insert(), "sun"),
            ("cradle", cradle(slot), "ink"),
        ]:
            result[key + "_" + name] = (wp.translate(xyz), col, None)
        result[key + "_axle"] = (tube(0, y, z, x * 2, 8, 6), "grey", None)
        for s in (-1, 1):
            # Exclude thread pitch. M3 pilot at 2.5, head envelope 5.5.
            yp = y + s * LUG
            zp = z if not slot else f.TRANSFER_DOWN + 1.6
            engagement = 3 if not slot else 5
            end = x - 2.5 - engagement
            shoulder = x + 2.5
            screw = round_x((end + shoulder) / 2, yp, zp, shoulder - end, 2.45).union(
                round_x(shoulder + 1.5, yp, zp, 3, 5.5)
            )
            result[f"{key}_stud_{s}"] = (screw, "grey", None)
    return result


def modify(items):
    for key, (x, y, z) in locations(1.6).items():
        name = "transferR" if key == "relay" else "magazineR"
        wp, color, bed = items[name]
        for sign in (-1, 1):
            wp = wp.cut(round_x(x - 5.5, y + sign * LUG, z, 9, 2.5))
        items[name] = (wp, color, bed)
        for suffix in ("drive", "axle"):
            del items[key + "_" + suffix]
    return items


def check_fit():
    items = modify(assembled())
    output = {}
    for h in (0, 1.6, 3.2):
        parts = drives(h)
        complete = {**items, **parts}
        for name in ("relay_tyreL", "relay_tyreR"):
            tyre, col, bed = items[name]
            complete[name] = (tyre.translate((0, 0, h - 3.2)), col, bed)
        if not h:
            del complete["stock"]
            complete["paper"] = (f.feed_path(), "paper", None)
        check(complete)
        output[h] = min(
            parts["relay_motor"][0].val().distance(items["sideR"][0].val()),
            parts["pick_motor"][0].val().distance(items["feed_coverR"][0].val()),
        )
        print("Lift", h, "side gap", output[h], flush=True)
    return output


def bending(span, track, load, E=69000.0, diameter=8.0, bore=6.0):
    # Equal transverse forces, two bearings, mm and N. Evaluate at contact.
    a = span / 2 - track
    I = pi * (diameter**4 - bore**4) / 64
    point = load / 2
    delta = point * a * a * (3 * span - 4 * a) / (6 * E * I)
    mid = point * a * (3 * span**2 - 4 * a * a) / (24 * E * I)
    return {"roller_mm": delta, "centre_mm": mid, "I_mm4": I}


def dynamics():
    cases = {}
    for key, span, n in [("pick", 306, 0.45), ("separate", 306, 2), ("relay", 317, 2)]:
        cases[key] = {
            "load_n": n,
            "tube": bending(span, 80, n),
            "steel": bending(span, 80, n, 200000.0, 8, 0),
        }
    return cases


def export():
    gaps = check_fit()
    DEST.mkdir(parents=True, exist_ok=True)
    parts = modify(f.feeder())
    parts.update(drives())
    model = cq.Assembly(name="FeedDrives")
    for key, (wp, _, _) in parts.items():
        model.add(wp, name=key)
    path = DEST / "magazine.step"
    model.export(str(path))
    read = cq.importers.importStep(str(path)).solids().vals()
    if len(read) != len(parts) or not all(s.isValid() for s in read):
        raise ValueError("STEP readback")
    for name, wp in [
        ("fixed", cradle()),
        ("slotted", cradle(True)),
        ("insert", insert()),
        ("magazineR", parts["magazineR"][0]),
        ("transferR", parts["transferR"][0]),
    ]:
        if name == "insert":
            wp = wp.rotate((0, 0, 0), (0, 1, 0), 90)
        if name == "magazineR":
            wp = wp.rotate((0, 0, 0), (0, 1, 0), -90)
        bb = wp.val().BoundingBox()
        file = DEST / f"{name}.stl"
        cq.exporters.export(
            wp.translate((-bb.xmin, -bb.ymin, -bb.zmin)), str(file), tolerance=0.015
        )
        check_stl(file)
    (DEST / "checks.json").write_text(
        json.dumps({"gaps": gaps, "shaft": dynamics()}, indent=2) + "\n"
    )
    print(len(read), "solids", flush=True)


if __name__ == "__main__":
    export()
