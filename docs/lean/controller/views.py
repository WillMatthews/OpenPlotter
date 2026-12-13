"""Reuse the primary project's PCB views and attach the exact pin gauge to the booklet."""

import shutil
import sys
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from pins import HERE, ROOT

sys.path.insert(0, str(ROOT / "electronics/tools"))
import drawings
from publish import Design, cli


class AssemblyBook(drawings.Canvas):
    def drawString(self, x, y, text, *args, **kwargs):
        text = text.replace(
            "Use fab/gerbers.zip for manufacture.", "See manufacturing/gerbers.zip."
        )
        super().drawString(x, y, text, *args, **kwargs)


if __name__ == "__main__":
    drawings.TITLES["lean"] = "Manual A4   /   Lean controller"
    drawings.Canvas = AssemblyBook
    d = Design(HERE / "lean.kicad_pcb")
    cli(
        "pcb",
        "export",
        "step",
        "--force",
        "--subst-models",
        "--drill-origin",
        "-o",
        HERE / "lean.step",
        d.path,
    )
    with TemporaryDirectory() as t:
        tmp = Path(t)
        drawings.draw(d, tmp, cli)
        for file in ("preview.png", "layers.png"):
            shutil.copy2(tmp / file, HERE / file)
        shutil.copytree(tmp / "layers", HERE / "layers", dirs_exist_ok=True)
        run(
            ["pdfunite", tmp / "drawing.pdf", HERE / "gauge.pdf", HERE / "drawing.pdf"],
            check=True,
        )
