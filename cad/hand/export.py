"""Export the registered assembly and the print and illustration sources."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import cadquery as cq
from case import on_bed
from hand.model import HERE, build
from rig import check
from verify import check_stl

SHADES = {
    "wood": "CEA778",
    "bone": "E7DFCD",
    "ink": "243743",
    "grey": "A0ABAC",
    "mint": "5AAA93",
    "blue": "437581",
    "sun": "FA7A36",
    "orange": "FA7A36",
    "gold": "D4A650",
    "slate": "47535A",
    "cream": "F8F6EB",
    "black": "262A31",
    "smoke": "46525A",
    "paper": "FFFDF7",
}
CACHE = HERE.parent / "mesh" / "hand"


def colour(name, col):
    if name == "sheet":
        return "paper"
    if name in (
        "moving_pigtail",
        "moving_stock",
        "fixed_return",
        "feed_branch",
        "ribbon",
    ):
        return "sun"
    if name in (
        "moving_fs90",
        "moving_plug",
        "barrel",
        "moving_rack",
        "moving_tab",
        "fixed_cap",
        "moving_cap",
        "moving_support",
    ):
        return "ink"
    if name in ("moving_seat", "adapter"):
        return "bone"
    if name.startswith("turn"):
        return "slate"
    return col


def meshes(data, folder=CACHE):
    folder.mkdir(exist_ok=True, parents=True)
    files = []
    for name, (p, col, _) in data.items():
        if name.endswith(("_allowance", "_zone")) or name == "sheet":
            continue
        path = folder / (colour(name, col) + "-" + name + ".stl")
        cq.exporters.export(p, str(path), tolerance=0.03, angularTolerance=0.1)
        files.append(path.name)
    (folder / "manifest.txt").write_text("\n".join(files) + "\n")


def assembly(data):
    a = cq.Assembly(name="OpenPlotter_350")
    for name, (p, col, bed) in data.items():
        shade = colour(name, col)
        rgb = bytes.fromhex(SHADES[shade])
        a.add(
            p,
            name=name,
            color=cq.Color(*(v / 255 for v in rgb), 0.42 if shade == "smoke" else 1.0),
        )
        if name in ("frontL", "frontR", "sillL", "sillR", "lipR", "sideR"):
            target = HERE / (name + ".stl")
            cq.exporters.export(
                on_bed(p, bed), str(target), tolerance=0.01, angularTolerance=0.08
            )
            check_stl(target)
    with (
        TemporaryDirectory() as tmp,
        ZipFile(HERE / "rail350.zip", "w", compression=ZIP_DEFLATED) as z,
    ):
        for k in ("rail350", "base", "deck", "riser_-30"):
            path = Path(tmp) / (k + ".step")
            if k == "rail350":
                a.export(str(path))
            else:
                cq.exporters.export(data[k][0], str(path))
            read = cq.importers.importStep(str(path)).solids().vals()
            if len(read) != (len(data) if k == "rail350" else 1) or not all(
                p.isValid() for p in read
            ):
                raise ValueError("readback", k)
            print(k, len(read), "valid solids", flush=True)
            z.write(path, path.name)


def run():
    load = build(rear=198, keys=True)
    print("Loading", len(load), flush=True)
    check(load)
    draw = build(x=-46, lift=0, rear=71)
    check(draw)
    meshes(draw)
    print("Render cache ready", flush=True)
    assembly(load)
    sys.path.insert(0, str(HERE.parent / "printset"))
    from compare import compare
    from selection import rail350

    compare(load, rail350())


if __name__ == "__main__":
    run()
