"""Build the installed 19-board machine viewer from the STEP readback stream."""

import csv
import json
import sys
from pathlib import Path

from explorer.build import CAD, encode, group, render

ROOT = CAD.parent / "electronics"


def design(board):
    if board.endswith("_angle"):
        return "angle"
    if board == "caliper_rx":
        return "paper-analog"
    if board.endswith("_tx"):
        return "paper-tx"
    if board.endswith("_rx"):
        return "paper-rx"
    if board in ("motion", "mux", "transport", "panel"):
        return board
    return "paper-reflect"


def parts():
    result = {}
    for file in ROOT.glob("**/fab/bom.csv"):
        with file.open() as f:
            for row in csv.DictReader(f):
                for ref in row["Designator"].split(","):
                    result[file.parents[1].name, ref.strip()] = [
                        row["Comment"],
                        row["LCSC Part #"],
                    ]
    return result


def system(name):
    if name.startswith(
        (
            "front_bar",
            "back_bar",
            "guide_bar",
            "support_bar",
            "linkL",
            "linkR",
            "idlerL",
            "idlerR",
            "hold",
            "sleeve",
            "hang_fix",
            "gusset",
            "floor_strip",
            "rear_hem",
            "front_hem",
            "pocket",
            "copies",
            "stop_lower",
            "stop_rear",
            "stop_front",
            "stop_guide",
            "stop_bridge",
            "stop_centre",
            "stop_outL",
            "stop_outR",
            "stop_inL",
            "stop_inR",
        )
    ):
        return "Receiver"
    if name.startswith(
        (
            "magazine",
            "stack",
            "stock",
            "separate",
            "separator",
            "transfer",
            "outer",
            "inner",
            "pick",
            "relay",
            "pad",
            "dial",
            "feed_cover",
        )
    ):
        return "Feeder"
    if name.startswith(("exit_", "optics_")):
        return "Transfer"
    if name.startswith(("apron", "throat", "fascia", "light", "end", "panel_")):
        return "Shell"
    if name.startswith(
        (
            "transport",
            "mux",
            "sled",
            "board_screw",
            "base_screw",
            "saddle",
            "tie_",
            "riser",
            "foot",
            "deck",
            "base",
            "shelf",
        )
    ):
        return "Chassis"
    if name == "sheet":
        return "Paper"
    if name in ("servo", "carriage"):
        return "Carriage"
    return {
        "Pen & cable": "Carriage",
        "Glazing": "Shell",
        "Release": "Grit drive",
        "Power & control": "Chassis",
    }.get(group(name), group(name))


def build(path):
    bom = parts()
    items = []
    binary = bytearray()
    unmapped = []
    for line in path.open():
        board, name, color, verts, faces = json.loads(line)
        points = [tuple(round(a * 50) for a in v) for v in verts]
        key = len(items)
        binary.extend(encode(points, faces))
        bounds = [round(func(axis), 2) for func in [min, max] for axis in zip(*verts)]
        info = {}
        if board != "Shelf":
            kind = design(board)
            info = {"board": board, "kind": kind, "ref": name}
            if name not in ("pcb", "pico", "pico_pins"):
                if (kind, name) not in bom:
                    unmapped.append((kind, name))
                else:
                    info["component"] = bom[kind, name]
            layer = (
                "Controllers"
                if kind in ("motion", "panel", "mux", "transport")
                else "Encoders"
                if kind == "angle"
                else "Optics"
            )
            name = board + " / " + name
        else:
            layer = system(name)
        items.append(
            {
                "name": name,
                "group": layer,
                "color": "".join(f"{round(c * 255):02x}" for c in color[:3]),
                "mesh": key,
                "bounds": bounds,
                **info,
            }
        )
    print(len(items), len(binary), unmapped)
    if len(items) != 738 or unmapped:
        raise ValueError("assembly inventory")
    render(binary, [items], "pocket")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
