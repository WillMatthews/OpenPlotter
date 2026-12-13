"""Verify the standalone geometry and part references without starting a browser."""

import base64
import csv
import gzip
import json
import re
import struct
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    raw = (HERE / (name + ".html")).read_text()
    found = re.search(r'const poses=(.*?), encoded="([A-Za-z0-9+/=]+)";', raw)
    assert found is not None
    # The checked-in shell must match the source exactly.
    page = (HERE / "template.html").read_text().replace("__MACHINE__", name)
    assert page.replace("__CAD__", found[2]).replace("__INDEX__", found[1]) == raw
    return json.loads(found[1]), gzip.decompress(
        base64.b64decode(found[2], validate=True)
    )


class Viewer(unittest.TestCase):
    def test_mesh_indices(self):
        for name in ("rail", "pocket"):
            poses, data = read(name)
            used = {o["mesh"] for pose in poses for o in pose}
            at = 0
            count = 0
            while at < len(data):
                v, f = struct.unpack_from("<II", data, at)
                self.assertGreater(v, 2)
                self.assertGreater(f, 0)
                self.assertFalse(f % 3)
                at += 8 + 6 * v
                self.assertLess(max(struct.unpack_from(f"<{f}H", data, at)), v)
                at += 2 * f
                count += 1
            self.assertEqual(at, len(data))
            self.assertEqual(used, set(range(count)))
            for pose in poses:
                self.assertEqual(len(pose), len({p["name"] for p in pose}))

    def test_rail_print_map(self):
        poses, _ = read("rail")
        self.assertEqual(list(map(len, poses)), [209, 208, 206, 205])
        with (HERE.parent / "printset/fitted.csv").open() as f:
            parts = {
                row["installed_part"]: [row["bed"].split("-")[1], int(row["id"])]
                for row in csv.DictReader(f)
            }
        del parts["key_coupon"]
        self.assertEqual(parts, {p["name"]: p["bed"] for p in poses[0] if p["bed"]})
        self.assertEqual(
            [
                {"stopL", "stopR", "sheet", "pusher"} & {p["name"] for p in pose}
                for pose in poses
            ],
            [
                {"stopL", "stopR", "sheet", "pusher"},
                {"stopL", "stopR", "sheet"},
                {"sheet"},
                set(),
            ],
        )

    def test_assembly_codes(self):
        (pose,), _ = read("pocket")
        self.assertEqual(len(pose), 738)
        boards = {p["board"]: p["kind"] for p in pose if p.get("ref") == "pcb"}
        self.assertEqual(len(boards), 19)
        self.assertEqual(len(set(boards.values())), 9)
        codes = {}
        for file in (HERE.parents[1] / "electronics").glob("**/fab/bom.csv"):
            with file.open() as f:
                for row in csv.DictReader(f):
                    for ref in row["Designator"].split(","):
                        codes[file.parents[1].name, ref.strip()] = [
                            row["Comment"],
                            row["LCSC Part #"],
                        ]
        installed = {
            (p["board"], p["ref"]): p["component"] for p in pose if "component" in p
        }
        self.assertEqual(len(installed), 277)
        self.assertEqual(
            installed,
            {
                (board, ref): val
                for board, kind in boards.items()
                for (code, ref), val in codes.items()
                if code == kind
            },
        )
