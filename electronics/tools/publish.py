"""Validate KiCad 9 projects and publish inspectable hardware, without ordering.

Run with the Python installation that provides pcbnew. Use --check for a quick
electrical, parity and placement audit without generating release artifacts.
"""

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from subprocess import run, PIPE, STDOUT
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import re
import shutil
import pcbnew as pcb

ROOT = Path(__file__).resolve().parents[1]
# Angle correction, in degrees CCW added to KiCad placement, based on the
# catalogue land pattern. Confirm every pin-one in the assembler's preview.
ROTATE = {
    "C499458": -90,
    "C2150710": -90,
    "C701341": -90,
    "C500795": 180,
    "C7484": 180,
    "C130026": -90,
    "C3151600": 180,
    "C144928": 180,
    "C34731": 180,
    "C130204": -90,
    "C144395": 180,
    "C158012": 180,
    "C16072": -90,
    "C2894926": -90,
    "C2897383": -90,
    "C50506": -90,
    "C54411090": -90,
    "C8545": 180,
}


def cli(*args):
    p = run(["kicad-cli", *args], stdout=PIPE, stderr=STDOUT, text=True)
    if p.returncode:
        raise RuntimeError(p.stdout)
    return p.stdout


def key(ref):
    return re.sub(r"\d+", lambda m: m[0].zfill(5), ref)


def write(path, head, rows):
    with path.open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow(head)
        out.writerows(rows)


@dataclass
class Design:
    path: Path

    def __post_init__(self):
        self.name = self.path.stem
        self.sch = self.path.with_suffix(".kicad_sch")
        self.board = pcb.LoadBoard(str(self.path))
        self.layers = self.board.GetCopperLayerCount()
        self.copper = (
            ["F.Cu"] + [f"In{i}.Cu" for i in range(1, self.layers - 1)] + ["B.Cu"]
        )
        self.aux = self.board.GetDesignSettings().GetAuxOrigin()
        self.thickness = pcb.ToMM(self.board.GetDesignSettings().GetBoardThickness())
        edges = [d for d in self.board.GetDrawings() if d.GetLayer() == pcb.Edge_Cuts]
        coords = [self.coords(p) for d in edges for p in [d.GetStart(), d.GetEnd()]]
        self.width, self.height = map(max, zip(*coords))
        if any(abs(v) > 0.001 for v in map(min, zip(*coords))):
            raise ValueError(f"{self.name} must use bottom-left as fabrication origin")
        self.holes = []
        self.footprints = {}
        for fp in self.board.GetFootprints():
            ref = fp.GetReference()
            if ref in self.footprints:
                raise ValueError(f"{ref} duplicate")
            if ref.startswith("H"):
                for pad in fp.Pads():
                    self.holes.append(
                        (
                            ref,
                            *self.coords(pad.GetPosition()),
                            pcb.ToMM(pad.GetDrillSize().x),
                        )
                    )
            if not fp.IsExcludedFromBOM():
                self.footprints[ref] = fp
        self.holes.sort()

    def coords(self, pos):
        return round(pcb.ToMM(pos.x - self.aux.x), 5), round(
            pcb.ToMM(self.aux.y - pos.y), 5
        )

    def check(self, tmp):
        for mode, source, flags in [
            (["sch", "erc"], self.sch, []),
            (["pcb", "drc"], self.path, ["--schematic-parity"]),
        ]:
            report = tmp / "report.txt"
            try:
                cli(
                    *mode,
                    *flags,
                    "--exit-code-violations",
                    "--severity-all",
                    "-o",
                    report,
                    source,
                )
            except RuntimeError:
                if report.exists():
                    print(report.read_text())
                raise
        self.assembly(tmp)
        print(
            f"{self.name}  {self.width:g} × {self.height:g} × {self.thickness:g} mm   {self.layers} layers   {len(self.footprints)} fitted   {len(self.holes)} holes   ERC, DRC and parity clean",
            flush=True,
        )

    def assembly(self, tmp):
        dest = tmp / "fab"
        dest.mkdir()
        cli(
            "sch",
            "export",
            "bom",
            "--fields",
            "Reference,Value,Footprint,LCSC,MPN",
            "-o",
            tmp / "parts.csv",
            self.sch,
        )
        grouped = defaultdict(list)
        placements = []
        with (tmp / "parts.csv").open() as f:
            for row in csv.DictReader(f):
                ref, code, mpn = row["Reference"], row["LCSC"], row["MPN"]
                if not re.fullmatch("C[0-9]+", code) or not mpn:
                    raise ValueError(f"{ref} needs MPN and LCSC code")
                fp = self.footprints[ref]
                if fp.IsFlipped() or fp.IsExcludedFromPosFiles():
                    raise ValueError(f"unexpected side or missing placement {ref}")
                group = mpn, row["Footprint"].split(":")[-1], code
                grouped[group].append(ref)
                x, y = self.coords(fp.GetPosition())
                # Through-hole connector library origins are at pin 1.
                pads = [
                    self.coords(p.GetPosition())
                    for p in fp.Pads()
                    if p.GetNumber().isdigit() and p.GetDrillSize().x
                ]
                if ref.startswith("J") and len(pads) > 1:
                    x, y = [(min(v) + max(v)) / 2 for v in zip(*pads)]
                if not (0 < x < self.width and 0 < y < self.height):
                    raise ValueError(f"{ref} off board")
                angle = (fp.GetOrientationDegrees() + ROTATE.get(code, 0)) % 360
                placements.append(
                    (ref, f"{x:.4f}mm", f"{y:.4f}mm", "Top", f"{angle:g}")
                )
        if sorted(self.footprints) != sorted(r[0] for r in placements):
            raise ValueError("BOM and placement reference mismatch")
        write(
            dest / "bom.csv",
            ["Comment", "Designator", "Footprint", "LCSC Part #"],
            [
                (p, ", ".join(sorted(refs, key=key)), f, n)
                for (p, f, n), refs in grouped.items()
            ],
        )
        write(
            dest / "placements.csv",
            ["Designator", "Mid X", "Mid Y", "Layer", "Rotation"],
            sorted(placements, key=lambda r: key(r[0])),
        )

    def fab(self, tmp):
        target = tmp / "gerbers"
        target.mkdir()
        layers = self.copper + [
            "F.Mask",
            "B.Mask",
            "F.Paste",
            "F.Silkscreen",
            "B.Silkscreen",
            "Edge.Cuts",
        ]
        cli(
            "pcb",
            "export",
            "gerbers",
            "--use-drill-file-origin",
            "--no-protel-ext",
            "--layers",
            ",".join(layers),
            "-o",
            target,
            self.path,
        )
        cli(
            "pcb",
            "export",
            "drill",
            "--drill-origin",
            "plot",
            "--excellon-separate-th",
            "--excellon-oval-format",
            "route",
            "-o",
            target,
            self.path,
        )
        files = sorted(target.glob("*.gbr")) + sorted(target.glob("*.drl"))
        if len(list(target.glob("*.gbr"))) != len(layers) or not list(
            target.glob("*.drl")
        ):
            raise ValueError("incomplete plots")
        with ZipFile(tmp / "fab" / "gerbers.zip", "w", compression=ZIP_DEFLATED) as f:
            for path in files:
                f.write(path, path.name)
        cli("sch", "export", "pdf", "-o", tmp / "schematic.pdf", self.sch)

    def publish(self, check):
        with TemporaryDirectory() as d:
            tmp = Path(d)
            self.check(tmp)
            if check:
                return
            from drawings import draw

            self.fab(tmp)
            draw(self, tmp, cli)
            for item in [
                "preview.png",
                "layers.png",
                "drawing.pdf",
                "schematic.pdf",
                "fab",
                "layers",
            ]:
                src = tmp / item
                if src.is_file():
                    shutil.copy2(src, self.path.parent / item)
                else:
                    shutil.copytree(src, self.path.parent / item, dirs_exist_ok=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("names", nargs="*")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    files = {path.stem: path for path in sorted(ROOT.rglob("*.kicad_pcb"))}
    for name in args.names or files:
        Design(files[name]).publish(args.check)
