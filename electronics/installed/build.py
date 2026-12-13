"""Combine the shelf CAD with exported populated KiCad assemblies in machine mm."""

import csv
import math
import sys
from functools import cache
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ELECTRONICS = HERE.parent
sys.path[:0] = [str(ELECTRONICS.parent / "cad"), str(HERE)]
import cadquery as cq
import integration
import shelf

T = run_path(str(ELECTRONICS / "transport/fit.py"))
PANEL = T["PANEL"]
PAPER = T["PAPER"]
DRIVES = ("pick", "separate", "relay", "exit")
RETIRED = {
    "dlc32",
    "dc_socket",
    "usb_socket",
    "tf_socket",
    "driver_zone",
    "loom_zone",
    "dc_plug_allowance",
    "dc_wire_allowance",
    "dc_inlet_allowance",
}
ORIGIN = (0, 0, 0)
Z = (0, 0, 1)
X = (1, 0, 0)
Y = (0, 1, 0)
DIMS = {
    "transport": (116, 85),
    "motion": (90, 70),
    "mux": (42, 50),
    "panel": (116, 20),
    "angle": (25.4, 17.78),
    **{
        "paper-" + k: (20 if k == "tx" else 27, 14)
        for k in ("analog", "reflect", "rx", "tx")
    },
}


def centre(p):
    return p.val().BoundingBox().center.toTuple()


@cache
def load(name):
    """Identify each solid by its board outline or unique nearby placement centre."""
    root = ELECTRONICS / ("paper" if name.startswith("paper-") else "") / name
    with (root / "fab/placements.csv").open() as f:
        positions = {
            r["Designator"]: (
                float(r["Mid X"].removesuffix("mm")),
                float(r["Mid Y"].removesuffix("mm")),
            )
            for r in csv.DictReader(f)
        }
    width, height = DIMS[name]
    named = {}
    for p in cq.importers.importStep(str(root / (name + ".step"))).solids().vals():
        b = p.BoundingBox()
        if not p.isValid():
            raise ValueError((name, "invalid input solid"))
        if abs(b.xlen - width) < 0.01 and abs(b.ylen - height) < 0.01:
            if max(abs(b.xmin), abs(b.ymin), abs(b.zmin)) > 0.01:
                raise ValueError((name, "needs drill origin"))
            key = "pcb"
        elif name == "transport" and b.ylen > 49 and b.xlen > 16:
            key = "pico" if b.zmax > 15 else "pico_pins"
        else:
            gap, key = min(
                (math.hypot(b.center.x - x, b.center.y - y), k)
                for k, (x, y) in positions.items()
            )
            if gap > 1:
                raise ValueError(
                    (name, "placement mismatch", key, gap, b.center.toTuple())
                )
        if key in named:
            raise ValueError((name, "ambiguous placement", key))
        named[key] = cq.Workplane().add(p)
    expected = set(positions) | {"pcb"}
    if name == "transport":
        expected.update(("pico", "pico_pins"))
    if expected != named.keys():
        raise ValueError((name, expected ^ named.keys()))
    print(name, len(named), "STEP solids registered", flush=True)
    return named


def moved(name, offset, turns=(), start=ORIGIN):
    out = {}
    for key, p in load(name).items():
        p = p.translate(start)
        for axis, deg in turns:
            p = p.rotate(ORIGIN, axis, deg)
        out[key] = p.translate(offset)
    return out


def optics():
    """The local X axis points to the wire tail. The component side is +Z."""
    boards = {}
    turns = {
        "left": [(Z, 90)],
        "right": [(Z, 90)],
        "relay": [(Z, 90)],
        "exit": [(X, 180), (Z, -90)],
        "caliper_rx": [],
        "caliper_tx": [(X, 180)],
        "stock_rx": [(X, 90)],
        "stock_tx": [(X, -90)],
        "pad": [(X, -90)],
    }
    for site, pose in PAPER["SITES"].items():
        variant = (
            "analog"
            if site == "caliper_rx"
            else "rx"
            if site == "stock_rx"
            else "tx"
            if site.endswith("_tx")
            else "reflect"
        )
        board = "paper-" + variant
        boards[site] = moved(
            board, pose[:3], turns[site], (-DIMS[board][0] / 2, -7, -1.175)
        )
    for side, slope, rim, sign in (
        ("tx", 20 / 284, -51, -1),
        ("rx", -102 / 284, -202, 1),
    ):
        angle = -math.atan(slope)
        face = rim - 60 * slope + sign * 1.85 / math.cos(angle)
        # Put the optical package centreline at x=0. The nominal emitting plane
        # is 0.475 above the midpoint of the original 2.35 mm board envelope.
        boards["drop_" + side] = moved(
            "paper-" + side,
            (0, face, -166),
            [(X, math.degrees(angle) - 90 * sign)],
            (-4, -7, -1.65),
        )
    return boards


def build(items):
    fixed, mount = T["hardware"](items)
    mech = PANEL["install"](items)
    reserved = T["envelopes"]()
    for name in RETIRED:
        del mech[name]
    for name in ("panel_plug", "panel_wires"):
        reserved[name] = mech.pop(name)[0]
    for ref in load("panel"):
        mech.pop("panel" if ref == "pcb" else "panel_" + ref)
    for name, p in fixed.items():
        mech[name] = (p, items[name][1], None)
    mech["deck"] = (PAPER["windows"](items["deck"][0]), "cream", None)
    for name, p in mount.items():
        if name not in T["BOARDS"]:
            mech[name] = (p, "ink" if name.endswith("_post") else "grey", None)
    for name, (p, bed) in PAPER["brackets"]().items():
        mech["optics_" + name] = (p, "ink", bed)
    boards = {
        "transport": moved("transport", (2, 5, 8)),
        "motion": moved("motion", (-113, 20, 7)),
        "mux": moved("mux", (-38, 171, 8), [(Z, -90)]),
        "panel": moved(
            "panel",
            (
                PANEL["d"].LEFT,
                PANEL["FACE"] + 1.595,
                PANEL["d"].TOP - PANEL["d"].HEIGHT,
            ),
            [(X, 90)],
        ),
        **optics(),
    }
    for key in DRIVES:
        prefix = key + "_sense_"
        ref = mech.pop(prefix + "pcb")[0]
        for name in ("socket_-1", "socket_1", "ic"):
            del mech[prefix + name]
        reserved[prefix + "connector"] = mech.pop(prefix + "connector")[0]
        origin = (ref.val().BoundingBox().xmin, *centre(ref)[1:])
        boards[key + "_angle"] = moved(
            "angle", origin, [(Z, 90), (Y, 90)], (-12.7, -8.89, 0)
        )
    return mech, boards, reserved


def flat(boards):
    return {
        name + "_" + ref: p
        for name, board in boards.items()
        for ref, p in board.items()
    }


def collisions(groups, *, full):
    """One cached bounding box per shape. Never skip a board-to-board comparison."""
    previous = []
    tests = 0
    for group, entries in groups:
        for name, p in entries.items():
            solid = p.val()
            b = solid.BoundingBox()
            for g, n, s, t in previous:
                if g == group and group not in ("mech", "reserved"):
                    continue
                if group == "mech" and not full:
                    continue
                if group == "sight" and n in ("stock", "copies", "sheet"):
                    continue
                if (
                    b.xmin >= t.xmax - 1e-6
                    or t.xmin >= b.xmax - 1e-6
                    or b.ymin >= t.ymax - 1e-6
                    or t.ymin >= b.ymax - 1e-6
                    or b.zmin >= t.zmax - 1e-6
                    or t.zmin >= b.zmax - 1e-6
                ):
                    continue
                tests += 1
                vol = solid.intersect(s).Volume()
                if vol > 1e-5:
                    raise ValueError((group, name, g, n, vol))
            previous.append((group, name, solid, b))
    print(tests, "common volumes checked", flush=True)


def audit(mech, boards, reserved, *, full=False):
    parts = {k: v[0] for k, v in mech.items()}
    sight = PAPER["paths"]()
    collisions(
        [("mech", parts), ("reserved", reserved), *boards.items(), ("sight", sight)],
        full=full,
    )
    for key in DRIVES:
        magnet = parts[key + "_sense_magnet"].val()
        package = boards[key + "_angle"]["U1"].val()
        if package.distance(magnet) < 1.49:
            raise ValueError((key, "magnet too close"))
    if len(boards) != 19:
        raise ValueError("incomplete installation")
    print(
        "Verified",
        len(parts),
        "mechanical and media solids,",
        len(flat(boards)),
        "KiCad solids,",
        len(reserved),
        "reservations,",
        len(sight),
        "sight corridors",
        flush=True,
    )


PALETTE = {
    "wood": "b99264",
    "black": "203346",
    "slate": "405465",
    "blue": "387499",
    "bone": "f7f2e6",
    "cream": "efe9dc",
    "gold": "cc8742",
    "grey": "aab5ba",
    "ink": "2c3740",
    "mint": "478c89",
    "orange": "dc6538",
    "paper": "fffdf8",
    "smoke": "9bb2bb",
    "sun": "f59e42",
    "teal": "00766e",
    "pcb": "08655f",
    "angle": "cf7422",
    "optical": "1960a3",
    "pico": "498544",
}


def paint(tone):
    h = PALETTE[tone]
    return cq.Color(
        *(int(h[i : i + 2], 16) / 255 for i in range(0, 6, 2)),
        0.34 if tone == "smoke" else 1,
    )


def classify(name, ref):
    if ref == "pcb":
        if name.endswith("_angle"):
            return "angle"
        return "pcb" if name in ("panel", "transport", "motion", "mux") else "optical"
    if ref == "pico":
        return "pico"
    if ref.startswith("J"):
        return "bone"
    if ref.startswith("D"):
        return "sun"
    if ref.startswith(("U", "R", "Q")):
        return "black"
    return "grey"


def export(mech, boards, reserved):
    assembly = cq.Assembly(name="OpenPlotter")
    parts = cq.Assembly(name="Shelf")
    for name, (part, shade, _) in mech.items():
        parts.add(part, name=name, color=paint(shade))
    assembly.add(parts)
    for name, board in boards.items():
        group = cq.Assembly(name="board_" + name)
        for ref, part in board.items():
            group.add(part, name=ref, color=paint(classify(name, ref)))
        assembly.add(group)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "installed.step"
        archive(assembly, path, mech, boards)


def archive(assembly, path, mech, boards):
    assembly.export(str(path))
    count = len(mech) + len(flat(boards))
    print(
        "Exported",
        count,
        "solids",
        round(path.stat().st_size / 1e6, 2),
        "MB",
        flush=True,
    )
    imported = cq.importers.importStep(str(path)).solids().vals()
    if len(imported) != count or not all(s.isValid() for s in imported):
        raise ValueError(("STEP readback failed", len(imported), count))
    print("STEP readback valid", flush=True)
    dest = HERE / "installed.step.zip"
    with ZipFile(dest, "w", compression=ZIP_DEFLATED) as out:
        out.write(path, arcname=path.name)
    with ZipFile(dest) as f:
        if f.testzip() is not None:
            raise ValueError("ZIP CRC failure")


def main():
    for pose in ("draw", "registered", "handoff", "eject"):
        print(pose, flush=True)
        items = shelf.build(**integration.POSES[pose])
        if pose == "eject":
            del items["sheet"]
        result = build(items)
        audit(*result, full=pose == "draw")
        if pose == "draw":
            export(*result)


if __name__ == "__main__":
    main()
