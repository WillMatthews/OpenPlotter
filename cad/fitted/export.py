"""Matched, closed-front variants. Export and read back both STEP files."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import cadquery as cq
from hand import export, model
from hand_lever import model as lever
from panels import rail
from rig import check
from visor.model import fit

HERE = Path(__file__).resolve().parent


def assembly(data, target):
    scene = cq.Assembly(name=target.stem.replace("-", "_"))
    for name, (p, col, _) in data.items():
        key = export.colour(name, col)
        rgb = bytes.fromhex(export.SHADES[key])
        scene.add(
            p,
            name=name,
            color=cq.Color(*(v / 255 for v in rgb), 0.42 if key == "smoke" else 1.0),
        )
    scene.export(str(target))
    solids = cq.importers.importStep(str(target)).solids().vals()
    if len(solids) != len(data) or not all(p.isValid() for p in solids):
        raise ValueError(target)
    print(target.name, len(solids), "valid STEP solids", flush=True)


def run():
    draw = fit(lever.install(model.build(x=-46, lift=0, rear=71)))
    check(draw)
    export.meshes(draw, HERE.parent / "mesh/fitted")
    print("Render cache ready", flush=True)
    load = fit(lever.build(lever.OPEN, tool=True))
    sys.path.insert(0, str(HERE.parent / "printset"))
    from compare import compare
    from selection import kit

    for kind in ("fitted", "fitted-cut"):
        machine = load
        if kind.endswith("-cut"):
            machine, cuts = rail.install(load)
            # The five sheet parts are compared against DXFs in panels.rail.
            machine.update(
                {name: (part, col, None) for name, (part, col, _) in cuts.items()}
            )
        check(machine)
        compare(machine | {"key_coupon": (lever.r.coupon(), "ink", "flat")}, kit(kind))
        with TemporaryDirectory() as tmp:
            target = Path(tmp) / (kind + ".step")
            assembly(machine, target)
            with ZipFile(HERE / (kind + ".zip"), "w", compression=ZIP_DEFLATED) as z:
                z.write(target, target.name)


if __name__ == "__main__":
    run()
