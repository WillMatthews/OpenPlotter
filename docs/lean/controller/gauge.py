"""Dimensioned A4 printable through-hole template from final KiCad pad positions."""

from pins import HERE


def draw(d):
    ink = "#163041"
    green = "#05776b"
    red = "#b34221"
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297" font-family="DejaVu Sans">'
    ]

    def text(x, y, t, size=2.7, color=ink, bold=False, anchor="start"):
        out.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{t}</text>'
        )

    def box(x, y, w, h, fill, stroke="none", rx=0):
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width=".2"/>'
        )

    def hole(x, y, r, color):
        out.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="white" stroke="{color}" stroke-width=".14"/>'
        )

    box(0, 0, 210, 297, "white")
    text(
        15,
        16,
        "OPENPLOTTER    /    LEAN A1     •    01     •     FIT CHECK     /     A4",
        3.3,
        green,
        True,
    )
    text(15, 29, "Check the headers before soldering", 7.6, ink, True)
    text(
        15,
        37,
        "Print at actual size. Disable fit to page. Check the 100 mm rule against a steel ruler.",
        3.4,
    )
    box(15, 45, 100, 0.3, ink)
    for i in range(11):
        box(15 + i * 10, 44, 0.22, 2 if i % 5 else 3.7, ink)
        if i % 5 == 0:
            text(15 + i * 10, 51, str(i * 10), 2.6, anchor="middle")
    text(125, 47, "100.0 mm   /   1 : 1", 3.7, green, True)
    text(15, 62, "A     /     CARRIER FROM ABOVE", 3.2, green, True)
    text(115, 62, "B     /     TEST WITH LOOSE PINS", 3.2, green, True)
    box(15, 68, 90, 70, "#f2f7f8", ink, 2)
    for ref, x, y in (("U1", 117, 80), ("U2", 171, 93)):
        pitch = 25.4 if ref == "U1" else 12.7
        box(
            x - 1.5,
            y - 1.5,
            pitch + 3,
            (35.56 if ref == "U1" else 17.78) + 3,
            "#e4f4ec",
            green,
        )
        text(
            x + pitch / 2,
            y - 6,
            ref + "    /    " + str(pitch) + " mm",
            2.8,
            ink,
            True,
            "middle",
        )
        text(x, y - 2.3, "EN", 2, red, True, "middle")
        text(
            x + pitch, y - 2.3, "23" if ref == "U1" else "VM", 2, green, True, "middle"
        )
        text(
            x + pitch / 2,
            y + (41 if ref == "U1" else 24),
            "USB" if ref == "U1" else "U2 + U3",
            2.6,
            green,
            True,
            "middle",
        )
        u, v = d.coords(d.footprints[ref].FindPadByNumber("1").GetPosition())
        for pad in d.footprints[ref].Pads():
            a, b = d.coords(pad.GetPosition())
            hole(x + a - u, y + v - b, 0.5, red if pad.GetNumber() == "1" else green)
    for fp in d.board.GetFootprints():
        ref = fp.GetReference()
        for pad in fp.Pads():
            a, b = d.coords(pad.GetPosition())
            x, y = 15 + a, 138 - b
            if pad.GetNumber() == "1":
                box(x - 0.83, y - 0.83, 1.66, 1.66, red)
            hole(x, y, pad.GetDrillSize().x / 2000000, ink)
    for x, y, t in [
        (21, 9, "U1    •    ANTENNA"),
        (22, 68, "USB"),
        (58, 27, "U2"),
        (58, 53, "U3"),
        (44, 25, "U4"),
        (55, 2.8, "J2    BUCK"),
        (76, 2.8, "J1   24 V"),
        (84, 23, "J3"),
        (84, 48, "J4"),
        (42, 43, "J7"),
        (55, 17, "J8"),
        (4, 26, "J5"),
        (4, 40, "J6"),
        (74, 32, "C1"),
        (74, 58, "C2"),
        (43, 65, "C3"),
        (74, 15.5, "D1"),
    ]:
        text(15 + x, 68 + y, t, 2.1, green, True, "middle")
    text(115, 130, "Check every pin label. A matching", 3.1)
    text(115, 135, "rectangle alone proves only the pitch.", 3.1)
    text(
        15,
        146,
        "90 × 70 mm   /   4 × Ø3.2 on 82 × 62 centres   /   red square marks pad 1   /   all dimensions in mm",
        3.0,
    )
    for y, heading, rows in [
        (
            161,
            "C     /     SUPPLY AND SIGNAL ORDER",
            [
                ("J1", "24 V IN    •    GND", "Rear edge. Positive nearest H2."),
                (
                    "J2",
                    "IN+    •    IN−    •    OUT−    •    OUT+",
                    "External buck. Both returns common.",
                ),
                (
                    "J3 / 4",
                    "B2    •    B1    •    A1    •    A2",
                    "X / Y. Check coil pairs first.",
                ),
                (
                    "J5 / 6",
                    "GND, NC    /    A, K, E, C",
                    "X switch / raw TCRT5000 test input.",
                ),
                (
                    "J7 / 8",
                    "PWM, +5 V, GND    /    3V3, AWAKE",
                    "Pen / setup link. Leave link off initially.",
                ),
            ],
        ),
        (
            222,
            "D     /     MODULE ORIENTATION AND CLEARANCE",
            [
                (
                    "U1",
                    "Left EN → VIN    /    right 23 → 3V3",
                    "Check underside gap at C5, C6 and R1–9.",
                ),
                (
                    "U2 / 3",
                    "Left EN → DIR    /    right VM → GND",
                    "Both face the same way. Check VREF access.",
                ),
                (
                    "U4",
                    "Pin 1 upper left    /    VCC upper right",
                    "Use AHCT in a 14-pin DIP.",
                ),
                (
                    "D1",
                    "Band to pad 1    /    towards J2",
                    "Check polarity before adding modules.",
                ),
                ("C1–3", "Positive to pad 1", "Check can height below the deck."),
            ],
        ),
    ]:
        text(15, y, heading, 3.2, green, True)
        for i, (name, pins, info) in enumerate(rows):
            v = y + 10 + i * 9
            if i % 2 == 0:
                box(15, v - 5.5, 180, 8, "#edf5f7")
            text(17, v, name, 3.1, green, True)
            text(36, v, pins, 3.0)
            text(116, v, info, 2.95)
    text(
        15,
        284,
        "UNPOWERED FIT TEMPLATE     /     Read the commissioning checks before connecting power.",
        3.1,
        red,
        True,
    )
    out.append("</svg>")
    (HERE / "gauge.svg").write_text("\n".join(out) + "\n")
