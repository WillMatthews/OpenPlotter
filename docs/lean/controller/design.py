"""Regenerate schematic, routing and bare-board project from the Lean A1 tables."""

import sys
from pathlib import Path
from subprocess import PIPE, run
from tempfile import TemporaryDirectory

import pcbnew as pcb

from package import module
from pins import DRV_LEFT, DRV_RIGHT, ESP_LEFT, ESP_RIGHT, GPIO, HERE, ROOT

sys.path.insert(0, str(ROOT / "electronics/tools"))
from board import B, Board, F, Part, local
from circuit import chip, connector, mechanical, note, passive

G, V, M, S = "GND", "V3V3", "VM", "SERVO_5V"
b = Board(
    HERE / "lean",
    "OpenPlotter    /    Lean A1    +    hand-fed A4",
    90,
    70,
    paper="A3",
    radius=2,
)
R = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
CX = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"
XH = "Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical"


def add(ref, val, fp, xy, sch, nets, sym, legend=None, angle=0, mpn=None):
    x, y = sch
    return b.add(
        ref,
        Part(val, fp, "HAND" if not ref.startswith("H") else "", mpn or val),
        *xy,
        angle,
        nets,
        (sym, round(x / 1.27) * 1.27, round(y / 1.27) * 1.27),
        label=legend,
    )


def port(ref, name, xy, sch, nets, labels, legend=None, angle=0, source=(), fp=None):
    n = len(nets)
    fp = fp or f"Connector_PinHeader_2.54mm:PinHeader_1x{n:02}_P2.54mm_Vertical"
    add(
        ref,
        name,
        fp,
        xy,
        sch,
        nets,
        connector(name, labels.split(), source=source, width=17.78),
        legend,
        angle,
    )


def device(ref, val, model, fp, xy, sch, left, right, nets, types, legend=None):
    labels = left + right[::-1]
    pins = [(i, n, types.get(n, "passive")) for i, n in enumerate(labels, 1)]
    sym = chip(model, pins[: len(left)], pins[: len(left) - 1 : -1], width=30.48)
    add(ref, val, fp, xy, sch, nets, sym, legend)


def two(ref, val, xy, sch, nets, legend=None, angle=0, fp=None):
    key = ref[0]
    if key == "C" and val.endswith("V"):
        key = "CP"
    sym = passive(key)
    if key == "D":
        sym.pins["1"] = ("~", "power_out", *sym.pins["1"][2:])
    add(ref, val, fp or (R if key == "R" else CX), xy, sch, nets, sym, legend, angle)


def schematic():
    note(b, 16, 16, "OPENPLOTTER     /     LEAN A1      +      MANUAL A4", 2.5)
    note(b, 16, 27, "01     /     USB-powered ESP32 and 3.3 V inputs", 1.7)
    note(b, 154, 27, "02     /     Socketed DRV8825   +   16 microsteps", 1.7)
    note(b, 286, 27, "03     /     Switched and fused external supply", 1.7)
    note(b, 16, 160, "04     /     Direct pen control   +   5 V buffer", 1.7)
    note(b, 168, 160, "05     /     Bench notes", 1.7)
    for i, t in enumerate(
        [
            "U1 takes logic power only from USB. Leave VIN open.",
            "Use one 30-pin DOIT board with 25.40 mm row centres.",
            "Fit drivers with EN at pad 1, VMOT at pad 16. Never hot-plug.",
            "M0 and M1 low, M2 high. Confirm current setting off the belts.",
            "Fit J8 only when commissioning motion. Remove it unpowered.",
            "J5 opens at X home. J6 exposes a paper sensor for test only.",
            "Both buck returns are common. Set 5 V before fitting U4 or the pen.",
            "Verify voltage and polarity at each socket before inserting modules.",
            "J8 is a setup link. Provide independent upstream power isolation.",
        ]
    ):
        note(b, 168, 172 + i * 7.62, t, 1.4)
    for i, (x, y) in enumerate(((4, 4), (86, 4), (86, 66), (4, 66)), 1):
        add(
            "H" + str(i),
            "M2.5",
            "MountingHole:MountingHole_3.2mm_M3",
            (x, y),
            (172 + i * 23, 251),
            [],
            mechanical(),
        )

    bypin = {"IO" + str(v): n for n, v in GPIO.items()} | {"3V3": V, "GND": G}
    espnets = [bypin.get(n) for n in ESP_LEFT + ESP_RIGHT[::-1]]
    etypes = {
        n: "input" if v in {"HOME", "PAPER"} else "output" for n, v in bypin.items()
    }
    etypes.update({"GND": "passive", "3V3": "power_out"})
    device(
        "U1",
        "DOIT ESP32 30p",
        "DOIT_30",
        module("DOIT_30_25.40", 15, 25.4),
        (9.5, 26),
        (65, 61),
        ESP_LEFT,
        ESP_RIGHT,
        espnets,
        etypes,
    )
    for i, (axis, cy, sy) in enumerate([("X", 21, 54), ("Y", 46.5, 107)]):
        nets = [
            "DISABLE",
            G,
            G,
            V,
            "AWAKE",
            "AWAKE",
            axis + "_STEP",
            axis + "_DIR",
            G,
            None,
            axis + "A2",
            axis + "A1",
            axis + "B1",
            axis + "B2",
            G,
            M,
        ]
        types = (
            {n: "input" for n in DRV_LEFT}
            | {"VMOT": "power_in", "FAULT_N": "open_collector"}
            | {n: "output" for n in ("B2", "B1", "A1", "A2")}
        )
        device(
            "U" + str(2 + i),
            "DRV8825",
            "DRV8825",
            module("DRV8825_12.70", 8, 12.7),
            (52, cy),
            (195, sy),
            DRV_LEFT,
            DRV_RIGHT,
            nets,
            types,
        )
        port(
            "J" + str(3 + i),
            axis + "_MOTOR",
            (84, cy + 5.08),
            (259, sy),
            nets[13:9:-1],
            "B2 B1 A1 A2",
            angle=-90,
            fp=XH,
        )
        two(
            "C" + str(1 + i),
            "100u 50V",
            (71.5, cy + 2.9),
            (323, 90 + i * 16),
            (M, G),
            fp="Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",
        )
    port(
        "J1",
        "SUPPLY",
        (79, 6.1),
        (321, 45),
        ["VIN24", G],
        "+24V GND",
        angle=180,
        source=(1, 2),
        fp="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
    )
    port(
        "J2",
        "EXT_BUCK",
        (63, 6.1),
        (378, 63),
        [M, G, G, S],
        "IN+ IN- OUT- OUT+",
        angle=180,
        source=(4,),
        fp="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-4-5.08_1x04_P5.08mm_Horizontal",
    )
    two(
        "D1",
        "SB560",
        (67.3, 14.8),
        (371, 44),
        (M, "VIN24"),
        fp="Diode_THT:D_DO-201AD_P12.70mm_Horizontal",
    )
    port("J5", "X_LIMIT", (3.7, 29), (36, 104), [G, "SW_NC"], "GND NC")
    port("J6", "TCRT5000", (3.7, 43), (36, 134), ["LED_A", G, G, "SENSE"], "A K E C")
    port("J7", "PEN", (42, 47), (128, 198), ["SERVO", S, G], "PWM +5V GND")
    port("J8", "ARM", (54, 14), (197, 139), [V, "AWAKE"], "3V3 AWAKE", angle=90)
    two("R1", "4k7", (14, 29), (76, 98), (V, "HOME"))
    two("R2", "330R", (14, 33), (76, 109), ("SW_NC", "HOME"))
    two("C5", "100n", (24, 33), (124, 109), ("HOME", G))
    two("R3", "150R", (14, 37), (76, 122), (V, "LED_A"))
    two("R4", "10k", (14, 41), (76, 134), (V, "SENSE"))
    two("R5", "1k", (14, 45), (76, 146), ("SENSE", "PAPER"))
    two("C6", "10n", (24, 45), (124, 146), ("PAPER", G))
    two("R6", "4k7", (24, 49), (257, 131), (V, "DISABLE"))
    two("R7", "4k7", (24, 53), (257, 143), ("AWAKE", G))
    two("R8", "1k", (14, 49), (44, 225), ("PEN_PWM", "PWM_IN"))
    two("R9", "10k", (14, 53), (94, 225), ("PWM_IN", G))
    two("R10", "220R", (40.5, 35.6), (137, 225), ("PWM_OUT", "SERVO"))
    device(
        "U4",
        "74AHCT125N",
        "AHCT125",
        "Package_DIP:DIP-14_W7.62mm",
        (40, 17),
        (64, 198),
        ["1OE_N", "1A", "1Y", "2OE_N", "2A", "2Y", "GND"],
        ["VCC", "4OE_N", "4A", "4Y", "3OE_N", "3A", "3Y"],
        [G, "PWM_IN", "PWM_OUT", S, G, None, G, None, G, S, None, G, S, S],
        {"VCC": "power_in"}
        | {
            str(i) + k: "tri_state" if k == "Y" else "input"
            for i in range(1, 5)
            for k in ("OE_N", "A", "Y")
        },
    )
    two(
        "C3",
        "470u 16V",
        (41, 60),
        (41, 244),
        (S, G),
        fp="Capacitor_THT:CP_Radial_D8.0mm_P3.50mm",
    )
    two("C4", "100n", (47.62, 13.8), (97, 244), (S, G), angle=180)


def route():
    b.route("VIN24", "J1.1", "D1.2", width=1.6)
    b.route(M, "D1.1", (67.3, 9.6), "J2.1", width=1.5)
    b.route(M, "D1.1", (67.3, 21), (67.3, 46.5), width=1.6, layer=B)
    for i, y in enumerate((21, 46.5)):
        b.route(
            M,
            f"U{2 + i}.16",
            (67.3, y),
            (70.2, y + 2.9),
            f"C{i + 1}.1",
            width=1.35,
            layer=B,
        )
        for j in range(4):
            pin = f"U{2 + i}.{14 - j}"
            b.route(
                b.pins[pin.split(".")[0]][pin.split(".")[1]],
                pin,
                f"J{3 + i}.{j + 1}",
                width=0.9,
            )
    b.route(S, "J2.4", "C4.1", "U4.14", width=0.65)
    b.route(
        S,
        "J2.4",
        (44.06, 9),
        (39, 9),
        (37.5, 10.5),
        (37.5, 46),
        (41.04, 49.54),
        "J7.2",
        width=1.2,
    )
    b.route(S, "J7.2", (39, 52.54), (39, 58), "C3.1", width=1.2)
    b.route(S, "U4.14", "U4.13", (49.5, 21.42), (49.5, 25.28), "U4.10", width=0.35)
    b.route(S, "U4.10", (44, 27.16), (41.46, 24.62), "U4.4", width=0.35)
    # Route logic only. Through-hole joint locations also provide layer changes.
    exclude = {G, M, S, "VIN24"} | {
        axis + coil for axis in "XY" for coil in ("A1", "A2", "B1", "B2")
    }
    data = []
    for ref, fp in sorted(b.items.items()):
        for pad in fp.Pads():
            n = pad.GetNetname() or "-"
            bb = pad.GetBoundingBox()
            box = bb.GetSize()
            data.append(
                (
                    "pad",
                    n,
                    pad.GetNumber() or "-",
                    *local(pad.GetPosition()),
                    pcb.ToMM(box.x),
                    pcb.ToMM(box.y),
                    1,
                    int(n not in exclude | {"-"}),
                )
            )
    for t in b.b.GetTracks():
        data.append(
            (
                "seg",
                t.GetNetname(),
                *local(t.GetStart()),
                *local(t.GetEnd()),
                pcb.ToMM(t.GetWidth()),
                int(t.GetLayer() == B),
            )
        )
    with TemporaryDirectory() as d:
        exe = Path(d) / "route"
        run(["c++", "-O3", "-std=c++17", HERE / "route.cpp", "-o", exe], check=True)
        out = run(
            [exe],
            input="".join(" ".join(map(str, k)) + "\n" for k in data),
            stdout=PIPE,
            text=True,
            check=True,
        )
    for row in out.stdout.splitlines():
        kind, net, *coords = row.split()
        coords = list(map(float, coords))
        if kind == "via":
            b.via(net, tuple(coords), 0.6, 0.3)
        else:
            b.route(
                net, coords[:2], coords[2:4], width=0.2, layer=B if coords[-1] else F
            )
    for layer in (B, F):
        z = b.plane(
            G,
            layer,
            [(0, 24), (36.5, 24), (36.5, 0), (90, 0), (90, 70), (0, 70)],
            clearance=0.25,
        )
        z.SetPadConnection(
            pcb.ZONE_CONNECTION_FULL if layer == B else pcb.ZONE_CONNECTION_THERMAL
        )
        z.SetThermalReliefGap(pcb.FromMM(0.28))
        z.SetThermalReliefSpokeWidth(pcb.FromMM(0.45))


def silk():
    for x, y, t in [
        (76.5, 2, "J1  24V"),
        (79, 9, "+"),
        (73.92, 9, "-"),
        (55, 2, "J2   BUCK"),
        (63, 9, "IN+"),
        (57.92, 9, "IN-"),
        (52.84, 9, "O-"),
        (47.76, 9, "O+"),
        (3.7, 35, "1 GND"),
        (3.7, 55, "1 A"),
        (75, 39, "1 B2   4 A2"),
    ]:
        b.text(x, y, t, 0.85, back=True)
    for x, y, txt in [
        (20, 4, "OPENPLOTTER   /   LEAN A1"),
        (20, 10, "U1   ESP32   30 PIN"),
        (20, 14, "25.4 mm   /   USB ONLY"),
        (20, 19, "KEEP ANTENNA CLEAR"),
        (22, 65.5, "USB"),
        (10, 23.5, "EN"),
        (33.5, 23.5, "23"),
        (22, 57, "DOIT  V1"),
        (54, 17, "J8   ARM"),
        (84, 11, "+24"),
        (71, 12.3, "-"),
        (61, 14, "J2"),
        (43, 39, "R10"),
        (44, 44, "J7 PEN"),
        (44.5, 47, "S"),
        (44.5, 49.5, "+"),
        (44.5, 52, "-"),
        (3.8, 26, "J5 X"),
        (3.8, 39.6, "J6 EDGE"),
        (74, 63, "OPENPLOTTER"),
        (74, 66, "LEAN  A1"),
        (60, 68, "Y"),
        (58, 42, "X"),
    ]:
        b.text(x, y, txt, 0.85)
    for x, y, t in [
        (74, 14.8, "D1"),
        (74, 31, "C1"),
        (74, 56, "C2"),
        (43, 66, "C3"),
        (40, 13.8, "C4"),
        (32, 33, "C5"),
        (32, 45, "C6"),
        (43.8, 30, "U4"),
        (44, 20, "1"),
    ]:
        b.text(x, y, t, 0.78)
    for i in range(2):
        y = 21 + 25.5 * i
        for x, h, t in [
            (58, 0, "EN     VM"),
            (58, 7, "U" + str(i + 2)),
            (58, 10, "DRV8825"),
            (58, 15, "POT"),
            (83, 0, "J" + str(3 + i) + "   " + "XY"[i]),
        ]:
            b.text(x, y + h, t, 0.82)
    for i in range(10):
        x, y = b.nodes[f"R{i + 1}.1"]
        if i != 9:
            b.text(x - 1.9 if i not in (5, 6) else 27.8, y, f"R{i + 1}", 0.70)


if __name__ == "__main__":
    schematic()
    route()
    silk()
    b.save()
    path = HERE / "lean.kicad_sch"
    path.write_text(path.read_text().replace('"LCSC"', '"Assembly"'))
