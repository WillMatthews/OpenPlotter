"""Verify downloadable plates without overwriting the pack or machine settings."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import lib3mf
import numpy as np
from build import HERE, OUT, kit, measure, verify


def review(kind):
    lib = lib3mf.get_wrapper()
    mapping = kit(kind)
    meshes = {name: OUT / (stem + ".stl") for name, stem in mapping.items()}
    beds = {}
    with ZipFile(HERE / (kind + ".zip")) as z, TemporaryDirectory() as t:
        key = kind + ".csv"
        if z.testzip() or z.read(key) != (HERE / key).read_bytes():
            raise ValueError(key)
        for row in csv.DictReader(z.read(key).decode().splitlines()):
            file, name = row["bed"], row["installed_part"]
            if row["source_stl"] != mapping.pop(name) + ".stl":
                raise ValueError(name)
            x, y, w, h, height, cm3 = [
                float(row[k])
                for k in (
                    "x_mm",
                    "y_mm",
                    "width_mm",
                    "depth_mm",
                    "height_mm",
                    "solid_cm3",
                )
            ]
            a, b, c, v = measure(OUT / row["source_stl"])
            if not np.allclose(
                [a, b, c, v / 1000], [w, h, height, cm3], atol=0.00051, rtol=0
            ):
                raise ValueError(name)
            items = beds.setdefault(file, {})
            if int(row["id"]) != len(items) + 1 or Path(file).name != file:
                raise ValueError(row)
            items[name] = (x, y, x + a, y + b)
        if mapping or sorted(z.namelist()) != sorted([*beds, key]):
            raise ValueError("kit inventory")
        for file, items in beds.items():
            verify(Path(z.extract(file, t)), lib, items, meshes)
        print(
            kind,
            len(beds),
            "beds",
            sum(map(len, beds.values())),
            "meshes checked",
            flush=True,
        )


if __name__ == "__main__":
    review("hand")
    review("pocket")
    review("hand-cut")
    review("pocket-cut")
