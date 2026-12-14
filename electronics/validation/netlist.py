"""Read the KiCad projects afresh. A changed connection invalidates the experiment."""

import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class Board:
    def __init__(self, xml):
        tree = ET.parse(xml)
        self.name = Path(xml).stem
        self.values = {
            c.get("ref"): c.findtext("value") for c in tree.findall("./components/comp")
        }
        self.nets = {}
        for net in tree.findall("./nets/net"):
            name = net.get("name").lstrip("/")
            for pin in net.findall("node"):
                key = (pin.get("ref"), pin.get("pin"))
                if self.nets.setdefault(key, name) != name:
                    raise ValueError(f"{self.name} ambiguous pin {key}")

    def pin(self, ref, num, expected):
        actual = self.nets.get((ref, str(num)))
        if actual != expected:
            raise ValueError(
                f"{self.name} {ref}.{num}: expected {expected}, got {actual}"
            )

    def plug(self, ref, names):
        for i, name in enumerate(names.split(), 1):
            self.pin(ref, i, name)

    def part(self, ref, a, b):
        ends = {self.nets[ref, str(i)] for i in (1, 2)}
        if ends != {a, b}:
            raise ValueError(f"{self.name} {ref}: expected {a}/{b}, got {ends}")
        token = self.values[ref].split()[0]
        for symbol, scale in zip("MkRmun", (1e6, 1e3, 1, 1e-3, 1e-6, 1e-9)):
            if symbol in token:
                return float(token.replace(symbol, ".")) * scale
        raise ValueError(token)


def read(folder, rules=False):
    boards = {}
    paths = list((ROOT / "electronics").rglob("*.kicad_sch"))
    paths += [
        ROOT / "docs/pilot/pilot.kicad_sch",
        ROOT / "docs/lean/controller/lean.kicad_sch",
    ]
    for source in sorted(paths):
        if rules:
            for mode, command, flags, design in [
                ("sch", "erc", [], source),
                (
                    "pcb",
                    "drc",
                    ["--schematic-parity"],
                    source.with_suffix(".kicad_pcb"),
                ),
            ]:
                report = folder / (source.stem + "." + command)
                result = subprocess.run(
                    [
                        "kicad-cli",
                        mode,
                        command,
                        *flags,
                        "--severity-all",
                        "--exit-code-violations",
                        "-o",
                        report,
                        design,
                    ],
                    check=False,
                )
                if result.returncode:
                    raise RuntimeError(
                        report.read_text() if report.exists() else str(design)
                    )
        xml = folder / (source.stem + ".xml")
        subprocess.run(
            [
                "kicad-cli",
                "sch",
                "export",
                "netlist",
                "--format",
                "kicadxml",
                "-o",
                xml,
                source,
            ],
            check=True,
        )
        boards[source.stem] = Board(xml)
    return boards


def interfaces(b):
    a, t, m = b["motion"], b["transport"], b["mux"]
    a.plug("J7", "GND V3V3 LOAD_N PAUSE_N PEN_N STATUS")
    b["panel"].plug("J1", "GND 3V3 LOAD_N PAUSE_N PEN_N STATUS")
    t.plug("J5", "GND V3V3 SDA SCL")
    for board in [m, b["angle"]]:
        board.plug("J1", "GND +3V3 SDA SCL")
    b["angle"].pin("U1", 6, "SDA")
    b["angle"].pin("U1", 7, "SCL")
    for i in range(4):
        m.plug(f"J{i + 2}", f"GND +3V3 SD{i} SC{i}")
        for j, line in enumerate(["SD", "SC"]):
            m.pin("U1", 4 + 2 * i + j, line + str(i))
            if m.part(f"R{1 + 2 * i + j}", "+3V3", line + str(i)) != 2200:
                raise ValueError("branch pull-up changed")
    for i, line in enumerate(["SDA", "SCL"]):
        m.pin("U1", 23 - i, line)
        if t.part(f"R{i + 1}", line, "V3V3") != 2200:
            raise ValueError("root pull-up changed")
    for i, line in enumerate(
        ["STOCK", "EDGE_L", "EDGE_R", "EXIT_BEAM", "DROP", "PAD", "AT_RELAY"], 16
    ):
        t.plug(f"J{i}", "GND V3V3 " + line)
        if t.part("R10" if i == 16 else f"R{i + 9}", line, "V3V3") != 10000:
            raise ValueError("sensor pull-up changed")
    t.plug("J6", "GND V3V3 ADC_IN")
    for i in range(23, 26):
        t.plug(f"J{i}", "GND V3V3")
    b["paper-tx"].plug("J1", "GND V3V3")
    b["paper-analog"].plug("J1", "GND V3V3 LIGHT_N")
    for kind in ["rx", "reflect"]:
        p = b["paper-" + kind]
        p.plug("J1", "GND V3V3 PAPER_N")
        p.plug(
            "U1",
            ("REF GND LIGHT_N" if kind == "rx" else "LIGHT_N GND REF")
            + " PAPER_N V3V3",
        )
    for kind in ["rx", "reflect", "analog"]:
        b["paper-" + kind].plug("Q1", "GND LIGHT_N")
    for kind in ["tx", "reflect"]:
        b["paper-" + kind].plug("D1", "GND IR_A")
