"""Generate the two-layer, top-only 3.3 V OpenPlotter key panel in KiCad 9."""

import sys
from pathlib import Path

import dimensions as d

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from board import B, Board, Part
from circuit import connector, mechanical, note, passive

PINOUT = ("GND", "3V3", "LOAD_N", "PAUSE_N", "PEN_N", "STATUS")
LED = Part(
    "Green",
    "LED_SMD:LED_0805_2012Metric",
    "C2297",
    "KT-0805G",
    "https://www.lcsc.com/product-detail/C2297.html",
)
SW = Part(
    "B3U-1000P",
    "Button_Switch_SMD:SW_SPST_B3U-1000P",
    "C231329",
    "B3U-1000P",
    "https://components.omron.com/system/files/2023-01/datasheet_pdf/A162-E1.pdf",
)
PORT = Part(
    "SM06B-SRSS-TB",
    "Connector_JST:JST_SH_SM06B-SRSS-TB_1x06-1MP_P1.00mm_Horizontal",
    "C160405",
    "SM06B-SRSS-TB(LF)(SN)",
    "https://www.jst-mfg.com/product/pdf/eng/eSH.pdf",
)
MOUNT = Part("M2", "MountingHole:MountingHole_2.2mm_M2")
PULL = Part(
    "10k",
    "Resistor_SMD:R_0603_1608Metric",
    "C25804",
    "0603WAF1002T5E",
    "https://www.lcsc.com/product-detail/C25804.html",
)
LIMIT = Part(
    "1k",
    "Resistor_SMD:R_0603_1608Metric",
    "C21190",
    "0603WAF1001T5E",
    "https://www.lcsc.com/product-detail/C21190.html",
)


def build():
    board = Board(
        Path(__file__).with_name("panel"),
        "OpenPlotter   /   Front panel",
        d.WIDTH,
        d.HEIGHT,
        radius=1,
    )
    for i, (x, y) in enumerate(d.MOUNTS):
        board.add(
            "H" + str(i + 1),
            MOUNT,
            x,
            y,
            0,
            [],
            (mechanical(), 36.83 + i * 15.24, 151.13),
        )
    board.add(
        "J1",
        PORT,
        d.HEADER,
        10,
        -90,
        PINOUT,
        (connector("JST_SH_6", PINOUT, source=(1, 2)), 54.61, 64.77),
        label=(3.5, 3.7),
    )
    board.add(
        "R4",
        LIMIT,
        14.45,
        10,
        0,
        ["STATUS", "LED_A"],
        (passive("R"), 124.46, 116.84),
        label=(14, 8.25),
    )
    board.add(
        "D1",
        LED,
        d.LIGHT,
        10,
        180,
        ["GND", "LED_A"],
        (passive("LED"), 180.34, 116.84),
        label=(18, 8),
    )
    for i, (x, net) in enumerate(zip(d.BUTTONS, PINOUT[2:5]), 1):
        y = 33.02 + i * 17.78
        board.add(
            f"R{i}",
            PULL,
            x - 1.7,
            6.8,
            -90,
            ["3V3", net],
            (passive("R"), 124.46, y),
            label=(x + 1, 6.75),
        )
        board.add(
            f"SW{i}",
            SW,
            x,
            d.CENTRE,
            0,
            [net, "GND"],
            (passive("SW"), 180.34, y),
            label=(x, 12.2),
        )
        board.text(x, 16.9, net[:-2], 1.15)
        board.route(net, f"R{i}.2", f"SW{i}.1")
    for label, pos in (
        ("J1.1", (6.85, 7.5)),
        ("D1.1", (20.75, 10)),
        *((f"SW{i}.2", (x + 3.2, 10)) for i, x in enumerate(d.BUTTONS, 1)),
    ):
        board.route("GND", label, pos, width=0.32)
        board.via("GND", pos)
    board.route(
        "3V3", "J1.2", (8, 8.5), (10.525, 5.975), "R1.1", "R2.1", "R3.1", width=0.35
    )
    board.route("LOAD_N", "J1.3", (10, 9.5), (11.5, 8), (38.3, 8), "SW1.1")
    board.route("PAUSE_N", "J1.4", (9, 10.5), (11.7, 13.2), (66.1, 13.2), "SW2.1")
    board.route("PEN_N", "J1.5", (8.7, 11.5), (11.6, 14.4), (93.9, 14.4), "SW3.1")
    for p, label in [((6.85, 12.5), "J1.6"), ((12.35, 10), "R4.1")]:
        board.via("STATUS", p)
        board.route("STATUS", label, p)
    board.route("STATUS", (6.85, 12.5), (9.85, 12.5), (12.35, 10), layer=B)
    board.route("LED_A", "R4.2", "D1.2")
    board.plane("GND", B)
    board.text(23.5, 3, "OPENPLOTTER", 1.4)
    board.text(20, 16.8, "PANEL   /   A1", 0.95)
    board.text(3.6, 16.1, "3V3", 0.9)
    board.text(79, 10, "OPENPLOTTER   /   FRONT PANEL     +     A1", 1.25, back=True)
    board.text(
        27,
        10,
        "1 GND    2 3V3    3 LOAD    4 PAUSE    5 PEN    6 STATUS",
        0.8,
        back=True,
    )
    note(board, 25.4, 20.32, "OPENPLOTTER    /    PANEL    A1", 3)
    note(board, 25.4, 30.48, "01    /    Motion harness", 2)
    note(board, 25.4, 40.64, "Six-way JST SH, 1 mm. Pin 1 to pin 1.")
    note(board, 25.4, 88.9, "3.3 V only. Inputs idle high.")
    note(board, 25.4, 95.25, "Filter both switch edges in firmware.")
    note(board, 96.52, 30.48, "02    /    Momentary controls", 2)
    note(board, 96.52, 99.06, "03    /    Status indicator", 2)
    note(board, 210.82, 116.84, "High lights the green LED.")
    for i, caption in enumerate(
        ("Load sheet", "Pause motion", "Raise or lower pen"), 1
    ):
        note(board, 210.82, 33.02 + i * 17.78, caption)
    note(board, 25.4, 135.89, "04    /    Fascia mounting", 2)
    note(
        board,
        25.4,
        167.64,
        "Eight 2.2 mm non-plated holes. Fit M2 screws from the back.",
    )
    board.save()
    return board


if __name__ == "__main__":
    build()
