"""Encoder switch tree. Pins from TI SCPS207H, PW package, figure 4-1."""

from pathlib import Path

from board import Board, Part, F, B
from circuit import chip, connector, mechanical, passive, note

b = Board(
    Path(__file__).parent / "mux",
    "OpenPlotter   /   Four roller channels",
    42,
    50,
    radius=2.25,
)
G, V = "GND", "+3V3"
pins = "A0 A1 RESET SD0 SC0 SD1 SC1 SD2 SC2 SD3 SC3 GND SD4 SC4 SD5 SC5 SD6 SC6 SD7 SC7 A2 SCL SDA VCC".split()
modes = {
    1: "input",
    2: "input",
    3: "input",
    12: "power_in",
    21: "input",
    22: "input",
    24: "power_in",
}
pm = [(i, k, modes.get(i, "bidirectional")) for i, k in enumerate(pins, 1)]
switch = chip("TCA9548A", pm[:12], pm[:11:-1])
b.add(
    "U1",
    Part(
        "TCA9548APWR",
        "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm",
        "C130026",
        "TCA9548APWR",
        "https://www.ti.com/lit/ds/symlink/tca9548a.pdf",
    ),
    24,
    25,
    0,
    [G, G, "RESET_N", *pins[3:11], G, *[None] * 8, G, "SCL", "SDA", V],
    (switch, 102.87, 78.74),
    label=(24, 19.4),
)
port = Part(
    "QWIIC",
    "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
    "C160404",
    "SM04B-SRSS-TB(LF)(SN)",
    "https://www.jst-mfg.com/product/pdf/eng/eSH.pdf",
)
pull = Part("4k7", "Resistor_SMD:R_0603_1608Metric", "C23162", "0603WAF4701T5E")
branch_pull = Part("2k2", "Resistor_SMD:R_0603_1608Metric", "C4190", "0603WAF2201T5E")
labels = ["GND", "3V3", "SDA", "SCL"]
b.add(
    "J1",
    port,
    38.7,
    25,
    90,
    [G, V, "SDA", "SCL"],
    (connector("INPUT", labels, source=(1, 2)), 43.18, 78.74),
    label=(38.7, 20),
)
b.add(
    "C1",
    Part("100n", "Capacitor_SMD:C_0603_1608Metric", "C14663", "CC0603KRX7R9BB104"),
    28,
    19,
    0,
    [V, G],
    (passive("C"), 43.18, 105.41),
    label=(28, 17.5),
)
b.add(
    "R9",
    pull,
    17.75,
    19.35,
    -90,
    [V, "RESET_N"],
    (passive("R"), 102.87, 105.41),
    label=(15.95, 19.75, 90),
)
for i, (x, y) in enumerate([(13, 3.5), (38, 3.5), (38, 46.5), (13, 46.5)], 1):
    b.add(
        f"H{i}",
        Part("M2.5", "MountingHole:MountingHole_2.7mm_M2.5"),
        x,
        y,
        0,
        [],
        (mechanical(), 29.21 + 12.7 * i, 152.4),
    )


def gnd(pin, x, y):
    b.via(G, (x, y))
    b.route(G, pin, (x, y), width=0.3)


for i, title in enumerate(["PICK", "SEP", "RELAY", "EXIT"]):
    y = 10 + 10 * i
    j = f"J{i + 2}"
    sy = 53.34 + 30.48 * i
    b.add(
        j,
        port,
        3.3,
        y,
        -90,
        [G, V, f"SD{i}", f"SC{i}"],
        (connector("BRANCH", labels), 243.84, sy),
        label=(3.5, y - 4.35),
    )
    b.text(8.95, y - 3.9, f"{i} {title}", 0.8)
    gnd(j + ".1", 6.75, y - 1.5)
    for side in (0, 1):
        k = 2 * i + side
        r = f"R{k + 1}"
        net = pins[3 + k]
        ry = y + (0.15 if not side else 1.85)
        b.add(
            r,
            branch_pull,
            9,
            ry + (0.825 if side else -0.825),
            90 if side else -90,
            [V, net],
            (passive("R"), 171.45, sy - 6.35 + side * 12.7),
        )
        node = "U1." + str(4 + k)
        ty = b.nodes[node][1]
        path = [j + "." + str(3 + side), (7.35, y + 0.5 + side), (7.7, ry), r + ".2"]
        if i == 0 or i == 3:
            direction = 1 if i == 0 else -1
            vx = (14 - 1.1 * side) if i == 0 else (12.9 + 1.1 * side)
            stop = 17.65
            path.extend(
                [
                    (vx - 1, ry),
                    (vx, ry + direction),
                    (vx, ty - direction * (stop - vx)),
                    (stop, ty),
                ]
            )
        else:
            path.extend([(17.65 - abs(ty - ry), ry), (17.65, ty)])
        b.route(net, *path, node, width=0.2)
b.route(G, "U1.1", "U1.2")
gnd("U1.1", 19.5, 21.425)
gnd("U1.12", 22.7, 28.575)
gnd("U1.21", 28.65, 23.375)
gnd("C1.2", 30, 19)
gnd("J1.1", 35.15, 26.5)
b.route("RESET_N", "R9.2", (17.75, 20.8), (19.675, 22.725), "U1.3", width=0.2)
b.route(V, "C1.1", (27.225, 21.3375), "U1.24", width=0.32)
b.route("SDA", "U1.23", (30.5, 22.075), (32.925, 24.5), "J1.3")
p, q = (25.45, 22.725), (33.5, 22.6)
b.route("SCL", "U1.22", p, width=0.2)
b.via("SCL", p)
b.route("SCL", p, (25.575, 22.6), q, layer=B)
b.via("SCL", q)
b.route("SCL", q, (34.4, 23.5), "J1.4")
b.plane(G, B)
b.plane(V, F)
b.text(25.5, 6, "OpenPlotter", 1.5)
b.text(25.5, 9, "ENCODER SWITCH")
b.text(25.5, 12, "0x70   /   3V3")
b.text(38.5, 30, "IN")
b.text(25.5, 40, "MUX     A1", 1.3)
b.text(23, 24, "ONE SENSOR PER CHANNEL", 1, back=True)
b.text(23, 27, "GND   3V3   SDA   SCL", 0.9, back=True)
note(b, 25, 23, "OPENPLOTTER    /    FOUR SHAFT INPUTS     +     0x70", 2.4)
note(b, 25, 34, "01     /     3.3 V FROM TRANSPORT", 1.5)
note(b, 151, 34, "02     /     PICKUP     SEPARATOR     TRANSFER     EXIT", 1.5)
note(b, 26, 124, "Addr pins low. Upstream pull-ups on transport board.")
note(b, 26, 131, "Use only one of 0x01, 02, 04, 08 at a time. Finish with STOP.")
note(b, 26, 138, "Leave channels 4 to 7 disconnected and disabled.")
b.save()
