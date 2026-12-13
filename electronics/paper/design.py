"""Generate the paper detector prototypes. Run with KiCad's Python 3 interpreter."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "tools"))
from board import B, Board, F, Part, mm
from circuit import chip, connector, note, passive

V, G, S, T, O = "V3V3", "GND", "LIGHT_N", "REF", "PAPER_N"
LED = "LED_SMD:LED_0805_2012Metric"
R = {
    "150R": ("C22808", "0603WAF1500T5E"),
    "10k": ("C25804", "0603WAF1002T5E"),
    "20k": ("C4184", "0603WAF2002T5E"),
    "470k": ("C23178", "0603WAF4703T5E"),
    "1M": ("C22935", "0603WAF1004T5E"),
}


def paper(name, mode):
    tx = mode == "TX"
    mirror = mode == "REFLECT"
    analog = mode == "ANALOG"
    digital = not (tx or analog)
    w = 20 if tx else 27
    path = ROOT / name / name
    path.parent.mkdir(exist_ok=True)
    b = Board(path, "OpenPlotter   /   Paper optics   /   " + mode, w, 14, radius=1.2)
    b.b.GetDesignSettings().SetBoardThickness(mm(0.8))
    note(
        b,
        24,
        23,
        "OPENPLOTTER     /     " + mode + "     +     PAPER OPTICS    /    A1",
        2.4,
    )
    note(
        b,
        24,
        32,
        "3.3 V only     /     Cable pads on board, JST-XH housing at transport end",
        1.5,
    )
    note(b, 24, 49, "01   /   HARNESS", 1.45)
    note(b, 97, 49, "02   /   OPTICS", 1.45)
    if digital:
        note(b, 170, 49, "03   /   LIGHT THRESHOLD", 1.45)
        note(
            b,
            24,
            155,
            "Active low with 10k pull-up at transport input. Verify polarity, paper contrast and timing before use.",
        )
    elif analog:
        note(
            b,
            24,
            155,
            "GP26 analogue input only. Characterise single, double and empty path with the matching transmitter.",
        )
    else:
        note(
            b,
            24,
            155,
            "Aim D1 at Q1 on a separate receiver. Mask oblique paths and keep out of direct sunlight.",
        )
    for d in (1, 2):
        x, y = w - 8, 3 if d == 1 else 11
        from circuit import mechanical

        b.add(
            "H" + str(d),
            Part("M2 clearance", "MountingHole:MountingHole_2.2mm_M2"),
            x,
            y,
            0,
            [],
            (mechanical(), 39 + 26 * (d - 1), 133),
        )

    def r(n, value, x, y, a, nets, position):
        code, mpn = R[value]
        b.add(
            "R" + str(n),
            Part(value, "Resistor_SMD:R_0603_1608Metric", code, mpn),
            x,
            y,
            a,
            nets,
            (passive("R"), *position),
        )

    nets = [G, V] + ([] if tx else [S if analog else O])
    fp = f"Connector_Wire:SolderWire-0.127sqmm_1x0{len(nets)}_P3.7mm_D0.48mm_OD1mm"
    b.add(
        "J1",
        Part("To XH " + str(len(nets)), fp),
        w - 2.7,
        5.15 if tx else 3.3,
        -90,
        nets,
        (connector("HARNESS", nets, source=(1, 2), width=20.32), 54, 73),
    )
    b.items["J1"].Models().clear()
    for n, net in enumerate(nets):
        legend = {G: "G", V: "3V", S: "A", O: "S"}[net]
        b.text(w - 5.25, (5.15 if tx else 3.3) + 3.7 * n, legend, 0.74)
    b.text(w / 2, 7, f"OP / {mode} A1", 0.93, back=True)

    def gnd(node, x, y):
        b.route(G, node, (x, y))
        b.via(G, (x, y))

    if tx or mirror:
        y = 7 if tx else 8.8
        b.add(
            "D1",
            Part(
                "VSMB1940X01",
                LED,
                "C3151600",
                "VSMB1940X01",
                "https://www.vishay.com/docs/81933/vsmb1940.pdf",
            ),
            4,
            y,
            0,
            [G, "IR_A"],
            (passive("LED"), 115, 118),
            label=(4, y + 1.78),
        )
        r(6, "150R", 8 if tx else 6.5, y if tx else 11.85, 0, ["IR_A", V], (115, 133))
        b.route("IR_A", "D1.2", *(() if tx else ((5.675, 9.5375),)), "R6.1")
        gnd("D1.1", 1.95, y)
    if not tx:
        y = 5.2 if mirror else 7
        b.add(
            "Q1",
            Part(
                "TEMT7100X01",
                LED,
                "C144928",
                "TEMT7100X01",
                "https://www.vishay.com/docs/81770/temt7100x01.pdf",
            ),
            4,
            y,
            0,
            [G, S],
            (
                chip("PHOTO", [(1, "E", "passive")], [(2, "C", "passive")], 10.16, "Q"),
                115,
                68,
            ),
            label=(4, y - 1.8),
        )
        gnd("Q1.1", 1.95, y)
        gain = "10k" if mirror or analog else "1M"
        for i, net in enumerate([S, T] if mirror else [T, S]):
            if net == T and analog:
                continue
            upper = not i
            a = -90 if upper else 90
            sy = 4.35 if upper else 9.65
            k = 1 if net == S else 3
            sx = 115 if net == S else 193
            r(k, gain if net == S else "20k", 9, sy, a, [V, net], (sx, 85))
            r(k + 1, gain if net == S else "10k", 11, sy, a, [G, net], (sx, 100))
            gnd(f"R{k + 1}.1", 11, 2.32 if upper else 11.68)
            b.route(net, f"R{k}.2", f"R{k + 1}.2")
        if mirror:
            b.route(S, "Q1.2", (8.975, 5.2), "R1.2")
        else:
            b.route(S, "Q1.2", (6.425, 7), (8.25, 8.825), "R1.2")
    if digital:
        inp, inv = (S, T) if mirror else (T, S)
        cmp = chip(
            "LMV331",
            [(1, "IN+", "input"), (3, "IN-", "input"), (2, G, "power_in")],
            [(5, V, "power_in"), None, (4, "OUT", "open_collector")],
        )
        b.add(
            "U1",
            Part(
                "LMV331IDBVR",
                "Package_TO_SOT_SMD:SOT-23-5",
                "C34731",
                "LMV331IDBVR",
                "https://www.ti.com/lit/ds/symlink/lmv331.pdf",
            ),
            14.5,
            7,
            0,
            [inp, G, inv, O, V],
            (cmp, 237, 68),
            label=(14.5, 4.59),
        )
        b.add(
            "C1",
            Part("100n", "Capacitor_SMD:C_0603_1608Metric", "C1591", "CL10B104KB8NNNC"),
            14.85,
            2.7,
            180,
            [V, G],
            (passive("C"), 46, 100),
        )
        r(5, "470k", 14.9, 11.5, 0, [inp, O], (193, 118))
        gnd("U1.2", 12.22, 7)
        gnd("C1.2", 12.95, 2.7)
        b.route(V, "C1.1", (15.625, 6.05), "U1.5")
        b.route(inp, "R2.2" if mirror else "R4.2", (12.4875, 5.175), "U1.1")
        b.route(inv, "R4.2" if mirror else "R2.2", (12.4875, 8.825), "U1.3")
        b.route(inp, "U1.1", (14, 6.05), (14.5, 6.55), (14.5, 10.95), "R5.1", width=0.2)
        b.route(O, "U1.4", (15.6375, 11.5), "R5.2")
        b.route(O, "U1.4", (20.7, 7.95), (23.45, 10.7), "J1.3")
    if analog:
        b.route(S, "R2.2", (19.65, 8.825), (21.525, 10.7), "J1.3")
        b.text(14.2, 5.7, "ADC", 0.9)
    b.text(4.7, 1.55, mode, 0.84)
    for ref, (sym, x, y) in b.models.items():
        b.models[ref] = (sym, round(x / 1.27) * 1.27, round(y / 1.27) * 1.27)
    b.plane(V, F)
    b.plane(G, B)
    b.save()


if __name__ == "__main__":
    for key in ("tx", "rx", "analog", "reflect"):
        paper("paper-" + key, key.upper())
