"""Read back exported files and check printable meshes without a slicer."""

from collections import Counter
from pathlib import Path
from struct import iter_unpack, unpack_from

import cadquery as cq

OUT = Path(__file__).resolve().parent / "out"


def check_stl(path):
    data = path.read_bytes()
    count = unpack_from("<I", data, 80)[0]
    if not count or len(data) != 84 + count * 50:
        raise ValueError(f"{path}: invalid binary STL")
    edges = Counter()
    for record in iter_unpack("<12fH", data[84:]):
        a, b, c = record[3:6], record[6:9], record[9:12]
        edges.update(((a, b), (b, c), (c, a)))
    for (a, b), n in edges.items():
        if a == b or n != 1 or edges[b, a] != 1:
            raise ValueError(f"{path}: degenerate or unpaired edge")
    points = [p for p, _ in edges]
    if abs(min(p[2] for p in points)) > 0.001:
        raise ValueError(f"{path}: part is off bed")
    if any(max(p[i] for p in points) - min(p[i] for p in points) > 256 for i in (0, 1)):
        raise ValueError(f"{path}: exceeds bed")


def verify():
    for name in (
        "rig",
        "economy",
        "bearing_coupon",
        "sensor_holder",
        "left_arm",
        "right_arm",
        "left_cheek",
        "right_cheek",
    ):
        model = cq.importers.importStep(str(OUT / f"{name}.step"))
        solids = model.solids().vals()
        assembly = name in {"rig", "economy"}
        if len(solids) != (33 if assembly else 1) or not all(
            s.isValid() for s in solids
        ):
            raise ValueError(f"{name}: invalid STEP")
        if not assembly:
            check_stl(OUT / f"{name}.stl")
        print(f"{name} OK")


if __name__ == "__main__":
    verify()
