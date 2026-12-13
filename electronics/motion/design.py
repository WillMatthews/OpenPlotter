"""OpenPlotter A3 motion board. Front edge at y=70 in these layout coordinates."""

from pathlib import Path
import parts as p
from board import Board, Part
from circuit import chip, connector, mechanical, note, passive

ROOT = Path(__file__).parent
G, V, M, L = "GND", "V3V3", "VM", "V5"
b = Board(
    ROOT / "motion",
    "OpenPlotter   /   A4 motion and pen lift",
    90,
    70,
    layers=4,
    paper="A2",
    radius=2,
)
b.revision = "A3"


def at(model, x, y):
    return model, round(x / 1.27) * 1.27, round(y / 1.27) * 1.27


def part(ref, device, x, y, a, nets, sx, sy, label=None):
    sym = (
        "CP" if device in (p.BULK, p.RESERVOIR) else "SW" if device == p.KEY else ref[0]
    )
    b.add(ref, device, x, y, a, nets, at(passive(sym), sx, sy), label=label)


def port(ref, device, name, x, y, a, nets, sx, sy, source=(), label=None):
    b.add(
        ref,
        device,
        x,
        y,
        a,
        nets,
        at(connector(name, nets, source=source, width=22.86), sx, sy),
        label=label,
    )


def ic(ref, device, name, x, y, a, names, nets, types, split, sx, sy):
    entries = [(i, k, types.get(i, "passive")) for i, k in enumerate(names.split(), 1)]
    sym = chip(
        name, entries[:split], entries[: split - 1 : -1], width=35.56, prefix=ref[0]
    )
    b.add(ref, device, x, y, a, nets, at(sym, sx, sy))


note(b, 25, 22, "OPENPLOTTER    /    MOTION CONTROL     +     A3", 2.8)
note(b, 25, 38, "01    /    WROOM-32E    +    SERVICE    /    3.3 V", 1.9)
note(b, 25, 162, "02    /    INPUTS    +    FRONT PANEL", 1.9)
note(b, 25, 235, "03    /    SEPARATE FUSED LOW-VOLTAGE INPUTS    +    POWER", 1.9)
note(b, 25, 331, "04    /    PEN SERVO    +    SERVICE NOTES", 1.9)
note(
    b,
    25,
    389,
    "Connect ground first. UART is 3.3 V only. Use separate switched motor power. Do not hot-plug motors.",
)
note(
    b,
    25,
    397,
    "Motor outputs remain energised at idle. Verify the driver current and motion direction before fitting belts.",
)
for i, (x, y) in enumerate([(4, 4), (86, 4), (86, 66), (4, 66)], 1):
    b.add(
        f"H{i}",
        Part("M2.5", "MountingHole:MountingHole_3.2mm_M3"),
        x,
        y,
        0,
        [],
        at(mechanical(), 288 + i * 24, 378),
    )
esp = "GND 3V3 EN IO36 IO39 IO34 IO35 IO32 IO33 IO25 IO26 IO27 IO14 IO12 GND IO13 NC17 NC18 NC19 NC20 NC21 NC22 IO15 IO2 IO0 IO4 IO16 IO17 IO5 IO18 IO19 NC32 IO21 RXD0 TXD0 IO22 IO23 GND EP"
espnets = [
    G,
    V,
    "RESET_N",
    None,
    None,
    "HOME_N",
    "PAUSE_N",
    "PEN_PWM",
    "LOAD_N",
    "ENN",
    "X_STEP",
    "X_DIR",
    "Y_STEP",
    None,
    G,
    "Y_DIR",
    *[None] * 8,
    "BOOT_N",
    None,
    "PEN_N",
    "PAPER_N",
    None,
    None,
    None,
    None,
    "STATUS",
    "RXD",
    "TXD",
    None,
    None,
    G,
    G,
]
types = {i: "power_in" for i in (1, 2, 15, 38, 39)}
types.update({i: "input" for i in (3, 6, 7, 9, 25, 27, 28, 34)})
types.update({i: "output" for i in (8, 10, 11, 12, 13, 16, 33, 35)})
ic("U1", p.ESP, "WROOM_32E", 40, 62.5, 180, esp, espnets, types, 20, 80, 87)
part("C1", p.C100, 51.5, 66.49, 0, [V, G], 163, 58)
part("C2", p.C10U, 55.75, 65, 90, [V, G], 220, 58)
part("R1", p.R10, 51.5, 63, 180, [V, "RESET_N"], 163, 78)
part("C3", p.C1U, 51.5, 64.9, 0, ["RESET_N", G], 220, 78)
part("R2", p.R10, 31.5, 47, 0, [V, "BOOT_N"], 163, 98)
part("SW1", p.KEY, 70, 64, 0, ["RESET_N", G], 220, 98)
part("SW2", p.KEY, 61, 64, 0, ["BOOT_N", G], 220, 118)
port("J9", p.XH[3], "UART", 11, 63.5, 0, [G, "TXD", "RXD"], 163, 122)
part("R3", p.R10, 55, 53, 0, [V, "ENN"], 163, 143)
part("R4", p.R10, 51.75, 55.75, 0, ["X_STEP", G], 220, 143)
part("R5", p.R10, 51.75, 52.8, 0, ["Y_STEP", G], 78, 140)
port("J5", p.XH[2], "HOME", 8, 37, 0, [G, "HOME_N"], 55, 187)
port("J6", p.XH[3], "PAPER", 7, 26.5, 0, [G, V, "PAPER_N"], 55, 211)
port(
    "J7",
    p.PANEL,
    "PANEL",
    3.3,
    51,
    -90,
    [G, V, "LOAD_N", "PAUSE_N", "PEN_N", "STATUS"],
    142,
    206,
)
part("R9", p.R10, 9, 48.5, 0, [V, "PAUSE_N"], 61, 224)
part("R6", p.R10, 16, 37, -90, [V, "HOME_N"], 143, 181)
part("C4", p.C100, 18, 37, -90, [G, "HOME_N"], 219, 181)
part("R7", p.R10, 17.5, 26.5, 90, [V, "PAPER_N"], 219, 202)
part("C5", p.C100, 19.5, 26.5, 90, [V, G], 219, 220)
port("J1", p.TERM, "MOTOR_IN", 17, 5.6, 180, ["RAW12", G], 55, 261, (1, 2))
port("J2", p.TERM, "LOGIC_IN", 54.5, 5.6, 180, ["RAW5", G], 55, 294, (1,))
for i, (x, y, a, raw, supply) in enumerate(
    [(14, 14, 90, "RAW12", M), (52, 14, 90, "RAW5", L)], 1
):
    ic(
        f"Q{i}",
        p.MOS,
        "AO4407A",
        x,
        y,
        a,
        "S S S G D D D D",
        [supply] * 3 + [G] + [raw] * 4,
        {1: "power_out", 5: "power_in"},
        4,
        134,
        228 + 33 * i,
    )
part("D1", p.TVS, 20.7, 15.1, 90, [M, G], 216, 252)
ic(
    "U4",
    p.LDO,
    "AP7361C",
    60,
    46,
    90,
    "IN GND OUT",
    [L, G, V],
    {1: "power_in", 2: "power_in", 3: "power_out"},
    2,
    215,
    275,
)
part("C6", p.C10U, 54, 47.5, 90, [L, G], 186, 297)
part("C7", p.C10U, 66, 47.5, 90, [V, G], 231, 297)
part("C8", p.RESERVOIR, 82, 58, 180, [L, G], 56, 317)
ic(
    "U5",
    p.BUFFER,
    "AHCT1G125",
    73,
    34,
    0,
    "OE_N A GND Y VCC",
    [G, "PEN_PWM", G, "SERVO_OUT", L],
    {1: "input", 2: "input", 3: "power_in", 4: "output", 5: "power_in"},
    3,
    62,
    359,
)
part("R8", p.R10, 68.5, 34, -90, ["PEN_PWM", G], 136, 350)
part("C9", p.C100, 74, 30.7, 180, [L, G], 136, 371)
port("J8", p.SERVO, "PEN", 81, 34, 90, [G, L, "SERVO_OUT"], 215, 360)


def driver(index, axis, x):
    y = 20
    sx = 316
    sy = 88 + index * 163
    note(
        b,
        274,
        sy - 50,
        f"0{index + 5}    /    {axis} AXIS    +    STANDALONE    /    16 MICROSTEPS",
        1.9,
    )
    names = "OB2 ENN GND CPO CPI VCP SPREAD 5VOUT MS1 MS2 DIAG INDEX CLK PDN_UART VCC_IO STEP VREF GND DIR STDBY OA2 VS BRA OA1 NC OB1 BRB VS EP"

    def n(sig):
        return axis + "_" + sig

    nets = [
        n("B2"),
        "ENN",
        G,
        n("CPO"),
        n("CPI"),
        n("VCP"),
        V,
        n("REG"),
        V,
        V,
        None,
        None,
        G,
        G,
        V,
        n("STEP"),
        n("REF"),
        G,
        n("DIR"),
        G,
        n("A2"),
        M,
        n("BRA"),
        n("A1"),
        None,
        n("B1"),
        n("BRB"),
        M,
        G,
    ]
    types = {i: "power_in" for i in (3, 15, 18, 22, 28, 29)}
    types.update({i: "input" for i in (2, 7, 9, 10, 13, 16, 17, 19, 20)})
    types.update({i: "output" for i in (1, 11, 12, 21, 24, 26)})
    types[8] = "power_out"
    u = f"U{2 + index}"
    j = f"J{3 + index}"
    ic(u, p.DRIVER, "TMC2209", x, y, 0, names, nets, types, 14, sx, sy)
    port(
        j,
        p.XH[4],
        axis + "_MOTOR",
        x - 3.75,
        6,
        0,
        [n(i) for i in ("B2", "B1", "A1", "A2")],
        525,
        sy,
    )

    # C10-17 on X, C20-27 on Y. Suffixes match across stages.
    def c(k, device, dx, dy, angle, a, b):
        part(
            f"C{10 + 10 * index + k}",
            device,
            x + dx,
            y + dy,
            angle,
            [a, b],
            396 + 60 * (k // 4),
            sy - 20 + 20 * (k % 4),
        )

    def r(k, device, dx, dy, angle, a, b):
        part(
            f"R{10 + 10 * index + k}",
            device,
            x + dx,
            y + dy,
            angle,
            [a, b],
            299 + 69 * k,
            sy + 69,
        )

    c(0, p.C22, -5.3, 0.27, -90, n("CPO"), n("CPI"))
    c(1, p.C100, -5.3, 3.7, -90, n("VCP"), M)
    c(2, p.C2U, -2.5, 4.35, 180, n("REG"), G)
    c(3, p.C100, -4.6, -4.45, 180, M, G)
    c(4, p.C100, 4.6, -4.45, 0, M, G)
    c(5, p.C100, 4.7, 3.75, 0, V, G)
    c(6, p.BULK, 12.1 if not index else 14, -13.5 if not index else -7, 90, M, G)
    c(7, p.C100, 10.5, 1.8, 0, n("REF"), G)
    r(0, p.SHUNT, 1.9, -6.25, -90, G, n("BRA"))
    r(1, p.SHUNT, -1.9, -6.25, -90, G, n("BRB"))
    r(2, p.R10, 7.5, 5.5, -90, n("REF"), n("REG"))
    r(3, p.R8, 10.5, 4.3, 0, n("REF"), G)
    note(
        b,
        288,
        sy + 87,
        "SPREAD, MS1 and MS2 high. PDN low. VREF divider from local 5VOUT, 300 mΩ sense resistors.",
    )


for i, (axis, x) in enumerate([("X", 29.8), ("Y", 65.5)]):
    driver(i, axis, x)

if __name__ == "__main__":
    # Same nominal package envelope. Library 9 has no 3.7 mm EP model.
    for ref in ("U2", "U3"):
        shape = b.items[ref].Models()[0]
        shape.m_Filename = shape.m_Filename.replace("VQFN-28", "QFN-28").replace(
            "EP3.7x3.7", "EP3.35x3.35"
        )
        b.items[ref].Models()[0] = shape
    from layout import layout

    layout(b)
    b.save()
