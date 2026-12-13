"""MKS hand-feed assembly. The base and deck use the shelf cabinet datums."""

from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import cadquery as cq
import electrics as e
import motion
import release
import sweep
from motion import vertical
from rig import NIP, PAPER, SPRING, block, check

HERE = Path(__file__).resolve().parent
CHEEKS = [(x, y) for x in (-171, 171) for y in (-16, 23)]
STANDS = [(s * x, 39.5) for s in (-1, 1) for x in (154.5, 160.5)]
ANCHORS = [(s * 156, SPRING) for s in (-1, 1)]
HARDWARE = [
    "pivot",
    "pivot_lock",
    "pivot_bush",
    "axle",
    "axle_washer",
    "axle_lock",
    "top",
    "top_lock",
    "clevis",
    "screw",
    "seat",
    "lower_pin",
    "spring",
]


def seats(base):
    extra = {}
    for name, pattern, bore, head, core, size in [
        ("cheek", CHEEKS, 4.5, 8, 3.1, 25),
        ("stand", STANDS, 3.4, 5.8, 2.4, 20),
    ]:
        for i, (x, y) in enumerate(pattern):
            # Countersink opening matches this particular 90 degree head plus 0.2 mm.
            sink = cq.Solid.makeCone(
                head / 2 + 0.1, bore / 2, (head + 0.2 - bore) / 2, cq.Vector(x, y, -12)
            )
            base = base.cut(vertical(x, y, -13, 14, bore)).cut(sink)
            tip = cq.Solid.makeCone(
                head / 2, core / 2, (head - core) / 2, cq.Vector(x, y, -12)
            )
            extra[f"{name}_screw_{i}"] = (
                vertical(x, y, -12, size, core).union(tip),
                "grey",
                None,
            )
    for x, y in ANCHORS:
        base = base.cut(vertical(x, y, -13, 14, 4.5)).cut(vertical(x, y, -13, 5, 8.4))
    return extra | {"base": (e.drilled(base), "wood", None)}


@cache
def frame():
    result = motion.cabinet_frame()
    del result["insert"]
    for hand in ("left", "right"):
        for stock in ("axle", "head", "pivot", "pivot_spacer"):
            del result[hand + "_" + stock]
    result["riser_-30"] = (e.riser(), "wood", None)
    kit = release.release()
    # Hand kit uses bought bushes and inner-race washers. Pocket prints them.
    for name in ("pivot_bushL", "pivot_bushR", "axle_washerL", "axle_washerR"):
        part, shade, _ = kit[name]
        kit[name] = (part, shade, None)
    for group in (
        seats(result.pop("base")[0]),
        motion.gantry(),
        sweep.pack(sweep.installed()[0]),
        e.controller(),
        e.power_path(),
        e.mounting(),
        e.restraint(),
        e.riser_mounts(),
        {k + s: kit[k + s] for k in HARDWARE for s in "LR"},
    ):
        if set(group) & result.keys():
            raise ValueError(set(group) & result.keys())
        result.update(group)
    return result


def build(x=0, lift=4, rear=105):
    slide = sweep.pack(
        {k: p.translate((x, 0, 0)) for k, p in sweep.installed()[1].items()}
    )
    return (
        frame()
        | slide
        | motion.moving(x, lift, 10)
        | {
            "sheet": (
                block(0, rear - 105, NIP + PAPER / 2, 297, 210, PAPER),
                "cream",
                None,
            )
        }
    )


def export():
    neutral = build()
    check(neutral)
    print(len(neutral), "parts checked", flush=True)
    model = cq.Assembly(name="OpenPlotter")
    shades = {
        "wood": "#CEA778",
        "bone": "#E7DFCD",
        "ink": "#243743",
        "grey": "#A0ABAC",
        "mint": "#5AAA93",
        "blue": "#437581",
        "sun": "#FA7A36",
        "orange": "#FA7A36",
        "gold": "#D4A650",
        "slate": "#47535A",
        "cream": "#F8F6EB",
        "black": "#262A31",
        "smoke": "#46525A",
    }
    for name, (p, col, _) in neutral.items():
        rgb = bytes.fromhex(shades[col][1:])
        model.add(
            p,
            name=name,
            color=cq.Color(*(v / 255 for v in rgb), 0.42 if col == "smoke" else 1.0),
        )
    with (
        TemporaryDirectory() as tmp,
        ZipFile(HERE / "manual.zip", "w", compression=ZIP_DEFLATED) as target,
    ):
        for stem in ("base", "deck", "manual"):
            path = Path(tmp) / (stem + ".step")
            if stem == "manual":
                model.export(str(path))
            else:
                cq.exporters.export(neutral[stem][0], str(path))
            test = cq.importers.importStep(str(path))
            if len(test.solids().vals()) != (len(neutral) if stem == "manual" else 1):
                raise ValueError(stem)
            target.write(path, path.name)
    for x, lift, rear in [
        (sweep.LEFT, 0, 3),
        (sweep.RIGHT, 4, 198),
        (sweep.LEFT, 4, 198),
        (sweep.RIGHT, 0, 3),
    ]:
        check(build(x, lift, rear))
        print("checked", x, lift, rear, flush=True)


if __name__ == "__main__":
    export()
