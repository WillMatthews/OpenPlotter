"""Export the wall-shelf assembly and draped active sheet for Blender."""

import json

import cadquery as cq
from basket import ACTIVE, EXIT_Y, MID, WIDTH, basket, drape, machine
from rig import OUT


def export():
    folder = OUT.parent / "mesh" / "basket"
    folder.mkdir(parents=True, exist_ok=True)
    parts = {**machine(), **basket()}
    manifest = []
    for name, (obj, color, _) in parts.items():
        color = {
            "barrel": "sun",
            "shelf": "birch",
            "pocket": "felt",
            "carriage": "ink",
            "adapter": "ink",
            "servo": "black",
            "beam": "slate",
        }.get(name, color)
        path = folder / f"{color}-{name}.stl"
        cq.exporters.export(obj, str(path), tolerance=0.025)
        manifest.append(path.name)
    (folder / "manifest.txt").write_text("\n".join(manifest))
    x, z, _ = drape(ACTIVE, 1800 * WIDTH * 0.103**3 / 12)
    points = [(3.0, MID), *zip(EXIT_Y - x, MID - z)]
    (folder / "path.json").write_text(json.dumps(points))


if __name__ == "__main__":
    export()
