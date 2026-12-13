"""Rebuild a section sheet with contact curves calculated from the lift cams."""

import math
from html import escape

from .check import STROKES, f, switches

PAPER = "#f5f3ed"
INK = "#172f42"
PALE = "#d8e8e5"
NOTE = "#486274"
TEAL = "#067b73"
SUN = "#ecaa35"
RED = "#b3432b"
WHITE = "#fff"


def render():
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 1130" width="1440" height="1130" role="img"><title>Detector placement on the pocket shelf</title><desc>Grit arms use offset contact plungers. A cam and wear strip mark pickup home. A spring compensates for the exit sensor load. The time bars show the unchecked travel between each pair of switches.</desc><g font-family="DejaVu Sans,Arial,sans-serif">'
    ]

    def rect(x, y, w, h, c, r=0):
        lines.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
        )

    def txt(x, y, s, size=18, c=INK, b=400, align="start"):
        lines.append(
            f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{b}" text-anchor="{align}">{escape(s)}</text>'
        )

    def path(pts, col, w=2, dash="none"):
        p = " ".join(f"{u},{v}" for u, v in pts)
        lines.append(
            f'<polyline points="{p}" stroke="{col}" fill="none" stroke-width="{w}" stroke-dasharray="{dash}" stroke-linejoin="round"/>'
        )

    def dot(x, y, r, c):
        lines.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')

    def sensor(x, y, k, top, h):
        sign = 1 if top else -1

        def bar(a, b, d, w, c):
            z = y + sign * a * k
            rect(x + d * k, min(z, z + sign * b * k), k * w, k * b, c, 1.5)

        bar(0, h, -0.635, 1.27, SUN)
        bar(0, 5.9, -0.95, 1.9, INK)
        bar(0, 4.9, -2.15, 4.3, INK)
        bar(0, -1.6, -3.35, 6.7, TEAL)
        for d in (-1.65, 1.65):
            bar(-1.6, -1.1, d - 0.3, 0.6, SUN)

    rect(0, 0, 1440, 1130, PAPER)
    txt(42, 44, "OPENPLOTTER    /    POCKET SHELF", 17, TEAL, 700)
    txt(1398, 44, "POSITION TRIAL     •     ALL DIMENSIONS IN mm", 17, TEAL, 700, "end")
    txt(42, 98, "Nine switches for the paper path", 40, INK, 700)
    txt(
        42,
        134,
        "Gold marks the plungers. Teal marks the printed carriers. Each contact closes to ground when pressed.",
        20,
        NOTE,
    )
    for x, w, t in [
        (40, 670, "01   One pair on each grip arm"),
        (730, 670, "02   Pickup index"),
    ]:
        rect(x, 160, w, 350, WHITE, 19)
        txt(x + 26, 201, t, 23, INK, 700)
    # Side view from +X. Y increases right.
    x, y, k = 360, 346, 6.5

    def at(a, z):
        return x + a * k, y + (f.AXLE - z) * k

    rect(x - 34 * k, y - 7 * k, 68 * k, 14 * k, PALE, 4 * k)
    path([at(a, f.face(a, f.H, True)) for a in (-30, 30)], TEAL, 3, "8 4")
    for pos, r in [(0, 3.5), (27, 4.25), (-25, 2.75)]:
        dot(x + pos * k, y, r * k, NOTE)
        dot(x + pos * k, y, 0.52 * r * k, WHITE)
    sensor(*at(f.UP_Y, f.face(f.UP_Y, f.H, True) + f.DEPRESSED), k, True, f.FREE)
    sensor(
        *at(f.DOWN_Y, f.face(f.DOWN_Y, 0, False) - f.DEPRESSED), k, False, f.DEPRESSED
    )
    txt(74, 252, "UP   Y −17.5", 17, TEAL, 700)
    path([(190, 247), (235, 247)], TEAL)
    txt(364, 251, "Raised upper face", 17, TEAL, 700)
    path([(348, 246), (323, 246), (309, 278)], TEAL)
    txt(478, 437, "DOWN   Y +10.75", 17, TEAL, 700)
    path([(455, 431), (471, 431)], TEAL)
    txt(357, 385, "Axle", 15, NOTE, 700, "middle")
    txt(539, 385, "Pivot", 15, NOTE, 700, "middle")
    txt(
        68,
        485,
        "Side view   /   J12 left   •   J13 right   •   arm shown down",
        17,
        NOTE,
    )
    # Picker section in the parked attitude.
    x, y, k = 935, 382, 9
    a = math.radians(f.PEAK)
    u = x - k * f.OFFSET * math.sin(a)
    v = y - k * f.OFFSET * math.cos(a)
    dot(u, v, k * f.RADIUS, TEAL)
    dot(x, y, 4 * k, INK)
    dot(x, y, 3 * k, WHITE)
    dot(x, y, 3, INK)
    leaf = v - f.RADIUS * k
    base = y - k * (f.INDEX - 137 + f.TAB + f.DEPRESSED)
    rect(x - 13.8 * k, base - 1.6 * k, 13.8 * k, 1.6 * k, TEAL)
    rect(x - 13.8 * k, base, k * 3.8, y - k * (f.REST - 137) - base - 3, TEAL)
    path(
        [
            (x - 13.8 * k, y - k * (f.REST - 137)),
            (x - 10 * k, y - k * (f.REST - 137)),
            (x - 2 * k, leaf),
            (x + 4 * k, leaf),
        ],
        RED,
        3,
    )
    sensor(x, base, k, True, (leaf - base) / k - 0.2)
    for z, t in [
        (255, "ESE-11SV1"),
        (291, "0.20 PET strip"),
        (327, "1.20 offset"),
        (363, "Ø8 pickup tube"),
    ]:
        txt(1080, z, t, 18, RED if z == 291 else INK, 700)
    path([(980, 254), (1065, 249)], NOTE)
    path([(964, leaf), (1000, 285), (1065, 285)], RED)
    path([(973, 335), (1065, 321)], NOTE)
    path([(964, 382), (1065, 357)], NOTE)
    txt(1080, 408, "X +142   /   J15", 17, TEAL, 700)
    txt(
        758,
        485,
        "At park   /   cam peak follows 29° later in the feed direction",
        17,
        NOTE,
    )
    rect(40, 528, 1360, 268, WHITE, 19)
    txt(66, 571, "03   Lift feedback on the moving motor and cradle", 23, INK, 700)
    for x, station, n in [(198, "Transfer", "J8"), (854, "Exit", "J9")]:
        rect(x - 90, 652, 180, 50, NOTE, 6)
        rect(x - 102, 702, 201, 15, TEAL)
        rect(x - 102, 652, 12, 54, TEAL)
        rect(x - 146, 668, 44, 14, NOTE)
        top = x + (0 if n == "J8" else -47)
        bot = x + (0 if n == "J8" else 25)
        sensor(top, 599, 4, True, f.FREE)
        sensor(bot, 747, 4, False, f.DEPRESSED)
        txt(x, 683, station, 17, WHITE, 700, "middle")
        if n == "J9":
            rect(x + 14, 594, 36, 10, TEAL)
            rect(x + 18, 643, 28, 9, TEAL)
            path(
                [
                    (x + 32 + (-1 if j % 2 else 1) * 10, 605 + j * 3.45)
                    for j in range(12)
                ],
                SUN,
                3.2,
            )
            path([(x + 54, 617), (x + 127, 617)], NOTE)
    for y, t in [
        (622, "J8   /   3.2 travel"),
        (662, "X +182, Y +145"),
        (692, "Check both tyres."),
        (721, "Check both cam marks."),
    ]:
        txt(341, y, t, 18, TEAL if y == 622 else NOTE, 700 if y == 622 else 400)
    for y, t in [
        (622, "J9   /   5.0 travel"),
        (662, "Spring balances the lower"),
        (692, "plunger at the feed stop."),
        (721, "Measure roller pressure."),
    ]:
        txt(1005, y, t, 18, TEAL if y == 622 else NOTE, 700 if y == 622 else 400)
    txt(
        66,
        776,
        "Front views, schematic   /   both lifts shown down   •   no pressure measurement from the contacts",
        17,
        NOTE,
    )
    rect(40, 814, 1360, 280, INK, 19)
    txt(68, 856, "04   Raw contacts during opening", 23, WHITE, 700)
    txt(1372, 855, "Constant cam speed    /    milliseconds", 17, PALE, 400, "end")
    for i, (axis, span) in enumerate(STROKES.items()):
        y = 890 + i * 54
        states = [switches(axis, j / span) for j in range(span + 1)]
        off = states.index((False, False))
        on = states.index((True, False))
        txt(70, y + 19, axis.capitalize(), 18, WHITE, 700)
        rect(212, y, 805, 23, NOTE, 4)
        rect(212, y, 805 * off / span, 23, SUN, 4)
        rect(212 + 805 * on / span, y, 805 * (span - on) / span, 23, TEAL, 4)
        txt(1050, y + 18, f"{off}  /  {on}  /  {span} ms", 18, WHITE, 700)
    for x, c, t in [(212, SUN, "Down"), (340, NOTE, "Neither"), (493, TEAL, "Up")]:
        rect(x, 1054, 20, 14, c, 2)
        txt(x + 30, 1068, t, 17, WHITE)
    txt(1370, 1068, "Down clears   /   up asserts   /   stop", 17, PALE, 400, "end")
    lines.append("</g></svg>")
    (f.HERE / "locations.svg").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    render()
