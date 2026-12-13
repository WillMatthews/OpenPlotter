"""Export both controller options and the altered support timbers."""

import csv
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import electrics as e
import rig
from case import on_bed
from model import CAD, CLIPS, DOC, HERE, body, build, cq, sled
from verify import check_stl

COLOUR = {
    "wood": "CCA275",
    "bone": "E6DECC",
    "ink": "223643",
    "grey": "96A7A8",
    "cream": "FAF4E4",
    "mint": "319880",
    "black": "292D34",
    "blue": "377383",
    "sun": "F48639",
    "orange": "F48639",
    "gold": "DCAB37",
    "slate": "455468",
    "smoke": "597384",
}


def make(items, name, path):
    group = cq.Assembly(name=name)
    for key, (p, c, _) in items.items():
        rgb = bytes.fromhex(COLOUR[c])
        group.add(
            p,
            name=key,
            color=cq.Color(*(v / 255 for v in rgb), 0.42 if c == "smoke" else 1),
        )
    print("writing", name, len(items), flush=True)
    group.export(str(path))


def schedule():
    with (CAD / "manual" / "holes.csv").open() as f:
        rows = list(csv.reader(f))
    assert [r[0] for r in rows[-2:]] == ["F1", "F2"]
    for r, (x, y) in zip(rows[-2:], CLIPS):
        r[2:4] = [x + 204.5, y + 40]
    with (HERE / "holes.csv").open("w") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    dest = HERE / "sled.stl"
    cq.exporters.export(
        on_bed(sled(), "flat"), str(dest), tolerance=0.01, angularTolerance=0.1
    )
    with (HERE / "print-changes.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["fit", "operation", "installed_part", "mesh_from_root"])
        for name, mesh in [("rail_endL", "endL"), ("rail_endR", "endR")] + [
            (f"motor_shim{i}", "shim") for i in range(4)
        ]:
            p = DOC / (mesh + ".stl")
            check_stl(p)
            w.writerow(["both", "add", name, p.relative_to(CAD.parent)])
        check_stl(dest)
        w.writerow(["socket", "replace", "sled", dest.relative_to(CAD.parent)])


def export():
    schedule()
    with (
        TemporaryDirectory() as tmp,
        ZipFile(HERE / "lean.zip", "w", compression=ZIP_DEFLATED) as archive,
    ):
        from pathlib import Path

        def export_one(name, items):
            path = Path(tmp) / (name + ".step")
            if len(items) == 1:
                cq.exporters.export(next(iter(items.values()))[0], str(path))
            else:
                make(items, name, path)
            solids = cq.importers.importStep(str(path)).solids().vals()
            if len(solids) != len(items):
                raise ValueError((name, len(solids), len(items)))
            print(name, "read back", len(solids), flush=True)
            archive.write(path, path.name)

        for pcb, name in ((False, "lean-mks"), (True, "lean-socket")):
            items = build(pcb=pcb)
            outer = {n: v for n, v in items.items() if not n.startswith("body_")}
            rig.check(outer)
            if pcb:
                e.ensure_clear(outer, body())
                for k in ("base", "riser_112", "riser_198", "sled"):
                    export_one(k, {k: items[k]})
            export_one(name, items)


if __name__ == "__main__":
    export()
