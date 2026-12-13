"""Transport board Rev A2. Coordinates in mm, front USB at bottom edge."""

from dataclasses import dataclass

G = "GND"
V = "V3V3"
A = "ACT_5V1"
SO = "Package_SO:"
XH = "Connector_JST:JST_XH_B{n}B-XH-A_1x0{n}_P2.50mm_Vertical"
TERM = "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm"
SOCKET = "Connector_PinSocket_2.54mm:PinSocket_1x20_P2.54mm_Vertical"
SERVO = "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical"
DRIVER = SO + "HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm"
QWIIC = "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"
LOCAL = {
    TERM: ("KF301-5.0-2P", 1.3, 1.4),
    SOCKET: ("HCTL_PM254-1-20-Z-8.5", 1.0, 1.1),
    SERVO: ("HCTL_PZ254-1-03-Z-8.5", 1.0, 1.1),
}
PARTS = {}
HOLES = ((5, 5), (111, 5), (5, 80), (111, 80))
RES = {
    "10k": ("0603WAF1002T5E", "C25804"),
    "2k2": ("0603WAF2201T5E", "C4190"),
    "1k": ("0603WAF1001T5E", "C21190"),
    "0R20": ("RL1206FR-7W0R2L", "C136988"),
}
CAP = {
    "100n": ("CC0603KRX7R9BB104", "C14663", "0603_1608"),
    "10n": ("0603B103K500NT", "C57112", "0603_1608"),
    "2u2": ("CL21B225KOFNNNE", "C28234", "0805_2012"),
    "10u": ("CL31B106KAHNNNE", "C14860", "1206_3216"),
    "470u": ("16SEV470M8X10.5", "C108859", ""),
}


@dataclass
class Part:
    ref: str
    value: str
    mpn: str
    code: str
    fp: str
    x: float
    y: float
    angle: int
    nets: tuple
    pins: tuple
    sch: tuple
    kind: str
    types: tuple = ()

    def __post_init__(self):
        assert self.ref not in PARTS
        if not self.pins:
            self.pins = tuple(str(i + 1) for i in range(len(self.nets)))
        if not self.types:
            self.types = ("passive",) * len(self.nets)
        assert len(self.nets) == len(self.pins) == len(self.types), self.ref
        PARTS[self.ref] = self


def r(num, value, x, y, angle, nets, sch):
    size = "1206_3216" if value == "0R20" else "0603_1608"
    Part(
        f"R{num}",
        value,
        *RES[value],
        f"Resistor_SMD:R_{size}Metric",
        x,
        y,
        angle,
        nets,
        (),
        sch,
        "R",
    )


def c(num, value, x, y, angle, nets, sch):
    mpn, code, size = CAP[value]
    fp = f"Capacitor_SMD:C_{size}Metric" if size else "Capacitor_SMD:CP_Elec_8x10.5"
    Part(
        f"C{num}",
        value,
        mpn,
        code,
        fp,
        x,
        y,
        angle,
        nets,
        (),
        sch,
        "C" if size else "CP",
    )


def j(num, name, x, y, angle, nets, sch, pins=(), fp=None):
    n = len(nets)
    if fp == SERVO:
        mpn, code = "PZ254-1-03-Z-8.5", "C2894926"
    elif fp == SOCKET:
        mpn, code = "PM254-1-20-Z-8.5", "C2897383"
    elif fp == TERM:
        mpn, code = "KF301-5.0-2P", "C474881"
    elif fp == QWIIC:
        mpn, code = "SM04B-SRSS-TB(LF)(SN)", "C160404"
    else:
        fp = XH.format(n=n)
        mpn, code = f"B{n}B-XH-A(LF)(SN)", {2: "C158012", 3: "C144394", 4: "C144395"}[n]
    if fp in LOCAL:
        fp = "Transport:" + LOCAL[fp][0]
    Part(f"J{num}", name, mpn, code, fp, x, y, angle, nets, pins, sch, "J")


# J1 pin 1 is the Pico's pin 1 (front right). J2 pin 1 is its pin 21 (rear left).
gp = [
    "PICK",
    "",
    "SEPARATE",
    "",
    "RELAY",
    "",
    "EXIT",
    "",
    "LIFT_R",
    "LIFT_E",
    "WING_L",
    "WING_R",
    "GRIP",
    "ENABLE",
    "FLT_A",
    "FLT_B",
    "EDGE_L",
    "EDGE_R",
    "EXIT_BEAM",
    "DROP",
    "SDA",
    "SCL",
    "INDEX",
]
p1 = [
    gp[i] if i is not None else G
    for i in [
        0,
        1,
        None,
        2,
        3,
        4,
        5,
        None,
        6,
        7,
        8,
        9,
        None,
        10,
        11,
        12,
        13,
        None,
        14,
        15,
    ]
]
p2 = [
    *gp[16:18],
    G,
    *gp[18:22],
    G,
    gp[22],
    "",
    "THICK",
    "PAD",
    G,
    "AT_RELAY",
    "",
    V,
    "",
    G,
    "VSYS",
    "",
]
j(
    1,
    "PICO WH 1-20",
    68.89,
    83.45,
    180,
    p1,
    (62, 87),
    [
        "GP0",
        "GP1",
        "GND",
        "GP2",
        "GP3",
        "GP4",
        "GP5",
        "GND",
        "GP6",
        "GP7",
        "GP8",
        "GP9",
        "GND",
        "GP10",
        "GP11",
        "GP12",
        "GP13",
        "GND",
        "GP14",
        "GP15",
    ],
    SOCKET,
)
j(
    2,
    "PICO WH 21-40",
    51.11,
    35.19,
    0,
    p2,
    (188, 87),
    [
        "GP16",
        "GP17",
        "GND",
        "GP18",
        "GP19",
        "GP20",
        "GP21",
        "GND",
        "GP22",
        "RUN",
        "GP26",
        "GP27",
        "AGND",
        "GP28",
        "ADCREF",
        "3V3",
        "REG_EN",
        "GND",
        "VSYS",
        "VBUS",
    ],
    SOCKET,
)
# Power: raw into PMOS drain, gate at ground. Independent logic OR diode.
j(3, "ACTUATORS", 95.7, 5.4, 180, ["RAW_5V1", G], (48, 160), ["+", "RETURN"], TERM)
j(4, "LOGIC", 35, 79, 0, [G, "LOGIC_IN"], (48, 199), ["RETURN", "+"])
Part(
    "Q1",
    "AO4407A",
    "AO4407A",
    "C16072",
    SO + "SOIC-8_3.9x4.9mm_P1.27mm",
    94,
    15,
    90,
    [A, A, A, G] + ["RAW_5V1"] * 4,
    list("SSSGDDDD"),
    (110, 160),
    "IC",
)
Part(
    "D1",
    "SS14",
    "SS14",
    "C2480",
    "Diode_SMD:D_SMA",
    44.5,
    79,
    180,
    ["VSYS", "LOGIC_IN"],
    ["K", "A"],
    (110, 199),
    "D",
)
c(1, "470u", 82, 7.5, 90, [A, G], (172, 156))
c(2, "470u", 104.5, 16.8, 180, [A, G], (172, 170))
c(3, "10u", 45, 74.5, 180, ["VSYS", G], (172, 199))
c(4, "100n", 45, 69, 180, [V, G], (172, 211))
# Sensors. Signals are active low except conditioned analog and seat interface.
slow = [
    "STOCK",
    "R_UP",
    "R_DOWN",
    "E_UP",
    "E_DOWN",
    "LEFT_OP",
    "LEFT_CL",
    "STOP_OK",
    "RIGHT_OP",
    "RIGHT_CL",
    "GL_UP",
    "GL_DOWN",
    "GR_UP",
    "GR_DOWN",
]
tca = ["", G, G, *slow[:8], G, *slow[8:], "SPARE16", "SPARE17", G, "SCL", "SDA", V]
names = [
    "nINT",
    "A1",
    "A2",
    "P00",
    "P01",
    "P02",
    "P03",
    "P04",
    "P05",
    "P06",
    "P07",
    "GND",
    "P10",
    "P11",
    "P12",
    "P13",
    "P14",
    "P15",
    "P16",
    "P17",
    "A0",
    "SCL",
    "SDA",
    "VCC",
]
Part(
    "U1",
    "TCA9535PWR",
    "TCA9535PWR",
    "C130204",
    SO + "TSSOP-24_4.4x7.8mm_P0.65mm",
    25,
    43,
    0,
    tca,
    names,
    (288, 96),
    "IC",
    ["open_collector", "input", "input"]
    + ["bidirectional"] * 8
    + ["power_in"]
    + ["bidirectional"] * 8
    + ["input", "input", "bidirectional", "power_in"],
)
c(5, "100n", 31.5, 39.4, 0, [V, G], (288, 128))
r(1, "2k2", 33, 42, 0, ["SDA", V], (288, 140))
r(2, "2k2", 33, 44, 0, ["SCL", V], (288, 152))
# TI TCA9535 pin table footnote 1, reserved ports idle high.
r(50, "10k", 23, 37, 180, ["SPARE16", V], (288, 164))
r(51, "10k", 23, 35, 180, ["SPARE17", V], (288, 176))
j(
    5,
    "QWIIC",
    3.4,
    68,
    -90,
    [G, V, "SDA", "SCL", G],
    (288, 196),
    ["GND", "3V3", "DATA", "CLOCK", "SHELL"],
    QWIIC,
)
# Analogue input is a conditioned 0..3.3 V signal. Filter close to GP26.
j(6, "THICK", 36, 58, 0, [G, V, "ADC_IN"], (288, 229))
r(3, "1k", 45.7, 60.6, 0, ["ADC_IN", "THICK"], (288, 246))
c(6, "10n", 45.7, 63, 180, ["THICK", G], (288, 260))
j(
    7,
    "SEAT",
    61,
    16,
    0,
    [G, V, "SEAT_DT", "SEAT_CLK"],
    (287, 283),
    ["GND", "3V3", "DATA", "CLK"],
)
r(4, "1k", 64.5, 21, 180, ["SEAT_DT", "WING_L"], (288, 302))
r(5, "1k", 69, 21, 180, ["SEAT_CLK", "WING_R"], (288, 316))
# Expander switches. LEFT_OP, LEFT_CL become pocket fit and stack clear.
for i, (label, idx) in enumerate(
    [
        ("RELAY", 1),
        ("EXIT", 3),
        ("LEFT", 5),
        ("RIGHT", 8),
        ("GRIT_L", 10),
        ("GRIT_R", 12),
    ]
):
    x, y, angle = (5, 12 + 11 * i, -90) if i < 5 else (12, 69, 0)
    j(8 + i, label, x, y, angle, [G, *slow[idx : idx + 2]], (369, 46 + 22 * i))
j(14, "STOP", 14, 56, 0, [G, "STOP_OK"], (369, 178))
j(15, "INDEX", 35, 51, 0, [G, "INDEX"], (369, 200))
for i, net in enumerate(slow + ["INDEX"]):
    if i < 8:
        x, y = 15, 27 + 3 * i
    else:
        x, y = 38, 27 + 3 * (i - 8)
    r(10 + i, "10k", x, y, 0 if i < 8 else 180, [V, net], (439, 44 + 12 * i))
for i, net in enumerate(
    ["STOCK", "EDGE_L", "EDGE_R", "EXIT_BEAM", "DROP", "PAD", "AT_RELAY"]
):
    x, y = (12 + 11.4 * i, 5.1) if i < 6 else (46, 16)
    j(16 + i, net, x, y, 0, [G, V, net], (518, 46 + 25 * i))
    r(25 + i, "10k", x + 4, y + 5.55, 0, [V, net], (518, 58 + 25 * i))
# STOCK already has R10 on the TCA side.
del PARTS["R25"]
for i in range(3):
    j(
        23 + i,
        "IR TX " + str(i + 1),
        13.4 if i == 0 else 12 + 11 * i,
        16,
        0,
        [G, V],
        (369, 223 + 15 * i),
    )
# Motor drivers, outputs face right. M1 and M2 share U2.
for k, y in enumerate([43, 64]):
    sy = 256 + 78 * k
    m = ["PICK", "SEPARATE"] if not k else ["RELAY", "EXIT"]
    a, b = m
    nets = [
        "ENABLE",
        a + "_A",
        a + "_S",
        a + "_B",
        b + "_B",
        b + "_S",
        b + "_A",
        "FLT_" + "AB"[k],
        b,
        G,
        "VCP" + str(k),
        A,
        G,
        "VINT" + str(k),
        G,
        a,
        G,
    ]
    pins = [
        "nSLEEP",
        "AOUT1",
        "AISEN",
        "AOUT2",
        "BOUT2",
        "BISEN",
        "BOUT1",
        "nFAULT",
        "BIN1",
        "BIN2",
        "VCP",
        "VM",
        "GND",
        "VINT",
        "AIN2",
        "AIN1",
        "EP",
    ]
    Part(
        f"U{k + 2}",
        "DRV8833PWPR",
        "DRV8833PWPR",
        "C50506",
        DRIVER,
        96,
        y,
        180,
        nets,
        pins,
        (64, sy),
        "IC",
        [
            "input",
            "output",
            "passive",
            "output",
            "output",
            "passive",
            "output",
            "open_collector",
            "input",
            "input",
            "passive",
            "power_in",
            "power_in",
            "passive",
            "input",
            "input",
            "passive",
        ],
    )
    for n, sgn in enumerate([1, -1]):
        name = m[n]
        j(
            26 + 2 * k + n,
            name,
            111,
            y + sgn * 6.5,
            sgn * 90,
            [name + "_A", name + "_B"],
            (137, sy - 21 + 14 * n),
        )
        r(
            32 + 2 * k + n,
            "0R20",
            104.4,
            y + sgn * 2.15,
            0,
            [name + "_S", G],
            (202, sy - 21 + 14 * n),
        )
    r(36 + k, "10k", 72, y - 3, 90, ["FLT_" + "AB"[k], V], (137, sy + 7))
    c(10 + 3 * k, "10n", 90.5, y - 1.1, 90, [A, "VCP" + str(k)], (202, sy + 7))
    c(11 + 3 * k, "2u2", 90.5, y + 2.65, -90, ["VINT" + str(k), G], (137, sy + 21))
    for offset in range(2):
        c(
            12 + k * 3 if not offset else 16 + k,
            "10u",
            87 - offset * 2.7,
            y,
            -90,
            [A, G],
            (202 if not offset else 137, sy + 21 + offset * 12),
        )
    c(18 + k, "470u", 96, y + 9, 0, [A, G], (202, sy + 33))
# 5 V logic translator uses TTL thresholds. ENABLE gates both OE pins.
sv = ["LIFT_R", "LIFT_E", "WING_L", "WING_R", "GRIP"]
nets = [
    "DISABLE",
    *sv,
    G,
    G,
    G,
    G,
    "",
    "",
    "",
    *[n + "_5" for n in reversed(sv)],
    "DISABLE",
    A,
]
Part(
    "U4",
    "74AHCT541PW",
    "74AHCT541PW",
    "C54411090",
    SO + "TSSOP-20_4.4x6.5mm_P0.65mm",
    86,
    27,
    0,
    nets,
    [
        "nOE0",
        "A0",
        "A1",
        "A2",
        "A3",
        "A4",
        "A5",
        "A6",
        "A7",
        "GND",
        "Y7",
        "Y6",
        "Y5",
        "Y4",
        "Y3",
        "Y2",
        "Y1",
        "Y0",
        "nOE1",
        "VCC",
    ],
    (361, 317),
    "IC",
    ["input"] * 9 + ["power_in"] + ["tri_state"] * 8 + ["input", "power_in"],
)
c(7, "100n", 91.75, 23, 0, [A, G], (359, 360))
Part(
    "Q2",
    "2N7002",
    "2N7002",
    "C8545",
    "Package_TO_SOT_SMD:SOT-23",
    78.5,
    23,
    0,
    ["ENABLE", G, "DISABLE"],
    ["G", "S", "D"],
    (287, 343),
    "IC",
)
r(38, "10k", 78.5, 18, 0, [A, "DISABLE"], (288, 362))
r(39, "10k", 75, 35, 0, ["ENABLE", G], (288, 376))
for n, net in enumerate(sv):
    r(40 + n, "10k", 78.5, 27 + n * 2, 180, [net, G], (430, 260 + 22 * n))
    r(
        45 + n,
        "1k",
        93.3,
        25.5 + n * 2,
        0,
        [net + "_5", net + "_OUT"],
        (430, 271 + 22 * n),
    )
    j(
        30 + n,
        net,
        96.8 + 3.8 * n,
        25,
        0,
        [G, A, net + "_OUT"],
        (510, 267 + 22 * n),
        ["GND", "+5V1", "PWM"],
        SERVO,
    )
