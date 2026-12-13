"""Read only KiCad 9 flash-only F.Mask and F.Paste jobs plus round Excellon holes."""

import re
import zipfile
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.affinity import translate

HERE = Path(__file__).resolve().parent
RESOLUTION = 48


def aperture(kind, args):
    nums = list(map(float, args.split("X")))
    if kind == "R":
        w, h = nums
        return sh.box(-w / 2, -h / 2, w / 2, h / 2)
    if kind == "C":
        (d,) = nums
        return sh.Point(0, 0).buffer(d / 2, RESOLUTION)
    if kind == "O":
        w, h = nums
        r = min(w, h) / 2
        return sh.LineString([(-w / 2 + r, -h / 2 + r), (w / 2 - r, h / 2 - r)]).buffer(
            r, RESOLUTION
        )
    if kind == "RoundRect":
        if len(nums) != 10 or nums[-1] != 0:
            raise ValueError("unexpected rounded rectangle")
        return sh.Polygon(list(zip(nums[1:9:2], nums[2:9:2]))).buffer(
            nums[0], RESOLUTION
        )
    raise ValueError(kind)


def flashes(data):
    for token in ["%FSLAX46Y46*%", "%MOMM*%", "%LPD*%", "M02*"]:
        if token not in data:
            raise ValueError(token)
    defs = {}
    shape = None
    ref = None
    for line in data.splitlines():
        if line == "%TD*%":
            ref = None
        if line.startswith(
            ("G04 ", "%TF.", "%TA.", "%TD", "%FS", "%MOMM", "%LPD*", "G01*", "M02*")
        ):
            continue
        if line.startswith(("%AMRoundRect*", "0 ", "4,1,", "1,1,", "20,1,")):
            continue
        if m := re.fullmatch(r"%ADD(\d+)(\w+),([^*]+)\*%", line):
            defs[m[1]] = aperture(m[2], m[3])
        elif m := re.fullmatch(r"D(\d+)\*", line):
            shape = defs[m[1]]
        elif m := re.fullmatch(r"%TO.C,([^*]+)\*%", line):
            ref = m[1]
        elif m := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line):
            if not ref or shape is None:
                raise ValueError(line)
            yield ref, translate(shape, int(m[1]) / 1e6, int(m[2]) / 1e6)
        else:
            raise ValueError(line)


def holes(data):
    sizes = {}
    if "\nMETRIC\n" not in data:
        raise ValueError("expected decimal mm")
    for line in data.splitlines():
        if line.startswith((";", "M48", "M30", "FMAT,2", "METRIC", "G90", "G05", "%")):
            continue
        if m := re.fullmatch(r"T(\d+)C([0-9.]+)", line):
            sizes[m[1]] = float(m[2])
        elif m := re.fullmatch(r"T(\d+)", line):
            d = sizes[m[1]]
        elif m := re.fullmatch(r"X([-\d.]+)Y([-\d.]+)", line):
            yield sh.Point(float(m[1]), float(m[2])).buffer(d / 2, RESOLUTION)
        else:
            raise ValueError(line)


def read(path):
    name = path.parent.parent.name
    with zipfile.ZipFile(path) as z:

        def layer(tag):
            return z.read(name + "-" + tag).decode()

        return (
            name,
            list(flashes(layer("F_Mask.gbr"))),
            list(flashes(layer("F_Paste.gbr"))),
            [p for suffix in ("PTH.drl", "NPTH.drl") for p in holes(layer(suffix))],
        )


def measure(path):
    name, mask, paste, drill = read(path)

    if not mask or not paste or not drill:
        raise ValueError(name)

    def nearest(items):
        parts = np.asarray([p for _, p in items])
        if len(set(sh.normalize(parts))) != len(parts):
            raise ValueError("duplicate opening")
        tree = sh.STRtree(parts)
        (ii, jj), dd = tree.query_nearest(parts, exclusive=True, return_distance=True)
        k = dd.argmin()
        return round(float(dd[k]), 4), items[ii[k]][0], items[jj[k]][0]

    def ratio(item):
        return item[1].area / item[1].length

    tight = min(paste, key=ratio)
    drilltree = sh.STRtree(drill)
    gap, who = min((p.distance(drill[drilltree.nearest(p)]), ref) for ref, p in paste)
    deficient = []
    for ref in sorted({n for n, _ in paste}):
        opening = sh.union_all([s for n, s in mask if n == ref])
        cream = sh.union_all([s for n, s in paste if n == ref])
        if cream.difference(opening).area > 1e-5:
            deficient.append((ref, round(cream.difference(opening).area, 5)))
    if (
        deficient
        or gap < 0.0999
        or nearest(mask)[0] < 0.10
        or nearest(paste)[0] < 0.10
        or ratio(tight) / 0.12 < 0.66
    ):
        raise ValueError((name, who, gap, deficient))
    for r, p in mask:
        for i in drilltree.query(p, predicate="dwithin", distance=0.0999):
            q = drill[i]
            if q.bounds[2] - q.bounds[0] <= 0.301:
                raise ValueError(f"{name} {r}: small hole too close to mask opening")
    return (
        name,
        len(mask),
        len(paste),
        len(drill),
        nearest(mask),
        nearest(paste),
        round(gap, 4),
        who,
        tight[0],
        round(ratio(tight) / 0.12, 3),
        deficient,
    )


def report():
    import csv
    import io

    stream = io.StringIO()
    rows = csv.writer(stream, lineterminator="\n")
    rows.writerow(
        [
            "board",
            "mask_openings",
            "paste_openings",
            "drills",
            "mask_web_mm",
            "paste_web_mm",
            "paste_drill_mm",
            "closest_part",
            "minimum_ratio_part",
            "ratio_at_120um",
        ]
    )
    paths = sorted(HERE.parent.rglob("fab/gerbers.zip"))
    if len(paths) != 9:
        raise ValueError("expected nine published jobs")
    for path in paths:
        name, nm, npaste, nh, m, p, d, ref, small, ar, _ = measure(path)
        rows.writerow((name, nm, npaste, nh, m[0], p[0], d, ref, small, ar))
    return stream.getvalue()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = report()
    print(data)
    dest = HERE / "clearances.csv"
    if args.write:
        dest.write_text(data)
    elif dest.read_text() != data:
        raise ValueError("stale aperture review")
