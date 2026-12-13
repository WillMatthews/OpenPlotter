"""Four identical pickup boards, one per monitored roller."""

from pathlib import Path

from board import Board, Part, F, B
from circuit import chip, connector, mechanical, passive, note

b = Board(
    Path(__file__).parent / "angle",
    "Roller feedback  /  AS5600",
    25.4,
    17.78,
    radius=2.54,
)
sensor = chip(
    "AS5600",
    [
        (1, "VDD5V", "power_in"),
        (2, "VDD3V3", "power_in"),
        (3, "OUT", "output"),
        (4, "GND", "power_in"),
    ],
    [
        (8, "DIR", "input"),
        (7, "SCL", "input"),
        (6, "SDA", "bidirectional"),
        (5, "PGO", "input"),
    ],
    width=22.86,
)
b.add(
    "U1",
    Part(
        "AS5600",
        "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
        "C499458",
        "AS5600-ASOT",
        "https://cdn-learn.adafruit.com/assets/assets/000/138/130/original/Magnetic_Rotary_Position_Sensor_AS5600_Datasheet.pdf",
    ),
    12.7,
    8.89,
    0,
    ["+3V3", "+3V3", None, "GND", None, "SDA", "SCL", "GND"],
    (sensor, 127, 80.01),
    label=(12.7, 4.5),
)
b.add(
    "J1",
    Part(
        "QWIIC",
        "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
        "C160404",
        "SM04B-SRSS-TB(LF)(SN)",
        "https://www.jst-mfg.com/product/pdf/eng/eSH.pdf",
    ),
    22.1,
    8.89,
    90,
    ["GND", "+3V3", "SDA", "SCL"],
    (connector("QWIIC", ["GND", "3V3", "SDA", "SCL"], source=(1, 2)), 210.82, 80.01),
    label=(18.5, 6.05, 90),
)
b.add(
    "C1",
    Part("100n 50V", "Capacitor_SMD:C_0603_1608Metric", "C14663", "CC0603KRX7R9BB104"),
    7.5,
    7.62,
    -90,
    ["+3V3", "GND"],
    (passive("C"), 60.96, 80.01),
    label=(7.5, 5.25, 90),
)
for i, (x, y) in enumerate(
    [(2.54, 2.54), (22.86, 2.54), (22.86, 15.24), (2.54, 15.24)], 1
):
    b.add(
        f"H{i}",
        Part("M2", "MountingHole:MountingHole_2.2mm_M2"),
        x,
        y,
        0,
        [],
        (mechanical(), 50.8 + 15.24 * i, 134.62),
    )
note(b, 35, 32, "01    /    ROLLER ANGLE      +3V3     •     0x36", 2.2)
note(
    b,
    35,
    46,
    "Join both VDD pins at 3.3 V. Keep C1 next to the sensor. DIR is low. Leave PGO and OUT open.",
)
note(
    b,
    35,
    53,
    "One sensor per switch channel. Pull-ups live on the switch board. No permanent programming.",
)
note(b, 35, 114, "02    /    FIXING      M2     •     20.32 × 12.70 mm centres", 2.2)
note(b, 133, 134, "Align the package centre to the shaft axis.")
b.route("SDA", "U1.6", (16.4, 9.525), (17.535, 8.39), "J1.3")
b.route("SCL", "U1.7", (16.4, 8.255), (17.265, 7.39), "J1.4")
b.route(
    "+3V3",
    "J1.2",
    (18.4, 9.39),
    (16.9, 10.89),
    (16.9, 11.55),
    (16.25, 12.2),
    (13.65, 12.2),
    (12.3, 10.85),
    (12.3, 8.705),
    (11.85, 8.255),
    "U1.2",
    "U1.1",
    (7.755, 6.985),
    "C1.1",
    width=0.35,
)
for pin, p in [
    ("C1.2", (7.5, 9.75)),
    ("U1.4", (8.55, 10.795)),
    ("U1.8", (16.85, 6.45)),
    ("J1.1", (18.75, 10.39)),
]:
    b.via("GND", p)
    b.route("GND", pin, p, width=0.3)
for layer in (F, B):
    b.plane("GND", layer)
b.text(12.7, 15.7, "ANGLE  A1")
b.text(12.7, 2.25, "OpenPlotter")
b.text(12.7, 3.6, "AS5600  3V3", back=True)
b.text(12.7, 14.2, "G  +  D  C", back=True)
for a, t in [((9.45, 8.89), (15.95, 8.89)), ((12.7, 5.64), (12.7, 12.14))]:
    import pcbnew

    b.line(a, t, pcbnew.B_SilkS)
b.save()
