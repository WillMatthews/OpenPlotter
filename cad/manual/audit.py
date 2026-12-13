"""Independently reconcile the downloadable base STEP, hole schedule and drilling marks."""

import csv
from math import isclose, pi
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import cadquery as cq
from drill import HERE, layout


def reference():
    with (HERE / "holes.csv").open() as f:
        actual = list(csv.reader(f))[1:]
    if actual != [[str(a) for a in row] for row in layout()]:
        raise ValueError("stale drill schedule")
    for ref, _, x, y, d, od, finish in layout():
        # Edge signatures at the top, underside, blind floor, or bore shoulder.
        yield (x, y, 0, d)
        if finish.startswith("9 deep"):
            yield (x, y, -9, d)
        else:
            yield (x, y, -12, od or d)
            if od:
                z = -8 if ref.startswith("C") else -12 + (od - d) / 2
                yield (x, y, z, d)
                if ref.startswith("C"):
                    yield (x, y, z, od)


def readback():
    with TemporaryDirectory() as tmp, ZipFile(HERE / "manual.zip") as archive:
        path = Path(archive.extract("base.step", tmp))
        plate = cq.importers.importStep(str(path))
        if not plate.val().isValid():
            raise ValueError("base")
        loops = {}
        for edge in plate.edges().vals():
            if edge.geomType() == "CIRCLE":
                centre = edge.arcCenter()
                key = tuple(
                    round(v, 6)
                    for v in (
                        centre.x + 200,
                        centre.y + 40,
                        centre.z,
                        2 * edge.radius(),
                    )
                )
                loops[key] = loops.get(key, 0) + edge.Length()
        # Tangency between the two 6 mm countersinks splits the circular edge.
        for key, length in loops.items():
            if not isclose(length, pi * key[3], abs_tol=0.0001):
                raise ValueError(("incomplete circle", key, length))
            yield key


def audit():
    remaining = list(reference())
    n = len(remaining)
    for actual in readback():
        for row in remaining:
            if all(
                isclose(a, b, abs_tol=1e-5) for a, b in zip(row, actual, strict=True)
            ):
                remaining.remove(row)
                break
        else:
            raise ValueError(("unplanned edge", actual))
    if remaining:
        raise ValueError(("missing", remaining))
    print(n, "bore edges confirmed on exported base")


if __name__ == "__main__":
    audit()
