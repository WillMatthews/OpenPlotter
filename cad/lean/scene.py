"""Temporary geometry for the illustrated field sheets."""

import json
from collections import defaultdict
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from export import COLOUR
from model import HERE, build, cq


def sets(items):
    kit = {
        n: v
        for n, v in items.items()
        if n.startswith(
            (
                "J",
                "body_",
                "dc_",
                "tie_saddle",
                "saddle_screw",
                "base_screw",
                "board_screw",
                "usb",
                "buck",
            )
        )
        or n == "sled"
    }
    yield "harness", kit, (0, 0, 1), 1.02
    exploded = {}
    for k, dx in [
        ("right_arm", 0),
        ("right_spacer", -5),
        ("right_624_1", -9),
        ("right_624_0", -12),
        ("right_sleeve", -31),
        ("axle_washerR", -40),
        ("axle_lockR", -46),
        ("axleR", 19),
    ]:
        p, col, bed = items[k]
        exploded[k] = (
            p.translate((dx, 0, 0)),
            "blue" if k == "right_sleeve" else col,
            bed,
        )
    yield "sleeve", exploded, (-0.61, -1, 0.44), 1.06
    drive = {
        n: v
        for n, v in items.items()
        if n
        in (
            "right_cheek",
            "motor",
            "motor_boss",
            "motor_shaft",
            "20T",
            "belt",
            "shaft_60T",
        )
        or n.startswith(("motor_shim", "y_screw"))
    }
    yield "drive", drive, (1, 0.61, 0.72), 1.1
    clipped = {}
    for n, v in items.items():
        if (
            n.startswith(
                (
                    "rail_end",
                    "rail_screw",
                    "right_shelf",
                    "right_stand",
                    "shelf_head_1",
                    "stand_head_1",
                    "idler",
                    "right_pulley",
                )
            )
            and v[0].val().Center().x > 0
        ):
            clipped[n] = v
    clipped["guide"] = (
        items["guide"][0].intersect(
            cq.Workplane("XY").box(88, 40, 20).translate((166, 44, 82))
        ),
        "grey",
        None,
    )
    yield "end", clipped, (1, -1.7, 1), 1.06
    for n, v in items.items():
        if n not in ("window", "deck", "sheet", "riser_-30") and not n.startswith(
            (
                "apron",
                "throat",
                "light",
                "key",
                "end",
                "fascia",
                "sill",
                "roof",
                "lip",
                "back",
                "side",
                "riser_screw",
                "case_",
            )
        ):
            kit[n] = v
    yield "overall", kit, (0.37, -1, 0.73), 1.06


def render(folder):
    items = build()
    settings = {}
    for name, elements, view, margin in sets(items):
        print(name, len(elements), flush=True)
        solids = defaultdict(list)
        for k, (p, c, _) in elements.items():
            if k.startswith(("rail_end", "motor_shim")):
                c = "orange"
            if k == "buck":
                c = "mint"
            solids[c].append(p.val())
        for c, lst in solids.items():
            group = cq.Compound.makeCompound(lst)
            group.exportStl(
                str(folder / (name + "-" + c + ".stl")),
                tolerance=0.04,
                angularTolerance=0.14,
                relative=False,
                parallel=False,
            )
        settings[name] = (view, margin)
    (folder / "render.json").write_text(json.dumps([COLOUR, settings]))
    run(
        [
            "blender",
            "-b",
            "-t",
            "3",
            "--python-exit-code",
            "1",
            "-P",
            str(HERE / "blender.py"),
            "--",
            str(folder),
        ],
        check=True,
    )


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 2:
        folder = Path(sys.argv[1])
        folder.mkdir(parents=True, exist_ok=True)
        render(folder)
    else:
        with TemporaryDirectory() as tmp:
            render(Path(tmp))
