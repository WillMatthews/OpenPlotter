"""Print the selected pair or make all the Rail 350 reference meshes."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import cadquery as cq
from centre import model as m
from verify import check_stl


def meshes(dest, width, slot=m.SLOT, jaw=m.JAW):
    dest.mkdir(exist_ok=True, parents=True)
    both = m.pair(width, slot=slot, jaw=jaw)
    for name, (g, *_) in both.items():
        path = dest / ("right.stl" if name == "fenceR" else "left.stl")
        if len(g.solids().vals()) != 1 or not g.val().isValid():
            raise ValueError(name)
        cq.exporters.export(m.flat(g), str(path), tolerance=0.02)
        check_stl(path)
    print(
        "size",
        width,
        "slot",
        slot,
        "jaw",
        jaw,
        "one solid cm³",
        round(g.val().Volume() / 1000, 3),
        flush=True,
    )


def reference():
    meshes(m.HERE, 297)
    with (
        ZipFile(m.HERE / "sizes.zip", "w", compression=ZIP_DEFLATED) as z,
        TemporaryDirectory() as t,
    ):
        dest = Path(t)
        for jaw in (4.1, m.JAW):
            directory = f"jaw-{jaw:.1f}/"
            # Clip a short, hand-held trial from the real right guide.
            crop = m.box(148, 160, -61, -33, 34, 60)
            gauge = m.guide(jaw=jaw).intersect(crop)
            if len(gauge.solids().vals()) != 1:
                raise ValueError("gauge")
            fit = dest / "fit.stl"
            cq.exporters.export(m.flat(gauge), str(fit), tolerance=0.02)
            check_stl(fit)
            z.write(fit, directory + fit.name)
            for width in m.WIDTHS:
                meshes(dest, width, jaw=jaw)
                for side in ("left.stl", "right.stl"):
                    z.write(dest / side, directory + f"{width:.1f}/" + side)


def assembly(cut):
    product = cq.Assembly(name="Entry")
    items = {
        k: cut[k] for k in ("front", "deck", "sheet", "pusher", "stopL", "stopR")
    } | m.pair()
    for k, (p, *_) in items.items():
        colour = {
            "front": (0.12, 0.22, 0.28),
            "deck": (0.57, 0.65, 0.69),
            "sheet": (0.99, 0.99, 0.96),
            "pusher": (0.13, 0.60, 0.55),
        }.get(k, (1.0, 0.58, 0.14))
        product.add(p, name=k, color=cq.Color(*colour))
    path = m.HERE / "entry.step"
    product.export(str(path))
    solids = cq.importers.importStep(str(path)).solids().vals()
    if len(solids) != len(items) or not all(p.isValid() for p in solids):
        raise ValueError("STEP readback")
    print("read back", len(solids), "STEP solids", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--width", type=float, default=297)
    parser.add_argument("--slot", type=float, default=m.SLOT)
    parser.add_argument("--jaw", type=float, default=m.JAW)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        meshes(args.out, args.width, args.slot, args.jaw)
    else:
        if (args.width, args.slot, args.jaw) != (297, m.SLOT, m.JAW):
            parser.error("pass --out for a custom pair")
        reference()
