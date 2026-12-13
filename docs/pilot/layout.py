"""Generate the external low-voltage pilot study with KiCad 9."""

import csv
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
E = HERE.parents[1] / "electronics"
sys.path.insert(0, str(E / "tools"))
import pcbnew as pcb
from board import B, Board, F, Part, local
from circuit import chip, connector, line, mechanical, note, passive

b = Board(
    HERE / "pilot",
    "Manual re-arm and precharge • 12 V DC",
    92,
    72,
    radius=2,
    paper="A3",
)
G = "GND"
V = "P0"
with (E / "power" / "pilot.csv").open() as f:
    net = {
        point: r["node"]
        for r in csv.DictReader(f)
        for point in r["connections"].split()
    }
with (E / "assembly" / "catalogue.csv").open() as f:
    mpn = {r["code"]: r["mpn"] for r in csv.DictReader(f)}
mpn.update(
    C54934512="JFC1206-0500TS",
    C50254="CL31B225KBHNNNE",
    C4410="1206W4F1001T5E",
    C2128="1N4148WS",
    C25803="0603WAF1003T5E",
    C22978="0603WAF3301T5E",
    C22984="0603WAF3002T5E",
)


def item(ref, name, fp, code, x, y, a, pins, symbol, xy, label=None):
    part = Part(name, fp, code, mpn.get(code, name))
    return b.add(
        ref,
        part,
        x,
        y,
        a,
        pins,
        (symbol, *(1.27 * round(v / 1.27) for v in xy)),
        label=label,
    )


def package(ref, name, fp, x, y, labels, pins, xy, a=0, label=None):
    rows = []
    for i, n in enumerate(labels.split(), 1):
        typ = "power_in" if n in ["VCC", "VSS", "VDD", "GND"] else "passive"
        rows.append((i, n, typ))
    mid = (len(rows) + 1) // 2
    model = chip(name.replace(" ", "_"), rows[:mid], rows[mid:][::-1], 22.86, ref[0])
    return item(ref, name, fp, "", x, y, a, pins, model, xy, label)


for i, (x, y) in enumerate(((5, 5), (87, 5), (87, 67), (5, 67)), 1):
    item(
        "H" + str(i),
        "M3",
        "MountingHole:MountingHole_3.2mm_M3",
        "",
        x,
        y,
        0,
        {},
        mechanical(),
        (33 + 27 * i, 263),
    )
for i, x, labels, xy in [
    (1, 16.5, [V, G], (50, 45)),
    (2, 64.5, ["BUS", G], (205, 45)),
    (3, 45.5, ["BUS", "RAMP"], (315, 45)),
]:
    item(
        "J" + str(i),
        "KF301-5.0-2P",
        "Pilot:KF301-5.0-2P",
        "C474881",
        x,
        5.5,
        180,
        labels,
        connector("DC" + str(i), labels, source=[1, 2] if i == 1 else []),
        xy,
    )
for i, x, pins, code, xy in [
    (4, 13, ["STOP_F", "SENSE", ""], "C144394", (50, 90)),
    (5, 34, ["ARM_RET", "RAW_ARM"], "C158012", (50, 132)),
    (6, 72, ["MON_X", "MON_A", "MON_B", ""], "C144395", (50, 217)),
]:
    count = len(pins)
    item(
        "J" + str(i),
        "XH" + str(count),
        f"Connector_JST:JST_XH_B{count}B-XH-A_1x0{count}_P2.50mm_Vertical",
        code,
        x,
        64,
        0,
        pins,
        connector("CTRL" + str(i), [s or "NC" for s in pins]),
        xy,
    )
fuse = passive("R")
fuse.name = "Fuse"
fuse.prefix = "F"
fuse.art += line([(-2.54, 0), (2.54, 0)])
item(
    "F4",
    "500mA",
    "Fuse:Fuse_1206_3216Metric",
    "C54934512",
    24,
    7,
    0,
    [V, "STOP_F"],
    fuse,
    (50, 67),
    label=(24, 4.6),
)
item(
    "R25",
    "1k",
    "Resistor_SMD:R_1206_3216Metric",
    "C4410",
    26,
    64,
    0,
    [G, "ARM_RET"],
    passive("R"),
    (50, 155),
)
package(
    "K1",
    "G5LE-14 DC12",
    "Relay_THT:Relay_SPDT_Omron-G5LE-1",
    16.5,
    22,
    "COM COIL+ NO NC COIL-",
    [V, "COIL+", "RAMP", "", "COIL-"],
    (119, 45),
    90,
)
for i, name, x, y, labels, xy in [
    (1, "TL7712ACP", 10, 41, "REF RESIN CT GND RESET_N RESET SENSE VCC", (117, 90)),
    (
        2,
        "CD4013BE",
        27,
        41,
        "Q1 Q1_N CLK1 R1 D1 SET1 VSS SET2 D2 R2 CLK2 Q2_N Q2 VDD",
        (117, 135),
    ),
    (3, "CD40106BE", 47, 41, "A1 Y1 A2 Y2 A3 Y3 VSS Y4 A4 Y5 A5 Y6 A6 VDD", (117, 177)),
    (
        4,
        "LM339N",
        69,
        33,
        "OUT2 OUT1 VCC IN1- IN1+ IN2- IN2+ IN3- IN3+ IN4- IN4+ GND OUT4 OUT3",
        (117, 218),
    ),
]:
    ref = "U" + str(i)
    count = len(labels.split())
    package(
        ref,
        name,
        f"Package_DIP:DIP-{count}_W7.62mm",
        x,
        y,
        labels,
        [net.get(f"{ref}.{j}", "") for j in range(1, count + 1)],
        xy,
        label=(x + 3.81, y - 2.7),
    )
package(
    "U5",
    "TL431BCLPG",
    "Package_TO_SOT_THT:TO-92_Wide",
    76,
    54,
    "REF A K",
    ["REF", G, "REF"],
    (50, 185),
    label=(78.5, 57.7),
)
for i, x, y, xy in [(1, 9.5, 19, (185, 90)), (3, 49, 29, (259, 90))]:
    ref = "Q" + str(i)
    item(
        ref,
        "2N7002",
        "Package_TO_SOT_SMD:SOT-23",
        "C8545",
        x,
        y,
        0,
        [net[ref + "." + k] for k in "GSD"],
        chip(
            "NMOS",
            [(1, "G", "input")],
            [(3, "D", "passive"), (2, "S", "passive")],
            12.7,
            "Q",
        ),
        xy,
    )
item(
    "Q2",
    "AO4407A",
    "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    "C16072",
    43,
    19,
    0,
    ["RAMP"] * 3 + ["PASS_GATE"] + ["BUS"] * 4,
    chip(
        "PMOS",
        [(n, "S" if n < 4 else "G", "passive") for n in range(1, 5)],
        [(n, "D", "passive") for n in range(8, 4, -1)],
        12.7,
        "Q",
    ),
    (255, 45),
    label=(43, 14.6),
)


def small(ref, value, fp, code, pos, pins, sym, xy):
    x, y, *a = pos
    item(
        ref,
        value,
        fp,
        code,
        x,
        y,
        a[0] if a else 0,
        [net[ref + "." + p] for p in pins],
        passive(sym),
        xy,
    )


rpos = [
    (41, 60),
    (61, 45),
    (62, 35),
    (85, 54),
    (45, 25),
    (9, 55),
    (21, 48),
    (6, 19, 90),
    (43, 51),
    (53, 29, 90),
    (65, 42, 90),
    (65, 47, 90),
    (80, 46, 90),
    (80, 40, 90),
    (40, 57),
    (5, 24, 90),
    (42, 39),
    (42, 42, 180),
    (60, 47),
    None,
    None,
    None,
    (84, 39, 90),
    (40, 24),
]
values = {
    "47k": ("C23178", [1, 2, 9]),
    "4k7": ("C23162", [3, 6]),
    "3k3": ("C22978", [4]),
    "1k": ("C4410", [5, 15, 16, 18, 19]),
    "10k": ("C25804", [7, 11, 12, 13, 14, 24]),
    "100k": ("C25803", [8, 10, 17]),
    "30k": ("C22984", [23]),
}
for j, (i, pos) in enumerate([(i, pos) for i, pos in enumerate(rpos, 1) if pos]):
    val, code = next((v, k) for v, (k, ls) in values.items() if i in ls)
    small(
        "R" + str(i),
        val,
        "Resistor_SMD:R_1206_3216Metric"
        if code == "C4410"
        else "Resistor_SMD:R_0603_1608Metric",
        code,
        pos,
        "AB",
        "R",
        (185 + 49 * (j % 5), 120 + 16 * (j // 5)),
    )
for i, pos in enumerate(
    [
        (21, 41),
        (38, 41),
        (58, 41),
        (65, 38),
        (7, 45, 90),
        (6, 41, 90),
        (41, 54),
        (43, 34),
        (40, 27),
    ],
    1,
):
    val, fmt, code = {
        5: ("10u", "1206_3216Metric", "C14860"),
        8: ("2u2", "1206_3216Metric", "C50254"),
        9: ("1u", "0603_1608Metric", "C15849"),
    }.get(i, ("100n", "0603_1608Metric", "C14663"))
    small(
        f"C{i}",
        val,
        "Capacitor_SMD:C_" + fmt,
        code,
        pos,
        "+-",
        "C",
        (185 + 49 * ((i - 1) % 5), 199 + 16 * ((i - 1) // 5)),
    )
for i, pos in enumerate(
    [
        (13, 33, 180),
        (11, 25, 90),
        (22, 52),
        (42, 45, 180),
        (42, 48, 180),
        (60, 51),
        (61, 43, 180),
        (61, 39),
    ],
    1,
):
    small(
        f"D{i}",
        "SS14" if i <= 2 else "1N4148WS",
        "Diode_SMD:" + ("D_SMA" if i <= 2 else "D_SOD-323"),
        "C2480" if i <= 2 else "C2128",
        pos,
        "KA",
        "D",
        (185 + 49 * ((i - 1) % 5), 231 + 16 * ((i - 1) // 5)),
    )
note(b, 22, 15, "01     EXTERNAL DC ONLY     /     OPENPLOTTER     /     12 V PILOT", 2)
note(
    b,
    22,
    23,
    "J1 from F0     |     J2 to three loads     |     J3 to 3R3 chassis precharge     |     J4 NC stop     |     J5 NO arm     |     J6 scaled feeds",
    1.6,
)
note(b, 20, 239, "Fit upper divider arms at remote taps", 1.45)
note(b, 20, 246, "X 24k     A 8k66     B 8k66", 1.45)
note(
    b,
    20,
    276,
    "J6 pins 1 to 3 are sense inputs only. Never apply supply voltage here.",
    1.3,
)
note(b, 340, 66, "DIPs, K1 and U5 fit by hand.", 1.35)
note(b, 340, 74, "U1.6 is active HIGH reset.", 1.35)
note(b, 340, 82, "Verify K1 pad 3 is NO.", 1.35)


def signals():
    records = []
    for ref, fp in b.items.items():
        for p in fp.Pads():
            w, h = pcb.ToMM(p.GetSizeX()), pcb.ToMM(p.GetSizeY())
            if round(p.GetOrientationDegrees()) % 180:
                w, h = h, w
            name = p.GetNetname() or "NC"
            keep = (
                name not in ("RAMP", "NC")
                and not (name == "GND" and ref in ("J1", "J2"))
                and not name.startswith("unconnected")
            )
            records.append(
                (
                    "pad",
                    name,
                    ref + "." + p.GetNumber(),
                    *local(p.GetPosition()),
                    w,
                    h,
                    int(bool(p.GetDrillSize().x)),
                    int(keep),
                )
            )
    for t in b.b.GetTracks():
        records.append(
            (
                "seg",
                t.GetNetname(),
                *local(t.GetStart()),
                *local(t.GetEnd()),
                pcb.ToMM(t.GetWidth()),
                int(t.GetLayer() == B),
            )
        )
    with TemporaryDirectory() as td:
        tool = Path(td) / "route"
        subprocess.run(
            ["c++", "-std=c++17", "-O3", HERE / "route.cpp", "-o", tool], check=True
        )
        data = "".join(" ".join(map(str, line)) + "\n" for line in records)
        out = subprocess.run(
            [tool], input=data, text=True, stdout=subprocess.PIPE, check=True
        )
    for row in out.stdout.splitlines():
        kind, name, *args = row.split()
        if kind == "via":
            b.via(name, tuple(map(float, args)), 0.6, 0.3)
        else:
            x, y, u, v, l = map(float, args)
            b.route(name, (x, y), (u, v), width=0.20, layer=B if l else F)


def power():
    b.route("P0", "J1.1", (16.5, 9), (14, 11.5), (14, 19.5), "K1.1", width=3)
    b.route("RAMP", "J3.2", (40.5, 17.1), width=3)
    b.route("RAMP", "K1.3", (34, 28), (37, 25), (37, 17.1), (40.5, 17.1), width=3)
    for pin in "123":
        _, y = b.nodes["Q2." + pin]
        b.route("RAMP", (37, y), "Q2." + pin, width=0.60)
    b.route(
        "BUS", "J2.1", (64.5, 8), (61, 11.5), (50, 11.5), (45.5, 7), "J3.1", width=3
    )
    b.route("BUS", "J3.1", (45.5, 15), (48.5, 18), (48.5, 21), width=3)
    for pin in "5678":
        _, y = b.nodes["Q2." + pin]
        b.route("BUS", (48.5, y), "Q2." + pin, width=0.60)
    b.route("RAMP", (37, 24), "R24.1", "C9.1", width=0.24)


if __name__ == "__main__":
    for x, y, msg in [
        (14, 11.7, "-   +12"),
        (43, 11.7, "RP 3R3"),
        (62, 11.7, "-   +BUS"),
        (15.5, 59, "STOP  NC"),
        (35, 69, "ARM  NO"),
        (75.7, 69, "X   A   B   -"),
        (72, 18, "OpenPlotter"),
        (72, 21, "12V PILOT    A1"),
    ]:
        b.text(x, y, msg, h=1)
    for x, y, msg in [
        (15, 10, "+12 FUSED 4A"),
        (43, 10, "BUS   RAMP"),
        (62, 10, "BUS+   GND"),
        (77, 15, "DC ONLY"),
    ]:
        b.text(x, y, msg, h=0.85, back=True)
    power()
    signals()
    for l in (F, B):
        b.plane(G, l)
    b.save()
