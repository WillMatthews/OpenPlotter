"""One printable tool and a complete loading pose. Other parts are existing STLs."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import cadquery as cq
from case import on_bed
from hand.export import SHADES, colour
from hand_lever import model as m
from verify import check_stl


def mesh():
    path = m.HERE / "pusher.stl"
    cq.exporters.export(on_bed(m.pusher(), "flat"), str(path), tolerance=0.01)
    check_stl(path)
    print(path.name, m.pusher().val().Volume() / 1000, "cm³", flush=True)


def compare(parts):
    from tempfile import TemporaryDirectory

    import numpy as np

    seen = {}
    labels = m.REPLACE + m.ADD + ("key_coupon",)
    for name in labels:
        p, _, bed = (
            parts[name] if name != "key_coupon" else (m.r.coupon(), None, "flat")
        )
        exemplar = m.r.DEST / (name + ".stl")
        check_stl(exemplar)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "check.stl"
            cq.exporters.export(on_bed(p, bed), str(path), tolerance=0.02)
            check_stl(path)
            identical = path.read_bytes()[84:] == exemplar.read_bytes()[84:]
        tri = np.fromfile(
            exemplar, offset=84, dtype=[("n", "3f"), ("p", "(3,3)f"), ("id", "u2")]
        )["p"].astype(float)
        v = np.einsum("ij,ij", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])) / 6
        delta = abs(v / p.val().Volume() - 1)
        if delta > 0.002:
            raise ValueError((name, delta))
        seen[name] = (identical, delta)
        print(
            name,
            "identical facets",
            identical,
            "volume error %",
            round(100 * delta, 4),
            flush=True,
        )
    return seen


def archive(parts):
    product = cq.Assembly(name="Hand350_open")
    for name, (p, col, _) in parts.items():
        label = colour(name, col)
        rgb = bytes.fromhex(SHADES[label])
        product.add(
            p,
            name=name,
            color=cq.Color(*(v / 255 for v in rgb), 0.42 if label == "smoke" else 1.0),
        )
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "loading.step"
        product.export(str(path))
        solids = cq.importers.importStep(str(path)).solids().vals()
        if len(solids) != len(parts) or not all(s.isValid() for s in solids):
            raise ValueError("readback")
        with ZipFile(m.HERE / "loading.zip", "w", compression=ZIP_DEFLATED) as out:
            out.write(path, path.name)
        print(len(solids), "STEP solids verified", flush=True)


if __name__ == "__main__":
    mesh()
    compare(m.build())
    archive(m.build(m.OPEN, tool=True))
