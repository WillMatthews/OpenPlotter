"""Generate an offline board and net explorer with native KiCad 9 data."""

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "tools"))
import pcbnew as pcb
from publish import Design, key

ORDER = [
    "motion",
    "panel",
    "transport",
    "mux",
    "angle",
    "paper-tx",
    "paper-rx",
    "paper-reflect",
    "paper-analog",
]


def mm(x):
    return round(pcb.ToMM(int(x)), 5)


def extract(path):
    design = Design(path)
    board = design.board
    layers = [board.GetLayerID(name) for name in design.copper]

    def point(p):
        x, y = design.coords(p)
        return x, round(design.height - y, 5)

    with (path.parent / "fab/bom.csv").open() as f:
        bom = {
            ref.strip(): (r["Comment"], r["LCSC Part #"])
            for r in csv.DictReader(f)
            for ref in r["Designator"].split(",")
        }
    if set(bom) != set(design.footprints):
        raise ValueError("BOM mismatch")
    parts = {}
    shapes = {
        pcb.PAD_SHAPE_CIRCLE: "circle",
        pcb.PAD_SHAPE_OVAL: "oval",
        pcb.PAD_SHAPE_RECT: "rect",
        pcb.PAD_SHAPE_ROUNDRECT: "round",
    }
    components = {
        fp.GetReference(): fp
        for fp in board.GetFootprints()
        if not fp.GetReference().startswith("H")
    }
    for ref, fp in sorted(components.items(), key=lambda row: key(row[0])):
        pads = []
        for p in fp.Pads():
            if not p.IsOnLayer(layers[0]):
                continue
            size = p.GetSize()
            shape = shapes[p.GetShape()]
            radius = (
                0
                if shape == "rect"
                else mm(p.GetRoundRectCornerRadius())
                if shape == "round"
                else min(mm(size.x), mm(size.y)) / 2
            )
            if p.GetDrillSize().x != p.GetDrillSize().y:
                raise ValueError("slot")
            pads.append(
                [
                    p.GetNumber(),
                    p.GetNetname(),
                    *point(p.GetPosition()),
                    mm(size.x),
                    mm(size.y),
                    radius,
                    -p.GetOrientationDegrees(),
                    mm(p.GetDrillSize().x),
                ]
            )
        mpn, code = bom.get(ref, ("Soldered wire pads", ""))
        parts[ref] = {"value": fp.GetValue(), "mpn": mpn, "code": code, "pads": pads}
    traces = []
    vias = []
    for t in board.GetTracks():
        if isinstance(t, pcb.PCB_VIA):
            vias.append(
                [
                    t.GetNetname(),
                    *point(t.GetPosition()),
                    mm(t.GetWidth(layers[0])),
                    mm(t.GetDrillValue()),
                ]
            )
        elif type(t) == pcb.PCB_TRACK:
            traces.append(
                [
                    t.GetNetname(),
                    layers.index(t.GetLayer()),
                    *point(t.GetStart()),
                    *point(t.GetEnd()),
                    mm(t.GetWidth()),
                ]
            )
        else:
            raise ValueError("unknown track")
    zones = []
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        filled = z.GetFilledPolysList(z.GetLayer())
        for i in range(filled.OutlineCount()):
            if filled.HoleCount(i):
                raise ValueError("unfractured polygon")
            ring = filled.Outline(i)
            zones.append(
                [
                    z.GetNetname(),
                    layers.index(z.GetLayer()),
                    " ".join(
                        "{},{}".format(*point(ring.CPoint(j)))
                        for j in range(ring.PointCount())
                    ),
                ]
            )
    holes = [[x, round(design.height - y, 5), d] for _, x, y, d in design.holes]
    print(design.name, len(parts), len(traces), len(vias), len(zones))
    return {
        "w": design.width,
        "h": design.height,
        "layers": design.copper,
        "parts": parts,
        "traces": sorted(traces),
        "vias": sorted(vias),
        "zones": sorted(zones),
        "holes": holes,
    }


def main():
    paths = {p.stem: p for p in ROOT.rglob("*.kicad_pcb")}
    if set(paths) != set(ORDER):
        raise ValueError("project list changed")
    boards = {name: extract(paths[name]) for name in ORDER}
    if (
        sum(bool(p["code"]) for b in boards.values() for p in b["parts"].values())
        != 214
    ):
        raise ValueError("parts count changed")
    if (
        sum(
            bool(pad[0])
            for b in boards.values()
            for p in b["parts"].values()
            for pad in p["pads"]
        )
        != 782
    ):
        raise ValueError("numbered pad count changed")
    data = json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
    template = (HERE / "template.html").read_text()
    if template.count("/*DATA*/") != 1:
        raise ValueError("missing data slot")
    output = template.replace("/*DATA*/", data)
    if "--check" in sys.argv:
        if (HERE / "boards.html").read_text() != output:
            raise ValueError("regenerate viewer")
    else:
        (HERE / "boards.html").write_text(output)


if __name__ == "__main__":
    main()
