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
    assemblies = {
        "rig": 33,
        "economy": 33,
        "batch": 135,
        "case/cabinet": 28,
        "motion/assembly": 83,
        "feeder/feeder": 33,
        "jig/jig": 55,
        "tray/catcher": 15,
        "basket/basket": 16,
        "release/release": 62,
        "electrics/electrics": 27,
        "auxiliary/magazine": 45,
        "treads/tyres": 16,
        "relay_lift/relay_lift": 54,
        "feedback/feedback": 67,
        "exit_lift/exit": 55,
        "assisted": 384,
        "wing_link/wing_link": 108,
        "pocket_lift/pocket_lift": 56,
        "pocket_stops/pocket_stops": 84,
        "shelf/shelf": 422,
        "shelf/base": 1,
        "shelf/deck": 1,
        "wing_link/crank": 7,
        "relay_lift/horn_envelope": 5,
        "flexure/lift_0": 11,
        "flexure/lift_4": 11,
        "actuators/bench": 43,
        "pen_drive/lift": 15,
    }
    # Detect missing exports as well as broken geometry.
    for name, count in assemblies.items():
        path = OUT / f"{name}.step"
        model = cq.importers.importStep(str(path))
        solids = model.solids().vals()
        if len(solids) != count or not all(s.isValid() for s in solids):
            raise ValueError(f"{name}: expected {count} valid solids")
        print(f"{name} OK")
    for folder, count in {
        "": 6,
        "jig": 13,
        "motion": 9,
        "pens": 8,
        "case": 21,
        "covers": 4,
        "feeder": 10,
        "tray": 6,
        "basket": 6,
        "release": 16,
        "electrics": 2,
        "auxiliary": 5,
        "treads": 3,
        "relay_lift": 10,
        "feedback": 5,
        "exit_lift": 7,
        "wing_link": 10,
        "pocket_lift": 4,
        "pocket_stops": 10,
        "flexure": 2,
        "actuators": 6,
        "pen_drive": 4,
    }.items():
        files = list((OUT / folder).glob("*.stl"))
        if len(files) != count:
            raise ValueError(
                f"{folder or 'rig'}: expected {count} STLs, found {len(files)}"
            )
        for path in files:
            check_stl(path)
            if folder in ("", "motion"):
                obj = (
                    cq.importers.importStep(str(path.with_suffix(".step")))
                    .solids()
                    .vals()
                )
                if len(obj) != 1 or not obj[0].isValid():
                    raise ValueError(f"Invalid part {path.stem}")
        print(f"{folder or 'rig'}: {count} printable meshes checked")


if __name__ == "__main__":
    verify()
