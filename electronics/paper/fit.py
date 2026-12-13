"""Static envelope and optical threshold checks, run with CadQuery and SciPy."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / d) for d in ("cad", "sim", "host")]
import cadquery as cq
import integration
import shelf
from case import on_bed
from rig import block
from verify import check_stl

# 0.8 substrate + 1.55 parts including solder, axis-aligned worst case.
# Each coordinate denotes the box centre, dimensions follow in X/Y/Z order.
SITES = {
    "left": (-120, 19.5, 50.675, 14, 27, 2.35),
    "right": (120, 19.5, 50.675, 14, 27, 2.35),
    "relay": (0, 171.5, 50.675, 14, 27, 2.35),
    "caliper_rx": (49.5, 181, 50.675, 27, 14, 2.35),
    "caliper_tx": (46, 181, 73.5, 20, 14, 2.35),
    "pad": (40.5, 236.5, 106, 27, 2.35, 14),
    "exit": (35, -64.5, 56.275, 14, 27, 2.35),
    "stock_rx": (-126.5, 255, 306, 27, 2.35, 14),
    "stock_tx": (-130, 231, 306, 20, 2.35, 14),
}


def distances(a, b):
    return max(
        max(
            getattr(a, d + "min") - getattr(b, d + "max"),
            getattr(b, d + "min") - getattr(a, d + "max"),
        )
        for d in "xyz"
    )


def screen(items):
    boxes = {n: (wp.val(), wp.val().BoundingBox()) for n, (wp, *_) in items.items()}
    probes = {k: block(*v).val() for k, v in SITES.items()}
    boxes.update({k: (p, p.BoundingBox()) for k, p in probes.items()})
    for n, p in probes.items():
        bb = p.BoundingBox()
        gap, name = min(
            (p.distance(ob), k)
            for k, (ob, b) in boxes.items()
            if k != n and distances(bb, b) < 25
        )
        print(f"{n:12} {gap:.3f} mm to {name}")
        if gap < 0.20:
            raise ValueError(f"{n} placement too tight")


def thresholds():
    v = 3.3
    ref = v / 3
    for high in (True, False):
        source = v if high else 0
        fb = 470e3 + (10e3 if high else 0)
        reflect = (v / 2 - ref) / 5000 + (source - ref) / fb
        rx_ref = (v / 20000 + source / fb) / (1 / 20000 + 1 / 10000 + 1 / fb)
        beam = (v / 2 - rx_ref) / 500000
        print(
            f"From {'high' if high else 'low'} output, reflective {reflect * 1e6:.2f} uA / beam {beam * 1e6:.2f} uA"
        )
    current = (v - 1.2) / 150
    print(
        f"Nominal RX current at 125 mm, proportional estimate {450 * 6 * (current / 0.1) / 12.5**2:.2f} uA"
    )


DEST = Path(__file__).resolve().parent / "mount"


def box(a, b, c, d, e, f):
    return block((a + b) / 2, (c + d) / 2, (e + f) / 2, b - a, d - c, f - e)


def sled():
    # Board extends from -4 to +23 along Y. Leave 6 at rear for wire pads.
    p = box(-9.25, 9.25, -4, 17, 47.7, 49.3)
    for k in (-1, 1):
        p = p.union(block(k * 8.25, 6.5, 50.6, 2, 21, 2.6))
    return p


def brackets():
    deck = sled()
    clip = box(-155, -124, 227.625, 229.625, 301, 311)
    clip = clip.union(box(-155, -117, 256.375, 258.375, 301, 311))
    clip = clip.union(box(-155, -152, 227.625, 258.375, 301, 311))
    clip = clip.union(box(-148, -121, 256.375, 258.375, 280, 302))
    clip = clip.union(box(-148, -121, 251.2, 256.375, 280, 293))
    pad = box(30, 44, 234.325, 235.125, 101, 125)
    pad = pad.union(box(30, 44, 235.125, 237.8, 116, 133))
    pad = pad.union(box(30, 44, 232.125, 235.125, 114, 133))
    tx = box(38, 50, 178, 205.8, 74.875, 77.875)
    tx = tx.union(box(38, 50, 202.8, 205.8, 69, 84))
    ex = box(30, 40, -72, -67, 57.65, 90.8)
    ex = ex.union(box(30, 40, -76, -66, 87.8, 90.8))
    return {
        "left_sled": (deck.translate((-120, 10, 0)), None),
        "right_sled": (deck.translate((120, 10, 0)), None),
        "relay_sled": (deck.translate((0, 162, 0)), None),
        "caliper_sled": (
            deck.rotate((0, 0, 0), (0, 0, 1), -90).translate((40, 181, 0)),
            None,
        ),
        "stock_clip": (clip, None),
        "pad_arm": (pad, "side"),
        "caliper_arm": (tx, "side"),
        "exit_arm": (ex, "side"),
    }


def windows(deck):
    for x, y, w, h in [
        (-120, 10, 8, 4),
        (120, 10, 8, 4),
        (0, 162, 8, 4),
        (40, 181, 4, 4),
    ]:
        deck = deck.cut(block(x, y, 53, w, h, 4))
    return deck


def pocket():
    # Rear TX launches toward -Y. Front RX faces +Y. Centre the optical faces at -166.
    from math import atan, cos, degrees

    out = {}
    for side, w, slope, rim, sign in (
        ("tx", 20, 20 / 284, -51, -1),
        ("rx", 27, -102 / 284, -202, 1),
    ):
        angle = -atan(slope)
        face = rim - 60 * slope + sign * 1.85 / cos(angle)
        board = block(w / 2 - 4, -sign * 0.475, 0, w, 2.35, 14)
        out["drop_" + side] = board.rotate(
            (0, 0, 0), (1, 0, 0), degrees(angle)
        ).translate((0, face, -166))
    return out


def paths():
    # Central transmission bundle and conservative paired reflection sight windows.
    return {
        "stock": box(-136.5, -135.5, 232.2, 253.8, 305.5, 306.5),
        "left": box(-123, -117, 9, 11, 51.9, 54.3),
        "right": box(117, 123, 9, 11, 51.9, 54.3),
        "relay": box(-3, 3, 161, 163, 51.9, 54.3),
        "pad": box(28, 34, 237.7, 240, 103, 109),
        "exit": box(32, 38, -55.75, -54.25, 54.4, 55.05),
        "caliper": box(39, 41, 180, 182, 51.9, 72.3),
        "drop": box(-0.5, 0.5, -177, -58, -166.5, -165.5),
    }


def inspect(items):
    mounts = brackets()
    added = (
        {k: block(*v) for k, v in SITES.items()}
        | pocket()
        | {k: p for k, (p, _) in mounts.items()}
    )
    deck = windows(items["deck"][0])
    fixed = {
        k: wp
        for k, (wp, *_) in items.items()
        if k not in ("sheet", "stock", "copies", "deck")
    }
    fixed["deck"] = deck
    obstacles = {k: (wp.val(), wp.val().BoundingBox()) for k, wp in fixed.items()}
    for k, p in (added | {"light_" + n: m for n, m in paths().items()}).items():
        bb = p.val().BoundingBox()
        for name, (ob, b) in obstacles.items():
            if distances(bb, b) > 1e-5:
                continue
            if p.val().intersect(ob).Volume() > 1e-5:
                raise ValueError(f"{k} intersects {name}")
        obstacles[k] = (p.val(), bb)
        if not k.startswith("light"):
            for name in ("sheet", "stock", "copies"):
                if (
                    name in items
                    and distances(bb, items[name][0].val().BoundingBox()) < 0
                ) and p.val().intersect(items[name][0].val()).Volume() > 1e-5:
                    raise ValueError(f"{k} hits {name}")
    return added | {"deck": deck}


def export(added):
    DEST.mkdir(exist_ok=True)
    assembly = cq.Assembly(name="Optics")
    for name, p in added.items():
        if len(p.solids().vals()) != 1 or not p.val().isValid():
            raise ValueError(name)
        colour = "teal" if name in SITES or name.startswith("drop_") else "lightgray"
        assembly.add(p, name=name, color=cq.Color(colour))
    path = DEST / "optics.step"
    assembly.export(str(path))
    shapes = cq.importers.importStep(str(path)).solids().vals()
    assert len(shapes) == len(added) and all(s.isValid() for s in shapes)
    for k, (p, bed) in brackets().items():
        if k.endswith("sled") and k != "left_sled":
            continue
        path = DEST / ("sled.stl" if k == "left_sled" else k + ".stl")
        if k == "stock_clip":
            p = p.rotate((0, 0, 0), (1, 0, 0), 180)
        cq.exporters.export(on_bed(p, bed), str(path))
        check_stl(path)
    print("STEP and five printable meshes checked")


if __name__ == "__main__":
    thresholds()
    for pose in ("handoff", "eject", "draw"):
        print(pose)
        machine = shelf.build(**integration.POSES[pose])
        if pose == "eject":
            machine.pop("sheet")
        screen(machine)
        installed = inspect(machine)
        if pose == "handoff":
            export(installed)
