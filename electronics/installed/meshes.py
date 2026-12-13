"""Create a temporary mesh stream from the checked STEP for Blender."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import cadquery as cq

ROOT = Path(__file__).resolve().parent


def write(path):
    with TemporaryDirectory() as tmp, ZipFile(ROOT / "installed.step.zip") as z:
        assembly = cq.Assembly.importStep(z.extract("installed.step", tmp))
    count = 0
    with path.open("w") as f:
        for shape, name, location, colour in assembly:
            group, part = name.split("/")[-2:]
            body = shape.moved(location)
            points, faces = body.tessellate(0.025, 0.15)
            xyz = [tuple(round(v, 5) for v in p.toTuple()) for p in points]
            record = (
                group.removeprefix("board_"),
                part,
                list(colour.toTuple()),
                xyz,
                faces,
            )
            f.write(json.dumps(record, separators=(",", ":")) + "\n")
            count += 1
    if count != 738:
        raise ValueError(("unexpected product count", count))


if __name__ == "__main__":
    write(Path(sys.argv[1]))
