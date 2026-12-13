"""Longitudinal section and worst-end traction reserves from the load study."""

import json
from pathlib import Path

HERE = Path(__file__).parent
INK = "#15364a"
GREY = "#657e89"
CARD = "#f9f7ed"
CUP = "#18766e"
TUBE = "#e0b044"
ROD = "#b46827"
BAD = "#ba3a2e"
WHITE = "#ffffff"


def draw():
    report = json.loads((HERE / "loads.json").read_text())
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="900" viewBox="0 0 1320 900">',
        "<title>Exit tube assembly and predicted traction reserve at the weaker wheel</title>",
        '<g font-family="DejaVu Sans,sans-serif">',
    ]

    def rect(x, y, w, h, col):
        svg.append(
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{col}"/>'
        )

    def text(x, y, s, size=18, col=INK, bold=400, align="start"):
        svg.append(
            f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{col}" text-anchor="{align}" font-weight="{bold}">{s}</text>'
        )

    def line(x, y, x2, y2, c=INK):
        svg.append(
            f'<path d="M{x:g},{y:g} L{x2:g},{y2:g}" stroke="{c}" fill="none" stroke-width="1.5"/>'
        )

    rect(0, 0, 1320, 900, CARD)
    rect(0, 0, 1320, 90, INK)
    text(46, 55, "Balancing the exit rollers", 32, WHITE, 700)
    text(1275, 54, "HANGING RECEIVER    /    BENCH TRIAL", 17, WHITE, 600, "end")
    text(46, 139, "01    Brass tube and captive weight", 24, INK, 700)
    text(
        1275,
        138,
        "Longitudinal section   ·   radial scale enlarged   ·   mm",
        17,
        GREY,
        400,
        "end",
    )

    def x(u):
        return 660 + 3.3 * u

    def section(u, v, lo, hi, col):
        for s in (-1, 1):
            rect(
                x(u),
                min(280 + 11 * lo * s, 280 + 11 * hi * s),
                3.3 * (v - u),
                11 * (hi - lo),
                col,
            )

    section(-179, 179, 3, 4, TUBE)
    section(-161, 89, 0, 2.5, ROD)
    for u in (-170.5, 85):
        section(u, u + 13.5, 2.55, 2.95, CUP)
    section(-170.5, -161, 1.5, 2.55, CUP)
    section(93, 98.5, 1.5, 2.55, CUP)
    # Right cup is mirrored, with its lip over the bar.
    section(89, 93, 1.5, 2.55, CUP)
    for u in (98.5, 121.5, 144.5):
        section(u + 0.25, u + 22.75, 1.75, 2.925, CUP)
    section(-179, -171, 0, 2.925, GREY)
    section(168, 179, 0, 2.925, GREY)
    text(535, 287, "Ø5 × 250     /     X−161 to +89", 20, WHITE, 700, "middle")
    text(235, 199, "Cup", 18, CUP, 700)
    line(224, 194, x(-166), 251, CUP)
    text(528, 199, "Ø8 × 1 tube    /    358 long", 19, INK, 600, "middle")
    line(528, 208, 528, 236)
    text(817, 199, "Cup", 18, CUP, 700)
    line(861, 194, x(94), 251, CUP)
    text(1097, 199, "3 × 23 spacers", 18, CUP, 700, "middle")
    line(1097, 208, 1097, 251, CUP)
    for u in (-140, 140):
        line(x(u), 324, x(u), 351)
        text(x(u), 374, f"Wheel  X{u:+}", 16, INK, 700, "middle")
    text(42, 411, "Magnet end", 17, GREY, 600)
    line(76, 330, 76, 387, GREY)
    line(1237, 330, 1237, 387, GREY)
    text(1275, 411, "D drive", 17, GREY, 600, "end")
    text(
        660,
        373,
        "Two opposite cups locate the bar. Allow 1 mm total end float.",
        17,
        INK,
        400,
        "middle",
    )
    line(44, 445, 1275, 445, GREY)
    text(46, 491, "02    Pull reserve at the weaker wheel", 24, INK, 700)
    text(
        1275,
        490,
        "Calculated millinewtons    /    positive clears the modelled load",
        17,
        GREY,
        400,
        "end",
    )
    for j, (case, title) in enumerate(
        [
            ("binding", "Binding guides"),
            ("unequal", "Heavier motor"),
            ("combined", "Both together"),
            ("tight idlers", "Both + tight idlers"),
        ]
    ):
        base = 302 + j * 276
        text(base + 93, 546, title, 17, INK, 700, "middle")
        line(base + 100, 563, base + 100, 792, GREY)
        for i, (key, label) in enumerate(
            [
                ("aluminium", "Original aluminium"),
                ("empty brass", "Empty brass"),
                ("trimmed", "Brass + weight"),
            ]
        ):
            val = (
                min(s["traction_margin_n"] for s in report[key][case]["sides"].values())
                * 1000
            )
            y = 601 + 74 * i
            if j == 0:
                text(45, y + 7, label, 19, INK, 600)
            c = CUP if val > 0 else BAD
            length = max(1.5, abs(val) * 0.835)
            edge = base + 100 + (length if val > 0 else -length)
            rect(min(base + 100, edge), y - 13, length, 26, c)
            text(
                edge + (8 if val > 0 else -8),
                y + 6,
                f"{val:+.0f}",
                17,
                c,
                700,
                "start" if val > 0 else "end",
            )
        text(base + 100, 811, "0", 16, GREY, 400, "middle")
    rect(0, 839, 1320, 61, INK)
    text(
        46,
        877,
        "Before adding mass, free both slides and measure paper drag. Stop on marks, false sensor readings or uneven pull.",
        19,
        WHITE,
        500,
    )
    svg.append("</g></svg>")
    (HERE / "trial.svg").write_text("\n".join(svg) + "\n")


if __name__ == "__main__":
    draw()
