"""Draw the loom centreline from the same circular arcs as the STEP overlay."""

from fit import BOWS, FASCIA, HERE, TRIAL, loom, usb

INK = "#193543"
PAPER = "#f8f7f1"
GREY = "#8297a0"
WOOD = "#e6cfa8"
ORANGE = "#c5541a"
TEAL = "#076d63"
BLUE = "#3976a6"


def draw():
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="930" viewBox="0 0 1320 930">',
        "<title>Fascia harness routing in installed machine coordinates</title>",
        '<g font-family="DejaVu Sans,sans-serif">',
    ]

    def rect(x, y, w, h, col, stroke="none", radius=0):
        out.append(
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{col}" stroke="{stroke}" rx="{radius}"/>'
        )

    def text(x, y, t, s=16, c=INK, b=400, align="start"):
        out.append(
            f'<text x="{x:g}" y="{y:g}" fill="{c}" font-size="{s}" font-weight="{b}" text-anchor="{align}">{t}</text>'
        )

    def path(points, col=INK, w=1, dash="none"):
        xy = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        out.append(
            f'<polyline points="{xy}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-dasharray="{dash}"/>'
        )

    def circle(x, y, r, c, stroke=INK):
        out.append(
            f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{c}" stroke="{stroke}"/>'
        )

    def top(x, y):
        return 795 + 3.5 * x, 518 - 3.5 * y

    def side(y, z):
        return 949 + 3 * y, 457 - 3 * z

    def footprint(x1, x2, y1, y2, col, stroke="none", r=1):
        rect(*top(x1, y2), 3.5 * (x2 - x1), 3.5 * (y2 - y1), col, stroke, r)

    def section(y1, y2, z1, z2, col):
        rect(*side(y1, z2), 3 * (y2 - y1), 3 * (z2 - z1), col, GREY)

    rect(0, 0, 1320, 930, PAPER)
    rect(0, 0, 1320, 92, INK)
    text(40, 55, "Fascia to motion controller", 32, "white", 700)
    text(1280, 53, "SH 6-way    /    D.J1 to A.J7    /    mm", 18, "white", 600, "end")
    text(40, 122, "01   Left side of base", 23, INK, 700)
    text(628, 122, "02   Drop and pass-through", 23, INK, 700)
    path([(594, 118), (594, 868)], GREY)
    footprint(-200, -66, -40, 101, "#efe5d2")
    footprint(-209, -204, -40, 101, GREY)
    footprint(-204, -66, -40, -36, WOOD, INK)
    footprint(-204, -66, -86, -82, TEAL)
    footprint(-176, -166, -23, 33, "#bdc9ca", GREY, 4)
    footprint(-163.5, -151.5, 35.5, 65, "#bdc9ca", GREY, 4)
    footprint(-126, -66, 14, 96, "#aabfbd", GREY, 6)
    footprint(-113, -66, 20, 90, TEAL, INK, 5)
    footprint(-202.2, -159.8, 66.8, 109.2, "#c2d3da", GREY, 3)
    footprint(-126, -112.4, 34.5, 43.5, PAPER, INK)
    footprint(-146, -130, 42, 62, BLUE)
    text(478, 285, "Motion", 18, "white", 700, "middle")
    text(478, 308, "board", 18, "white", 700, "middle")
    text(425, 390, "J7", 16, "white", 700)
    text(170, 229, "X motor", 14, INK, 700, "middle")
    text(170, 246, "above", 14, INK, 400, "middle")
    text(245, 512, "Cheek", 15, INK, 700)
    path([(208, 507), (238, 507)], INK)
    text(190, 337, "Stand", 14, INK, 600, "middle")
    path([(202, 342), (236, 353)], INK)
    path(
        [top(-198, 100), top(-198, 41), top(-198, -23), top(-184, -23), top(-184, -41)],
        "#705090",
        4,
        "7 5",
    )
    lengths = {}
    for bow in BOWS:
        _, wire, extension = loom(bow)
        lengths[bow] = extension + FASCIA
        if bow not in (72, TRIAL):
            continue
        pts = [p.toTuple() for p in wire.positions(i / 350 for i in range(351))]
        if bow == 72:
            path([top(x, y) for x, y, z in pts if y > 63], ORANGE, 2, "4 3")
        else:
            path([top(x, y) for x, y, z in pts], ORANGE, 10)
            path([side(y, z) for x, y, z in pts], ORANGE, 8)
    path([top(x, y) for x, y in [(-137.5, 38), (-126, 39)]], ORANGE, 9)
    path(
        [
            top(x, y)
            for x, y in [
                (-66, -80.9),
                (-193, -80.9),
                (-196, -79.5),
                (-197.5, -76.4),
                (-197.5, -67.4),
            ]
        ],
        ORANGE,
        5,
    )
    for x, y in [(-190.5, 53), (-190.5, -22), (-166, TRIAL)]:
        circle(*top(x, y), 8, INK, PAPER)
    high = usb.route().wire().val()
    path(
        [
            top(p.x, p.y)
            for p in high.positions(i / 240 for i in range(241))
            if p.y < 100
        ],
        BLUE,
        6,
        "9 4",
    )
    rect(321, 165, 220, 94, PAPER, GREY, 5)
    text(330, 208, "Return bend at Y94", 16, INK, 600)
    path([(230, 190), (316, 190), (325, 199)])
    text(330, 241, "Shorter trial at Y72", 15, INK)
    path([(208, 266), (305, 266), (324, 240)])
    text(312, 348, "USB", 14, "white", 600, "middle")
    text(397, 580, "To Pico", 15, BLUE, 600)
    path([(369, 544), (391, 573)], BLUE, 2)
    text(298, 691, "Left apron", 16)
    text(210, 726, "Turn down inside the left cover", 16)
    path([(106, 752), (195, 721)], INK)
    text(468, 788, "From J1", 16, INK, 700)
    text(40, 857, "Front at bottom    •    Retainer centres shown in black", 16)
    # Side elevation exposes the low route beneath the X drive.
    section(-86, -82, 59, 94, TEAL)
    section(-82, -40, 91, 94, "#b6c6cc")
    section(-40, -36, 0, 46, WOOD)
    section(-40, 109, -5, 0, WOOD)
    section(66.8, 109.2, 29, 69, "#c2d3da")
    text(1213, 303, "X motor", 16, INK, 600, "middle")
    text(927, 205, "Exit cover", 16, INK)
    circle(*side(-61, 80.1), 6, INK)
    for y, z in [(-15.5, 40.5), (0, 46)]:
        circle(*side(y, z), 10, "#ccd6d8")
    path(
        [
            side(y, z)
            for y, z in [
                (-80.9, 79),
                (-76.4, 79),
                (-72, 78),
                (-68.6, 74.5),
                (-67.4, 70),
                (-67.4, 48),
            ]
        ],
        ORANGE,
        7,
    )
    text(845, 291, "Single layer to bundle", 16)
    path([(747, 293), (825, 286)])
    text(880, 380, "Ø12.5 through apron", 16, INK, 600)
    path([(835, 417), (871, 379)])
    text(1030, 406, "Z10.5", 16, ORANGE, 700)
    path([(637, 509), (1279, 509)], GREY)
    text(630, 550, "03   Choose the return position", 23, INK, 700)
    text(
        630,
        586,
        "Measured along the reserved centreline, including the fascia strip.",
        16,
    )
    text(630, 614, "Add the wire between the plug backs and the model boundaries.", 16)
    rect(630, 639, 635, 35, INK)
    text(651, 662, "Return Y", 16, "white", 700)
    text(817, 662, "Between allowances", 16, "white", 700)
    text(1045, 662, "Add up to 31.3 mm", 16, "white", 700)
    for i, (y, length) in enumerate(lengths.items()):
        h = 697 + 33 * i
        if y == TRIAL:
            rect(630, h - 23, 635, 32, "#f6dcc6")
        text(674, h, str(y), 16, INK, 700)
        text(895, h, f"{length:.1f}", 16)
        text(1107, h, f"{length + 31.3:.1f}", 16)
    text(
        630,
        845,
        "Check the actual lead and leave slack before fixing the third retainer.",
        16,
    )
    rect(0, 884, 1320, 46, INK)
    for i, (c, t) in enumerate(
        [("#ff9867", "Panel lead"), ("#9bc6f9", "USB"), ("#c9a9ec", "Exit encoder")]
    ):
        x = 40 + i * 203
        path([(x, 906), (x + 31, 906)], c, 5)
        text(x + 43, 911, t, 16, "white")
    text(
        1280, 911, "ROUTING STUDY    /    NOT A DRILL TEMPLATE", 15, "white", 600, "end"
    )
    out.append("</g></svg>")
    (HERE / "route.svg").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    draw()
