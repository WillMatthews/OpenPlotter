"""Assembled and exploded views using the shared CAD illustration studio."""

import json
from pathlib import Path
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory

import cadquery as cq
from glazing import model as g
from rig import block

PALETTE = {
    "bone": "E6D9BD",
    "smoke": "617B85",
    "ink": "263D49",
    "grey": "BEC7CA",
    "accent": "FB7C32",
}


def panels():
    parts = g.parts(storage=True)
    for i, (name, (p, col, _)) in enumerate(parts.items()):
        yield "overall", i, p, col
        if name.endswith("L") or name[-2:-1] == "L":
            continue
        if name.startswith("pin"):
            dy = 26
        elif name.startswith("turn"):
            dy = 15
            col = "accent"
        elif name in ("window", "insert"):
            p = p.intersect(block(155, 40, 100, 60, 200, 60))
            dy = 8
        else:
            dy = 0
        yield "detail", i, p.translate((0, 0, dy)), col


def render():
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        views = {
            "overall": ((0.32, -0.80, 0.9), 1.06),
            "detail": ((-0.9, -0.5, 0.65), 1.06),
        }
        (path / "render.json").write_text(json.dumps([PALETTE, views]))
        for name, i, p, col in panels():
            cq.exporters.export(p, str(path / f"{name}-{col}-{i}.stl"), tolerance=0.02)
        run(
            [
                "blender",
                "-t",
                "3",
                "-b",
                "--factory-startup",
                "--python-exit-code",
                "1",
                "-P",
                str(g.HERE.parent / "lean/blender.py"),
                "--",
                tmp,
            ],
            check=True,
        )
        for name in views:
            copyfile(path / (name + ".png"), g.HERE / (name + ".png"))


if __name__ == "__main__":
    render()
