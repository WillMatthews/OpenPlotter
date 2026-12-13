"""Read back OpenPlotter's KiCad 9 X2 and metric Excellon files.

This parser intentionally supports only the format emitted by publish.py.
It checks positions and hole classes, not arbitrary Gerber aperture geometry.
"""

import csv
from collections import Counter
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import pcbnew as pcb
from publish import Design, ROOT


def flash_points(text):
    if "%FSLAX46Y46*%" not in text or "%MOMM*%" not in text:
        raise ValueError("unexpected Gerber units or precision")
    tag = None
    points = Counter()
    for line in text.splitlines():
        if line.startswith("%TO.P,"):
            tag = tuple(line[6:-2].split(",")[:2])
        elif line.startswith("%TD"):
            tag = None
        elif tag and line.endswith("D03*"):
            m = re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line)
            if not m:
                raise ValueError(line)
            points[(*tag, *[int(v) for v in m.groups()])] += 1
    return points


def drill_points(text):
    if "\nMETRIC\n" not in text:
        raise ValueError("expected metric drill file")
    tools = {}
    tool = None
    points = Counter()
    for line in text.splitlines():
        if m := re.fullmatch(r"T(\d+)C([\d.]+)", line):
            tools[m[1]] = round(float(m[2]) * 1000)
        elif m := re.fullmatch("T([0-9]+)", line):
            tool = tools[m[1]]
        elif m := re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line):
            points[(tool, *(float(x) * 1000 for x in m.groups()))] += 1
        elif line.startswith(("X", "Y", "G85")):
            raise ValueError("unrecognised drill command " + line)
    return points


def compare(name, expected, actual):
    if expected != actual:
        raise ValueError(
            f"{name} missing {list((expected - actual).items())[:4]} unexpected {list((actual - expected).items())[:4]}"
        )


def compare_drills(label, expected, actual):
    # Excellon coordinates have 1 µm resolution, including half-unit ties.
    for dia, x, y in expected.elements():
        match = next(
            (
                k
                for k, n in actual.items()
                if n
                and k[0] == dia
                and abs(k[1] - x) <= 0.50001
                and abs(k[2] - y) <= 0.50001
            ),
            None,
        )
        if match is None:
            raise ValueError(f"{label} missing drill {(dia, x, y)}")
        actual[match] -= 1
    if actual.total():
        raise ValueError(f"{label} extra drill hits")


def readback(d, folder):
    hits = {"PTH": Counter(), "NPTH": Counter()}
    pads = Counter()

    def xy(pt):
        return pt.x - d.aux.x, d.aux.y - pt.y

    def drill(pt, dia, kind):
        a, b = xy(pt)
        hits[kind][(round(dia / 1000), a / 1000, b / 1000)] += 1

    for fp in d.board.GetFootprints():
        for pad in fp.Pads():
            if pad.IsOnLayer(pcb.F_Cu) and pad.GetNumber():
                pads[(fp.GetReference(), pad.GetNumber(), *xy(pad.GetPosition()))] += 1
            size = pad.GetDrillSize()
            if size.x:
                if size.y != size.x:
                    raise ValueError("slot needs separate validation")
                drill(
                    pad.GetPosition(),
                    size.x,
                    "NPTH" if pad.GetAttribute() == pcb.PAD_ATTRIB_NPTH else "PTH",
                )
    for track in d.board.GetTracks():
        if isinstance(track, pcb.PCB_VIA):
            drill(track.GetPosition(), track.GetDrillValue(), "PTH")

    with ZipFile(folder / "gerbers.zip") as archive:

        def read(file):
            return archive.read(d.name + "-" + file).decode()

        compare(d.name, pads, flash_points(read("F_Cu.gbr")))
        for kind, points in hits.items():
            compare_drills(
                d.name + " " + kind, points, drill_points(read(kind + ".drl"))
            )
        vertices = [
            (int(x) / 1e6, int(y) / 1e6)
            for x, y in re.findall(r"^X(-?\d+)Y(-?\d+)", read("Edge_Cuts.gbr"), re.M)
        ]
        if [(min(v), max(v)) for v in zip(*vertices)] != [(0, d.width), (0, d.height)]:
            raise ValueError(d.name + " profile or datum mismatch")
    return pads.total(), hits["PTH"].total(), hits["NPTH"].total()


def verify(path):
    d = Design(path)
    folder = path.parent / "fab"
    with TemporaryDirectory() as tmp:
        d.check(Path(tmp))
        for file in ("bom.csv", "placements.csv"):

            def rows(name):
                with name.open() as f:
                    return list(csv.reader(f))

            if rows(folder / file) != rows(Path(tmp) / "fab" / file):
                raise ValueError(f"{path} stale {file}")
    return (d.name, len(d.footprints), *readback(d, folder))


if __name__ == "__main__":
    report = []
    for path in sorted(ROOT.rglob("*.kicad_pcb")):
        result = verify(path)
        report.append(result)
        print(result, flush=True)
    print("Totals", *(sum(v) for v in list(zip(*report))[1:]))
