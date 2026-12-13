"""Paired full-size A4 base templates. Each locates against a front corner."""

import csv
from math import hypot

from model import ANCHORS, CHEEKS, HERE, STANDS, e
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

INK = "#213847"
GREEN = "#0B7168"
ORANGE = "#C04926"
GROUPS = [
    ("A", CHEEKS, 4.5, 8.2, "Cheeks", "90 deg sink below"),
    ("B", STANDS, 3.4, 6, "Beam stands", "90 deg sink below"),
    ("C", ANCHORS, 4.5, 8.4, "Spring pins", "4 deep from below"),
    ("D", e.FIXINGS, 3.5, 0, "Sled", "Through"),
    ("E", [(x, -29) for x in e.RISER_X], 4, 0, "Front support", "Through"),
    (
        "F",
        [(x, y - 4.5) for x, y in e.CLIPS],
        2.5,
        0,
        "Cable saddles",
        "9 deep from top",
    ),
]


def layout():
    rows = []
    for ref, pattern, d, outer, part, finish in GROUPS:
        for i, (x, y) in enumerate(pattern, 1):
            u, v = x + 200, y + 40
            if not (0 < u < 400 and 0 < v < 160):
                raise ValueError(ref)
            for _, _, a, b, od, _, _ in rows:
                if 2 * hypot(a - u, b - v) < od + d:
                    raise ValueError(ref)
            rows.append((ref + str(i), part, u, v, d, outer, finish))
    if len(rows) != 19:
        raise ValueError("hole count")
    return rows


def page(c, rows, right):
    c.scale(mm, mm)

    def text(x, y, t, size=3.2, colour=INK):
        c.setFont("Helvetica-Bold", size)
        c.setFillColor(HexColor(colour))
        c.drawString(x, y, t)

    def line(x, y, a, b, w=0.24, col=INK):
        c.setStrokeColor(HexColor(col))
        c.setLineWidth(w)
        c.line(x, y, a, b)

    side = "RIGHT" if right else "LEFT"
    text(
        12,
        194,
        "OPENPLOTTER   /   MKS    +    HAND FEED                          BASE    /    "
        + side
        + " FRONT CORNER",
        4.8,
    )
    text(
        12,
        184,
        "Top face up. Print at 100% and check both bars before trimming. All centres are measured from the front left in mm.",
    )
    u = 221 if right else 12
    s = -1 if right else 1
    v = 17
    c.setStrokeColor(HexColor(INK))
    c.setLineWidth(0.24)
    c.rect(12, v, 209, 160)
    line(u, v, u + s * 22, v, 0.9, ORANGE)
    line(u, v, u, v + 22, 0.9, ORANGE)
    text(83, 10, "FRONT EDGE    /    OPERATOR", 3.2, ORANGE)
    line(12, v + 40, 221, v + 40, 0.16, GREEN)
    text(86, v + 43, "GRIT SHAFT    /    40", 3, GREEN)
    for key, _, x, y, d, od, _ in rows:
        if (x > 200) != right:
            continue
        a = u + s * (400 - x if right else x)
        b = v + y
        col = ORANGE if key.startswith("F") else INK
        c.setStrokeColor(HexColor(col))
        c.setLineWidth(0.24)
        c.circle(a, b, d / 2)
        line(a - d * 0.65, b, a + d * 0.65, b, 0.14, col)
        line(a, b - d * 0.65, a, b + d * 0.65, 0.14, col)
        text(a - 2.1, b + 4, key, 2.7, col)
    text(230, 166, "BORES    /    mm", 3.6, GREEN)
    for i, (ref, _, d, od, part, finish) in enumerate(GROUPS):
        y = 155 - 18 * i
        text(230, y, f"{ref}    {part}    Ø{d:g}", 3.1, ORANGE if ref == "F" else INK)
        text(230, y - 5.5, (f"Ø{od:g}   " if od else "") + finish, 2.7)
    text(230, 50, "B heads up to Ø5.8 only.", 3, ORANGE)
    text(230, 44, "Check screw heads first.", 3, GREEN)
    text(230, 36, "A to E drill through.", 3)
    text(230, 29, "F is a blind pilot.", 3, ORANGE)
    text(230, 17, "400 x 250 x 12 stock", 3)
    line(66, 149, 166, 149)
    for x in (66, 166):
        line(x, 146, x, 152)
    text(108, 152, "100 mm")
    line(116, 78, 116, 128)
    for y in (78, 128):
        line(113, y, 119, y)
    text(120, 102, "50 mm")
    c.showPage()


if __name__ == "__main__":
    rows = layout()
    with (HERE / "holes.csv").open("w", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(
            [
                "id",
                "part",
                "from_left_mm",
                "from_front_mm",
                "bore_mm",
                "underside_diameter_mm",
                "operation",
            ]
        )
        w.writerows(rows)
    c = Canvas(str(HERE / "base.pdf"), pagesize=landscape(A4), invariant=1)
    c.setTitle("MKS manual / base drilling")
    for right in (False, True):
        page(c, rows, right)
    c.save()
