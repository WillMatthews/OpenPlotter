"""Integrate the two removable modules, carriage, case and registered sheet."""

import cadquery as cq
from case import cabinet_frame, on_bed
from feeder import feeder
from motion import gantry, moving
from rig import OUT, block, check
from tray import FLOOR_Z, tray
from verify import check_stl

MESH = OUT.parent / "mesh" / "batch"


def covers():
    result = {}
    # Split at X zero and adhesive-join the halves before fitting.
    hood = block(99.5, 213, 130, 198.6, 4, 88)
    hood = hood.union(block(99.5, 221, 173, 198.6, 18, 3))
    hood = hood.union(block(197.3, 232, 129, 3, 40, 91))
    hood = hood.cut(block(153, 220, 115, 7, 28, 112))
    # Keep the rear pressure plate accessible.
    guard = block(102, -61, 92.5, 203.6, 42, 3)
    guard = guard.union(block(202, -61, 76.5, 3, 42, 35))
    for name, part, color in [
        ("feed_cover", hood, "bone"),
        ("exit_cover", guard, "ink"),
    ]:
        for side in ("L", "R"):
            result[name + side] = (
                part if side == "R" else part.mirror("YZ"),
                color,
                "front",
            )
    return result


def assembled():
    items = cabinet_frame()
    del items["insert"]
    # Move the existing removable fascia as a unit in front of the exit rollers.
    for name in ("fasciaL", "fasciaR", "key0", "key1", "key2", "light"):
        shape, color, bed = items[name]
        items[name] = (shape.translate((0, -46, 0)), color, bed)
    items.update(feeder())
    items.update(tray())
    items.update(covers())
    items.update(gantry())
    items.update(moving(-55, 4))
    for name, color in {
        "barrel": "sun",
        "carriage": "ink",
        "adapter": "ink",
        "servo": "black",
        "beam": "slate",
        "belt_front": "black",
        "belt_back": "black",
    }.items():
        items[name] = (items[name][0], color, None)
    return items


def export():
    items = assembled()
    items["active"] = (block(0, -34, 54.35, 297, 210, 0.10), "paper", None)
    items["finished"] = (block(0, -170, FLOOR_Z + 0.2, 297, 210, 0.4), "paper", None)
    check(items)
    (OUT / "covers").mkdir(parents=True, exist_ok=True)
    for n, (p, _, bed) in covers().items():
        path = OUT / "covers" / f"{n}.stl"
        cq.exporters.export(on_bed(p, bed), str(path))
        check_stl(path)
    model = cq.Assembly(name="OpenPlotterBatch")
    MESH.mkdir(parents=True, exist_ok=True)
    files = []
    for n, (p, color, _) in items.items():
        model.add(p, name=n)
        files.append(f"{color}-{n}.stl")
        cq.exporters.export(p, str(MESH / files[-1]), tolerance=0.025)
    (MESH / "manifest.txt").write_text("\n".join(files))
    model.export(str(OUT / "batch.step"))
    shapes = cq.importers.importStep(str(OUT / "batch.step")).solids().vals()
    if len(shapes) != len(items) or not all(s.isValid() for s in shapes):
        raise ValueError("STEP import failed")
    print(len(items), "solids in batch assembly")


if __name__ == "__main__":
    export()
