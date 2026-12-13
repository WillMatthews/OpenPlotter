"""Serialize the checked Rail 350 poses into a standalone offline browser file."""

import base64
import csv
import gzip
import hashlib
import json
import struct
import sys
from pathlib import Path

from hand import model as hand
from hand.export import SHADES, colour
from hand_lever import model as lever
from rig import check
from visor.model import fit

HERE = Path(__file__).resolve().parent
CAD = HERE.parent


def group(n):
    if n in ("stopL", "stopR", "sheet", "pusher"):
        return "Loading"
    if n in ("visor", "window") or n.startswith(
        ("socket", "turn", "pinL", "pinR", "lip")
    ):
        return "Glazing"
    if n.startswith(("side", "roof", "back", "front", "sill")):
        return "Shell"
    if n.startswith(
        ("crossrod", "lever", "cam", "journal", "key", "shim", "jam", "drive_", "stop_")
    ):
        return "Release"
    if n.startswith(
        (
            "sled",
            "board_screw",
            "dlc32",
            "dc_socket",
            "usb_socket",
            "tf_socket",
            "base_screw",
            "tie_saddle",
            "saddle_screw",
            "regulator",
            "insulator",
            "feed_branch",
        )
    ):
        return "Power & control"
    if n.startswith(
        (
            "moving_",
            "fixed_",
            "ribbon",
            "horn",
            "adapter",
            "barrel",
            "nib",
            "block",
            "belt_link",
            "belt_clamp",
            "link_screw",
            "clamp_screw",
        )
    ):
        return "Pen & cable"
    if n.startswith(("riser", "foot", "base", "deck")):
        return "Chassis"
    if n.startswith(
        (
            "home",
            "beam",
            "guide",
            "x_",
            "idler",
            "belt_",
            "stand",
            "shelf",
            "motor_head",
            "motor_pilot",
        )
    ) or n.endswith(("_pulley", "_shelf", "_stand")):
        return "X travel"
    return "Grit drive"


def mesh(shape):
    verts, faces = shape.tessellate(0.03, 0.16)
    points = [tuple(round(100 * a) for a in p.toTuple()) for p in verts]
    return encode(points, faces)


def encode(points, faces):
    unique = {p: i for i, p in enumerate(dict.fromkeys(points))}
    indices = [unique[points[i]] for f in faces for i in f]
    if len(unique) > 65535:
        raise ValueError("16 bit limit")
    blob = struct.pack("<II", len(unique), len(indices))
    blob += b"".join(struct.pack("<3h", *p) for p in unique)
    blob += struct.pack("<" + "H" * len(indices), *indices)
    return blob


def run():
    with (CAD / "printset/fitted.csv").open() as f:
        printmap = {
            r["installed_part"]: [r["bed"].split("-")[1], int(r["id"])]
            for r in csv.DictReader(f)
        }
    poses = [
        fit(lever.build(lever.OPEN, tool=True)),
        fit(lever.build()),
        fit(lever.install(hand.build(x=-46, lift=0, rear=71))),
        fit(lever.install(hand.build())),
    ]
    del poses[-1]["sheet"]
    binary = bytearray()
    cache = {}
    inventory = []
    for index, pose in enumerate(poses):
        check(pose)
        items = []
        for n, (part, c, _) in pose.items():
            if n.endswith(("_allowance", "_zone")):
                continue
            shape = part.val()
            blob = mesh(shape)
            key = hashlib.sha256(blob).digest()
            if key not in cache:
                cache[key] = len(cache)
                binary.extend(blob)
            b = shape.BoundingBox()
            bounds = [
                round(x, 2) for x in (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax)
            ]
            items.append(
                {
                    "name": n,
                    "group": group(n),
                    "color": SHADES[colour(n, c)],
                    "mesh": cache[key],
                    "bounds": bounds,
                    "bed": printmap.get(n),
                }
            )
        inventory.append(items)
        print(index, len(items), len(cache), len(binary), flush=True)
    if printmap.keys() - {r["name"] for r in inventory[0]} != {"key_coupon"}:
        raise ValueError("unmapped prints")
    (CAD / "mesh/viewer.bin").write_bytes(binary)
    (CAD / "mesh/viewer.json").write_text(json.dumps(inventory))
    render(binary, inventory)


def render(binary, inventory, name="rail"):
    page = (HERE / "template.html").read_text()
    page = page.replace("__MACHINE__", name)
    packed = base64.b64encode(gzip.compress(binary, compresslevel=6, mtime=0)).decode()
    page = page.replace("__CAD__", packed).replace(
        "__INDEX__", json.dumps(inventory, separators=(",", ":"))
    )
    (HERE / (name + ".html")).write_text(page)


if __name__ == "__main__":
    if sys.argv[1:] == ["--cached"]:
        render(
            (CAD / "mesh/viewer.bin").read_bytes(),
            json.loads((CAD / "mesh/viewer.json").read_text()),
        )
    else:
        run()
