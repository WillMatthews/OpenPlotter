"""Draw the proposed bench locations and selected synthetic traces."""

from pathlib import Path

from experiment import BAR, CASES, DOT, GRIT, INDEX, MOUSE, simulate

HERE = Path(__file__).resolve().parent
INK = "#15384a"
GREEN = "#0e776b"
AMBER = "#b95722"
BLUE = "#406392"
GREY = "#486270"
GREY2 = "#c2d2d2"
WHITE = "#fff"
PAPER = "#f6f5ec"


def draw():
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1340" height="930" viewBox="0 0 1340 930">',
        "<title>Paper measurements on an open M1 rig with synthetic reversal errors</title>",
        '<g font-family="DejaVu Sans,sans-serif">',
    ]

    def text(x, y, s, size=18, c=INK, b=False, end=False):
        svg.append(
            f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{700 if b else 400}" text-anchor="{"end" if end else "start"}" fill="{c}">{s}</text>'
        )

    def rect(x, y, w, h, col, r=0, opacity=1):
        svg.append(
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{col}" opacity="{opacity}"/>'
        )

    def line(x, y, u, v, col=GREY, width=2):
        svg.append(
            f'<path d="M{x:g} {y:g}L{u:g} {v:g}" stroke="{col}" stroke-width="{width}"/>'
        )

    def dot(x, y, c, r=6):
        svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')

    rect(0, 0, 1340, 930, PAPER)
    text(36, 55, "Did the shaft move, or did the sheet slip?", 34, INK, True)
    text(1302, 53, "OPEN M1   /   BENCH PROPOSAL", 16, GREEN, True, True)
    rect(28, 82, 748, 498, WHITE, 16)
    rect(796, 82, 516, 498, WHITE, 16)
    text(52, 119, "01    Top view at the starting position", 21, INK, True)

    # Plan view at 1.5 px / mm, base Y -40 to 210.
    def xx(x):
        return 402 + 1.5 * x

    def yy(y):
        return 453 - 1.5 * y

    rect(xx(-200), yy(210), 600, 375, "#d6e3e2")
    rect(xx(-148.5), yy(202.5), 445.5, 315, "#fffbec")
    for s in (-1, 1):
        rect(xx(s * 166 - 14), yy(179), 42, 105, WHITE)
        for y in (120, 144, 168):
            dot(xx(s * 166), yy(y), BLUE, 5)
        dot(xx(s * DOT), yy(144), BLUE, 5)
        for advance in INDEX:
            rect(xx(s * BAR - 8), yy(10 + advance + 4), 24, 12, GREY2)
    rect(xx(-200), yy(22.5), 600, 45, GREEN, 0, 0.17)
    line(xx(-199), 453, xx(199), 453, INK, 4)
    for s in (-1, 1):
        rect(xx(s * GRIT - 5.5), yy(8), 16.5, 24, INK, 2)
        rect(xx(s * MOUSE - 35), yy(73.5), 105, 198, GREEN, 15, 0.15)
        rect(xx(s * MOUSE - 31), yy(64), 93, 169.5, GREEN, 41)
        rect(xx(s * MOUSE - 2), yy(48), 6, 18, WHITE, 3)
        dot(xx(s * MOUSE), yy(7.5), WHITE, 8)
        dot(xx(s * MOUSE), yy(7.5), AMBER, 5)
        rect(xx(s * BAR - 4), yy(12), 12, 6, AMBER)
    line(xx(-90), 336, xx(90), 336)
    for x in (-90, 90):
        line(xx(x), 330, xx(x), 342)
    text(338, 326, "180 mm apart", 17, GREEN, True)
    text(304, 200, "Camera witnesses", 18, BLUE, True)
    line(295, 205, xx(-DOT) + 9, yy(144), BLUE)
    text(330, 278, "Sheet travel", 17, INK)
    line(402, 285, 402, 308, INK, 3)
    line(394, 301, 402, 308, INK, 3)
    line(410, 301, 402, 308, INK, 3)
    text(329, 392, "Fixed mice", 18, GREEN, True)
    text(333, 419, "on bridge", 18, GREEN, True)
    text(
        52,
        562,
        "Grey bars are on the underside. The optical axes are shown in orange.",
        16,
        GREY,
    )
    text(819, 119, "02    Where the sheet always covers", 21, INK, True)
    text(819, 151, "Side view   /   positive Y toward the rear", 17, GREY)
    # Story diagram of overlap, enlarged centre.
    rect(822, 241, 464, 20, "#d6e3e2")
    rect(902, 201, 384, 10, BLUE)
    rect(822, 221, 320, 10, GREEN)
    rect(902, 198, 240, 37, AMBER, 0, 0.18)
    for x in (902, 1142):
        line(x, 192, x, 240, AMBER, 2)
    line(1022, 175, 1022, 258, INK, 2)
    dot(1022, 215, AMBER, 7)
    text(821, 188, "Start", 16, BLUE, True)
    text(1285, 188, "180 out", 16, GREEN, True, True)
    text(902, 283, "−7.5", 16)
    text(1029, 283, "7.5", 16)
    text(1142, 283, "22.5", 16)
    text(1255, 283, "Y mm", 16, GREY)
    text(820, 320, "30 mm overlap at the 180 mm stroke", 20, GREEN, True)
    for y, col, label, n in [
        (362, INK, "Grit centres", "±143"),
        (400, BLUE, "Moving witness dots", "±135"),
        (438, AMBER, "Reflective test tracks", "±120"),
        (476, GREEN, "Mouse apertures", "±90"),
    ]:
        dot(830, y - 6, col)
        text(851, y, label)
        text(1284, y, "X " + n, 18, col, True, True)
    text(819, 528, "Check the real optical gap and clearance.", 17, GREY)
    text(819, 553, "Keep the bench fixtures off the shelf build.", 17, GREY)
    data = {c.name: simulate(c)[1] for c in CASES}
    for i, (title, case, desc) in enumerate(
        [
            ("Direction bias", "directional", "10 ppm extra outward gain"),
            ("Count loss", "silent_loss", "Two missed 8 ms reports"),
            ("Physical slip", "left_slip", "0.32 mm on the left at 43–46"),
        ]
    ):
        left = 28 + 432 * i
        rect(left, 602, 420, 295, WHITE, 16)
        text(left + 23, 637, title, 22, INK, True)
        text(left + 23, 666, desc, 17, GREY)
        lo, hi = (35, 55) if i == 2 else (0, 200)
        xp = lambda j, left=left, lo=lo, hi=hi: left + 74 + 320 * (j - lo) / (hi - lo)
        yp = lambda v: 767 - 180 * v
        for v in (-0.4, 0, 0.4):
            y = yp(v)
            line(xp(lo), y, xp(hi), y, GREY2)
            text(left + 62, y + 5, f"{v:.1f}", 15, GREY, end=True)
        for key, c in [("camera_L", BLUE), ("mouse_L", GREEN)]:
            path = " ".join(
                f"{xp(j):.2f},{yp(data[case][j][key]):.2f}" for j in range(lo, hi + 1)
            )
            svg.append(
                f'<polyline points="{path}" stroke="{c}" stroke-width="3.4" fill="none" stroke-linejoin="round"/>'
            )
        for j in [lo, (lo + hi) // 2, hi]:
            text(xp(j) - 8, 861, str(j), 15, GREY)
        text(left + 195, 885, "Return", 15, GREY)
    text(31, 921, "SYNTHETIC   /   left reading in mm", 16, INK, True)
    dot(471, 915, BLUE)
    text(487, 921, "Ideal camera at X −135", 16, BLUE)
    dot(813, 915, GREEN)
    text(829, 921, "Incremental mouse at X −90", 16, GREEN)
    svg.append("</g></svg>")
    (HERE / "study.svg").write_text("\n".join(svg) + "\n", encoding="utf8")


if __name__ == "__main__":
    draw()
