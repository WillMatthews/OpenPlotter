"""Pack the single-wheel jig into a geometry-only 3MF without slicer presets."""

from pathlib import Path

import lib3mf

ROOT = Path(__file__).resolve().parent / "out" / "jig"
PLATE = ROOT / "jig.3mf"
# Near-left corner per mesh in mm, before centring on a 256 mm bed.
LAYOUT = {
    "base": (0, 0),
    "cheekL": (92, 0),
    "cheekR": (92, 62),
    "arm": (172, 0),
    "clevis": (172, 75),
    "shimL": (172, 96),
    "shimR": (172, 114),
    "front": (0, 124),
    "rear": (60, 124),
    "wheel": (120, 124),
    "pinch_bush": (172, 134),
    "pivot_bush": (172, 150),
    "washer": (156, 170),
}


def read(wrapper, path, fmt):
    model = wrapper.CreateModel()
    reader = model.QueryReader(fmt)
    reader.SetStrictModeActive(True)
    reader.ReadFromFile(str(path))
    return model


def verify(wrapper):
    model = read(wrapper, PLATE, "3mf")
    items = model.GetBuildItems()
    boxes = {}
    while items.MoveNext():
        item = items.GetCurrent()
        obj = model.GetMeshObjectByID(item.GetObjectResourceID())
        name = obj.GetName()
        if name in boxes or not obj.IsValid() or not obj.IsManifoldAndOriented():
            raise ValueError(f"invalid or repeated mesh {name}")
        b = item.GetOutbox()
        x, y, z = b.MinCoordinate
        u, v, _ = b.MaxCoordinate
        if min(x, y, 256 - u, 256 - v) < 30 or abs(z) > 0.001:
            raise ValueError(f"part off bed: {name}")
        for other, (a, b, c, d) in boxes.items():
            if max(x - c, a - u, y - d, b - v) < 5:
                raise ValueError(f"less than 5 mm between {name} and {other}")
        boxes[name] = (x, y, u, v)
    if boxes.keys() != LAYOUT.keys():
        raise ValueError("incomplete plate")
    print(f"Verified {len(boxes)} individual parts on the jig plate")


def export():
    if set(LAYOUT) != {p.stem for p in ROOT.glob("*.stl")}:
        raise ValueError("jig STL list has changed")
    wrapper = lib3mf.get_wrapper()
    model = wrapper.CreateModel()
    for name, (x, y) in LAYOUT.items():
        part = read(wrapper, ROOT / f"{name}.stl", "stl")
        objects = part.GetMeshObjects()
        if not objects.MoveNext():
            raise ValueError(f"empty mesh {name}")
        mesh = objects.GetCurrentMeshObject()
        copy = model.AddMeshObject()
        copy.SetName(name)
        copy.SetGeometry(mesh.GetVertices(), mesh.GetTriangleIndices())
        model.AddBuildItem(copy, wrapper.GetTranslationTransform(x + 35, y + 40, 0))
    model.QueryWriter("3mf").WriteToFile(str(PLATE))
    verify(wrapper)


if __name__ == "__main__":
    export()
