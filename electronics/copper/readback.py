"""Reconstruct connectivity for this project's KiCad X2 positive copper archives."""

import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZipFile

import shapely as sh
from shapely.affinity import translate

from electronics.stencil.audit import aperture, holes

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Feature:
    net: str
    pad: str
    shape: object
    kind: str


def features(text):
    for token in (
        "%FSLAX46Y46*%",
        "%MOMM*%",
        "%LPD*%",
        "%TF.FilePolarity,Positive*%",
        "M02*",
    ):
        if token not in text:
            raise ValueError(token)
    defs = {}
    net = pad = ""
    region = None
    prev = shape = None
    for line in text.splitlines():
        if line.startswith(
            (
                "G04 ",
                "%TF.",
                "%TA.",
                "%TD.AperFunction",
                "%FS",
                "%MO",
                "%LPD*",
                "G01*",
                "M02*",
                "%AMRoundRect*",
                "0 ",
                "4,1,",
                "1,1,",
                "20,1,",
            )
        ):
            continue
        if line == "%TD*%":
            net = pad = ""
        elif line.startswith("%TO.N,"):
            net = line[6:-2]
        elif line.startswith("%TO.P,"):
            pad = ".".join(line[6:-2].split(",")[:2])
        elif line.startswith("%TO.C,"):
            continue
        elif m := re.fullmatch(r"%ADD(\d+)(\w+),([^*]+)\*%", line):
            defs[m[1]] = (aperture(m[2], m[3]), float(m[3]) if m[2] == "C" else None)
        elif m := re.fullmatch(r"D(\d+)\*", line):
            shape, width = defs[m[1]]
        elif line == "G36*":
            if region is not None:
                raise ValueError("nested region")
            region = []
        elif line == "G37*":
            if len(region) < 4 or region[0] != region[-1]:
                raise ValueError("unclosed region")
            # KiCad joins polygon holes back to the outside with retraced lines.
            poly = sh.Polygon(region)
            yield Feature(net, "", poly.buffer(0), "zone")
            region = None
        elif m := re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([123])\*", line):
            point = (int(m[1]) / 1e6, int(m[2]) / 1e6)
            if region is not None:
                if m[3] != ("1" if region else "2"):
                    raise ValueError(line)
                region.append(point)
            elif m[3] == "3":
                yield Feature(net, pad, translate(shape, *point), "flash")
            elif m[3] == "1":
                if width is None or prev is None:
                    raise ValueError(line)
                yield Feature(
                    net, "", sh.LineString([prev, point]).buffer(width / 2, 32), "track"
                )
            prev = point
        else:
            raise ValueError(line)
    if region is not None:
        raise ValueError("open contour")


def read(path):
    with ZipFile(path) as z:
        layers = {
            k: list(features(z.read(k).decode()))
            for k in z.namelist()
            if k.endswith("_Cu.gbr")
        }

        def bores(suffix):
            (name,) = [n for n in z.namelist() if n.endswith(suffix)]
            return list(holes(z.read(name).decode()))

        return layers, bores("-PTH.drl"), bores("-NPTH.drl")


def islands(layers, plated, plain, *, loss=0):
    """Find connected pieces after drilling, then join each plated barrel."""
    bores = sh.union_all(plated + plain)
    by_barrel = [[] for hole in plated]
    components = []
    for layer, features in layers.items():
        raw = sh.union_all([f.shape for f in features])
        if loss:
            raw = raw.buffer(-loss, quad_segs=8)
        pieces = list(sh.get_parts(sh.difference(raw, bores)))
        if not all(q.geom_type == "Polygon" for q in pieces):
            raise ValueError(layer + " has degenerate copper")
        tree = sh.STRtree(pieces)
        start = len(components)
        components.extend((layer, q, []) for q in pieces)
        for i, h in enumerate(plated):
            for j in tree.query(h, predicate="intersects"):
                if pieces[j].intersection(h.boundary).length > 0.001:
                    by_barrel[i].append(start + j)
        for feat in features:
            matches = [
                j
                for j in tree.query(feat.shape, predicate="intersects")
                if pieces[j].intersection(feat.shape).area > 1e-8
            ]
            if not matches and feat.pad and feat.net not in ("", "N/C"):
                raise ValueError("vanished pad " + feat.pad)
            for j in matches:
                components[start + j][2].append(feat)
    parents = list(range(len(components)))

    def root(i):
        while parents[i] != i:
            i = parents[i]
        return i

    for i, ids in enumerate(by_barrel):
        if not ids:
            raise ValueError(f"no plated contact at {plated[i].bounds}")
        for j in ids[1:]:
            parents[root(j)] = root(ids[0])
    result = defaultdict(list)
    for i, part in enumerate(components):
        result[root(i)].append(part)
    return result


def audit(groups):
    nets = defaultdict(set)
    pads = set()
    floating = 0
    for i, group in groups.items():
        names = set()
        refs = set()
        for _, _, items in group:
            for f in items:
                if f.pad:
                    refs.add(f.pad)
                    pads.add(f.pad)
                if f.net and f.net != "N/C":
                    names.add(f.net)
                elif f.pad:
                    names.add("isolated " + f.pad + str(f.shape.bounds))
        if len(names) > 1:
            raise ValueError(f"short {sorted(names)} at {sorted(refs)[:8]}")
        if not refs:
            floating += 1
        for name in names:
            if refs:
                nets[name].add(i)
    opens = {name: len(ids) for name, ids in nets.items() if len(ids) > 1}
    if opens:
        raise ValueError(f"split pad nets {opens}")
    return len(nets), len(pads), floating


if __name__ == "__main__":
    for path in sorted(HERE.parent.rglob("fab/gerbers.zip")):
        print(path.parent.parent.name, flush=True)
        layers, plated, plain = read(path)
        groups = islands(layers, plated, plain)
        print(
            len(layers), len(plated), len(plain), len(groups), audit(groups), flush=True
        )
