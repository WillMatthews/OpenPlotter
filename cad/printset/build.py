"""Group the MKS hand and assisted mechanical studies on 256 mm beds."""

import csv
import math
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import lib3mf
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plate import read
from selection import CHANGES, OUT, color, kit
from verify import check_stl

BED = 256
BORDER = 3
GAP = 6
EPS = 0.001


def measure(path):
    check_stl(path)
    facets = np.fromfile(
        path, offset=84, dtype=[("n", "3f"), ("p", "(3,3)f"), ("id", "u2")]
    )["p"].astype(float)
    points = facets.reshape(-1, 3)
    dims = np.ptp(points, axis=0)
    v = np.einsum("ij,ij", facets[:, 0], np.cross(facets[:, 1], facets[:, 2])) / 6
    if v <= 0:
        raise ValueError((path, v, points.min(axis=0)))
    return (*dims, v)


def allocate(parts, clearance=GAP):
    """Bottom-left candidates, deterministic, no XY rotation or nesting."""
    beds = []
    for name, (w, h, *_) in sorted(
        parts.items(), key=lambda p: (-max(p[1][:2]), -math.prod(p[1][:2]), p[0])
    ):
        for bed in beds + [{}]:
            candidates = []
            for x in [BORDER] + [box[2] + clearance for box in bed.values()]:
                for y in [BORDER] + [box[3] + clearance for box in bed.values()]:
                    if max(x + w, y + h) > BED - BORDER + EPS:
                        continue
                    if all(
                        max(x - c, a - x - w, y - d, b - y - h) >= clearance - EPS
                        for a, b, c, d in bed.values()
                    ):
                        candidates.append((max(x + w, y + h), y, x))
            if candidates:
                if not bed:
                    beds.append(bed)
                _, y, x = min(candidates)
                bed[name] = (x, y, x + w, y + h)
                break
        else:
            raise ValueError(f"{name} exceeds usable bed")
    for bed in beds:
        dx = (BED - BORDER - max(v[2] for v in bed.values())) / 2
        dy = (BED - BORDER - max(v[3] for v in bed.values())) / 2
        for name, (a, b, c, d) in bed.items():
            bed[name] = (a + dx, b + dy, c + dx, d + dy)
    return beds


def verify(path, lib, bed, meshes):
    """Check object identity, including handed parts of equal size and volume."""
    m = read(lib, path, "3mf")
    items = m.GetBuildItems()
    seen = set()
    placed = {}
    while items.MoveNext():
        item = items.GetCurrent()
        obj = m.GetMeshObjectByID(item.GetObjectResourceID())
        key = obj.GetName()
        if key in seen or not obj.IsValid() or not obj.IsManifoldAndOriented():
            raise ValueError(key)
        original = read(lib, meshes[key], "stl")
        iterator = original.GetMeshObjects()
        if not iterator.MoveNext():
            raise ValueError(key)
        reference = iterator.GetCurrentMeshObject()
        verts = np.array([v.Coordinates[:] for v in obj.GetVertices()])
        expected = np.array([v.Coordinates[:] for v in reference.GetVertices()])
        if not np.allclose(verts, expected, atol=0.0001, rtol=0):
            raise ValueError("vertices " + key)
        if [t.Indices[:] for t in obj.GetTriangleIndices()] != [
            t.Indices[:] for t in reference.GetTriangleIndices()
        ]:
            raise ValueError("triangles " + key)
        if not np.array_equal(
            np.array(item.GetObjectTransform().Fields)[:3], np.eye(3)
        ):
            raise ValueError("transformation " + key)
        seen.add(key)
        box = item.GetOutbox()
        x, y, z = box.MinCoordinate
        u, v, _ = box.MaxCoordinate
        if min(x, y, BED - u, BED - v) < BORDER - EPS or abs(z) > EPS:
            raise ValueError("edge " + key)
        # CSV and 3MF transforms round independently to 0.001 mm. Allow one
        # last digit plus float32 conversion in the readback bounds.
        if not np.allclose([x, y, u, v], bed[key], atol=0.00105, rtol=0):
            raise ValueError("dimensions " + key)
        for k, (a, b, c, d) in placed.items():
            if k != key and max(x - c, a - u, y - d, b - v) < GAP - 0.00105:
                raise ValueError("gap " + key)
        placed[key] = (x, y, u, v)
    if seen != bed.keys():
        raise ValueError("missing objects")


def build(kind):
    lib = lib3mf.get_wrapper()
    source = kit(kind)
    if (
        len(source)
        != {
            **CHANGES,
            "rail350": 44,
            "fitted": 52,
            "fitted-cut": 45,
            "rail350-cut": 37,
            "hand": 39,
            "pocket": 129,
            "hand-cut": 21,
            "pocket-cut": 111,
        }[kind]
    ):
        raise ValueError("check print list")
    meshes = {k: OUT / (v + ".stl") for k, v in source.items()}
    dims = {n: measure(f) for n, f in meshes.items()}
    out = HERE / (kind + ".csv")
    beds = []
    with (
        TemporaryDirectory() as tmp,
        out.open("w", newline="") as stream,
        ZipFile(HERE / (kind + ".zip"), "w", compression=ZIP_DEFLATED) as archive,
    ):
        rows = csv.writer(stream, lineterminator="\n")
        rows.writerow(
            [
                "bed",
                "id",
                "installed_part",
                "source_stl",
                "x_mm",
                "y_mm",
                "width_mm",
                "depth_mm",
                "height_mm",
                "solid_cm3",
            ]
        )
        for tone in ["shell", "graphite", "tall", "orange"]:
            for bed in allocate(
                {
                    k: v
                    for k, v in dims.items()
                    if ("tall" if v[2] > 45 else color(k)) == tone
                },
                16 if tone == "tall" else GAP,
            ):
                number = len(beds) + 1
                filename = f"{kind}-{number:02}-{tone}.3mf"
                model = lib.CreateModel()
                for i, (n, (x, y, *_)) in enumerate(bed.items(), 1):
                    orig = read(lib, meshes[n], "stl")
                    objects = orig.GetMeshObjects()
                    if not objects.MoveNext():
                        raise ValueError(n)
                    part = objects.GetCurrentMeshObject()
                    copy = model.AddMeshObject()
                    copy.SetName(n)
                    copy.SetGeometry(part.GetVertices(), part.GetTriangleIndices())
                    a, b, c = part.GetOutbox().MinCoordinate
                    model.AddBuildItem(
                        copy, lib.GetTranslationTransform(x - a, y - b, -c)
                    )
                    w, h, z, v = dims[n]
                    rows.writerow(
                        [
                            filename,
                            i,
                            n,
                            source[n] + ".stl",
                            *(f"{d:.3f}" for d in (x, y, w, h, z, v / 1000)),
                        ]
                    )
                target = Path(tmp) / filename
                model.QueryWriter("3mf").WriteToFile(str(target))
                verify(target, lib, bed, meshes)
                archive.write(target, filename)
                beds.append((tone, bed))
        stream.flush()
        archive.write(out, out.name)
    print(
        kind,
        len(source),
        "parts",
        len(beds),
        "beds",
        round(sum(d[3] for d in dims.values()) / 1000, 1),
        "solid cm3",
        flush=True,
    )
    return beds


if __name__ == "__main__":
    for kind in ("hand", "pocket", "hand-cut", "pocket-cut"):
        build(kind)
