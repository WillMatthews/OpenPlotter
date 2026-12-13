"""Fit the six-way key PCB into the hanging machine. CAD in machine coordinates."""

import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "cad")]
import cadquery as cq
import dimensions as d
from case import on_bed
from rig import block, check
from verify import check_stl

DEST = HERE / "mount"
FACE = d.FRONT
BACK = d.FRONT + d.THICKNESS
Z = d.TOP - d.CENTRE
CLIPS = (-24, -98, -150, -182)
# 0.05 cap clearance + 0.15 typical switch stroke + 0.18 compliance allowance.
STOP = 0.38


def pin(x, z, back, depth, diameter):
    return cq.Workplane("XZ", origin=(x, back, z)).circle(diameter / 2).extrude(depth)


def screw(x, z, start, length):
    return pin(x, z, start, length, 1.5).union(pin(x, z, start + 2, 2, 3.8))


def key(x):
    cap = (
        block(x, -86.35, Z, 19.8, 4.3, 9.8)
        .edges("|Y")
        .fillet(1.6)
        .edges("<Y")
        .fillet(0.7)
    )
    flange = block(x, -84.3, Z, 22.5, 0.7, 11.6).edges("|Y").fillet(2)
    cap = cap.union(flange)
    for offset in (-7, 7):
        cap = cap.union(pin(x + offset, Z, FACE - STOP, 2.4, 3.5))
    return cap


def pipe():
    x = d.LEFT + d.LIGHT
    stem = pin(x, Z, -83, 4, 4)
    flange = pin(x, Z, -83, 0.8, 6.8)
    for dz in (-2.35, 2.35):
        flange = flange.union(pin(x, Z + dz, FACE - 0.10, 1.7, 1.5))
    return stem.union(flange)


def loom_clip(x):
    clip = block(x, -80.45, Z, 8, 3.1, 18).edges("|Y").fillet(1.8)
    clip = clip.cut(block(x, -81.35, Z, 10, 2.5, 8))
    for dz in (-6.5, 6.5):
        clip = clip.cut(pin(x, Z + dz, -78, 5, 2.25))
    return clip


def loom():
    # Reserve space for a loose single row of six fine insulated wires.
    return (
        cq.Workplane("XY", origin=(0, 0, Z - 3.2))
        .polyline(
            [
                (-193, -81.5),
                (15, -81.5),
                (33, -83.8),
                (53, -83.8),
                (53, -82.6),
                (33, -82.6),
                (15, -80.3),
                (-193, -80.3),
            ]
        )
        .close()
        .extrude(6.4)
    )


def positions():
    return {
        "J1": (d.HEADER, 10),
        "D1": (d.LIGHT, 10),
        "R4": (14.45, 10),
        **{f"SW{i}": (u, 10) for i, u in enumerate(d.BUTTONS, 1)},
        **{f"R{i}": (u - 1.7, 6.8) for i, u in enumerate(d.BUTTONS, 1)},
    }


def actual_components(filename):
    # KiCad's STEP has a 1.51 body without the conductor stack and places SMDs
    # 1.595 above the drill origin. Use the full 1.60 board envelope in place.
    found = {}
    board_count = 0
    for part in cq.importers.importStep(str(filename)).solids().vals():
        bounds = part.BoundingBox()
        if bounds.xlen > 100:
            if abs(bounds.xlen - d.WIDTH) > 0.01 or abs(bounds.ylen - d.HEIGHT) > 0.01:
                raise ValueError("unexpected board outline")
            board_count += 1
            for u, v in d.MOUNTS:
                gauge = cq.Solid.makeCylinder(1.09, 4, cq.Vector(u, d.HEIGHT - v, -1))
                if gauge.intersect(part).Volume() > 1e-6:
                    raise ValueError(("mounting hole moved", u, v))
            continue
        x = (bounds.xmin + bounds.xmax) / 2
        v = d.HEIGHT - (bounds.ymin + bounds.ymax) / 2
        key = next(
            (
                n
                for n, (a, b) in positions().items()
                if abs(x - a) < 0.1 and abs(v - b) < 0.1
            ),
            None,
        )
        if key is None or key in found or abs(bounds.zmin - 1.595) > 0.015:
            raise ValueError(("unresolved component", x, v, bounds.zmin))
        found[key] = (
            cq.Workplane()
            .add(part)
            .rotate((0, 0, 0), (1, 0, 0), 90)
            .translate((d.LEFT, FACE + 1.595, d.TOP - d.HEIGHT))
        )
    if found.keys() != positions().keys() or board_count != 1:
        raise ValueError(found.keys())
    return found


def envelopes():
    result = {}
    for name, (u, v) in positions().items():
        if name == "J1":
            w, h, depth = 5, 8.8, 3
        elif name == "D1":
            w, h, depth = 2, 1.25, 1.1
        elif name.startswith("SW"):
            w, h, depth = 4, 2.5, 1.6
        elif name == "R4":
            w, h, depth = 1.6, 0.8, 0.45
        else:
            w, h, depth = 0.8, 1.6, 0.45
        result[name] = block(d.LEFT + u, FACE - depth / 2, d.TOP - v, w, depth, h)
    return result


def install(items, components=None):
    result = items.copy()
    right = items["fasciaR"][0]
    left = items["fasciaL"][0]
    if abs(right.val().BoundingBox().ymin + 86) > 0.001:
        raise ValueError("fit the forward batch fascia at Y -86")
    board = (
        block(
            d.LEFT + d.WIDTH / 2, (FACE + BACK) / 2, Z, d.WIDTH, d.THICKNESS, d.HEIGHT
        )
        .edges("|Y")
        .fillet(1)
    )
    for i, (u, v) in enumerate(d.MOUNTS):
        x, z = d.LEFT + u, d.TOP - v
        board = board.cut(pin(x, z, -79, 4, 2.2))
        right = right.union(pin(x, z, FACE, 1, 4.4)).cut(
            pin(x, z, FACE + 0.1, 3.9, 1.6)
        )
        result[f"panel_bolt{i}"] = (screw(x, z, BACK, 5), "grey", None)
    right = right.cut(block(43.25, -82.4, Z, 66.5, 4.8, 10.6))
    right = right.cut(pin(88, Z, -81, 2.8, 7.6))
    right = right.cut(block(84.5, -82, Z, 3, 1.6, 3))
    for i, u in enumerate(d.BUTTONS):
        x = d.LEFT + u
        right = right.cut(block(x, -82.65, Z, 23.2, 4, 12.4).edges("|Y").fillet(2.25))
        result[f"key{i}"] = (key(x), "sun" if not i else "slate", "front")
        result[f"panel_pad{i}"] = (pin(x, Z, -83.05, 0.9, 2), "grey", None)
    for i, x in enumerate(CLIPS):
        result[f"panel_clip{i}"] = (loom_clip(x), "ink", None)
        for dz in (-6.5, 6.5):
            left = left.cut(pin(x, Z + dz, -81.8, 3.5, 1.6))
            result[f"panel_clip_bolt{i}_{dz}"] = (
                screw(x, Z + dz, -78.9, 6),
                "grey",
                None,
            )
    result["panel_plug"] = (block(61.85, -83.15, Z, 17.7, 2.9, 7.9), "bone", None)
    result["panel_wires"] = (loom(), "grey", None)
    result["fasciaL"] = (left, "ink", "front")
    result["fasciaR"] = (right, "ink", "front")
    result["light"] = (pipe(), "mint", "front")
    result["panel"] = (board, "mint", None)
    for name, part in (components or envelopes()).items():
        result["panel_" + name] = (
            part,
            "mint" if name == "D1" else "bone" if name == "J1" else "ink",
            None,
        )
    return result


def press_checks(items):
    """Test key travel up to both hard stops. The compliant pad takes excess stroke."""
    for stroke in (0.05, 0.20, STOP):
        for i, u in enumerate(d.BUTTONS):
            x = d.LEFT + u
            cap = items[f"key{i}"][0].translate((0, stroke, 0))
            # Clip the plunger envelope at the nominal contact point. Assume the
            # pad expands in diameter at constant volume after the first click.
            tip = -83 + min(0.15, stroke - 0.05)
            thick = tip - (-83.95 + stroke)
            pad = pin(x, Z, tip, thick, 2 * (0.9 / thick) ** 0.5)
            switch = items[f"panel_SW{i + 1}"][0].cut(block(x, tip - 1, Z, 6, 2, 4))
            trial = {
                name: items[name] for name in ("fasciaR", "panel", f"panel_R{i + 1}")
            }
            check(
                {
                    **trial,
                    "key": (cap, "", None),
                    "pad": (pad, "", None),
                    "switch": (switch, "", None),
                }
            )
    print("checked 9 button positions", flush=True)


def main():
    import integration
    import pocket_lift
    import shelf

    DEST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        step = Path(temp) / "installed.step"
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "export",
                "step",
                "--subst-models",
                "--drill-origin",
                "-o",
                str(step),
                str(HERE / "panel.kicad_pcb"),
            ],
            check=True,
        )
        components = actual_components(step)
    for pose in ("draw", "eject"):
        fitted = install(shelf.build(**integration.POSES[pose]), components)
        check(fitted)
        print(pose, len(fitted), flush=True)
        if pose == "eject":
            print("lift intervals", pocket_lift.sweep(fitted), flush=True)
    press_checks(fitted)
    model = cq.Assembly(name="FrontPanel")
    for name, (part, _, _) in fitted.items():
        if name.startswith(("panel", "fascia")) or name in (
            "key0",
            "key1",
            "key2",
            "light",
        ):
            model.add(part, name=name)
        if name not in (
            "fasciaL",
            "fasciaR",
            "key0",
            "key1",
            "key2",
            "light",
            "panel_clip0",
        ):
            continue
        if name == "panel_clip0":
            part = part.rotate((0, 0, 0), (1, 0, 0), 180)
        file = DEST / (name + ".stl")
        cq.exporters.export(on_bed(part, "front"), str(file), tolerance=0.02)
        check_stl(file)
    path = DEST / "mount.step"
    model.export(str(path))
    shapes = cq.importers.importStep(str(path)).solids().vals()
    if len(shapes) != len(model.children) or not all(s.isValid() for s in shapes):
        raise ValueError("bad mount STEP readback")
    print("panel STEP", len(shapes), flush=True)


if __name__ == "__main__":
    main()
