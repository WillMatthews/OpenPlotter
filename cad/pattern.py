"""Actual-size hanging receiver pattern and tiled A4 output."""

from math import hypot
from pathlib import Path

import fabric as f
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

OUT = Path(__file__).resolve().parents[1] / "docs"
INK = "#1a303b"
TEAL = "#006c70"
ORANGE = "#bc390c"
PALE = "#e5efed"
W = 180
H = 230


def line(c, x, y, u, v, col=INK, width=0.45):
    c.setLineWidth(width)
    c.setStrokeColor(HexColor(col))
    c.line(x, y, u, v)


def label(c, x, y, text, h=4, col=INK, angle=0):
    c.saveState()
    c.translate(x, y)
    c.rotate(angle)
    c.setFillColor(HexColor(col))
    c.setFont("Helvetica-Bold", h)
    c.drawString(0, 0, text)
    c.restoreState()


def shape(c, xy, stitch=False):
    c.saveState()
    c.setLineWidth(0.52 if not stitch else 0.34)
    c.setStrokeColor(HexColor(TEAL if stitch else INK))
    if stitch:
        c.setDash(3, 2)
    p = c.beginPath()
    p.moveTo(*xy[0])
    for pt in xy[1:]:
        p.lineTo(*pt)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def sides(points, width):
    # Counterclockwise polygon. Intersect consecutive offset lines.
    def normal(a, b):
        x, y = b[0] - a[0], b[1] - a[1]
        return y / hypot(x, y), -x / hypot(x, y)

    result = []
    for i, p in enumerate(points):
        a, b = normal(points[i - 1], p)
        u, v = normal(p, points[(i + 1) % len(points)])
        k = width / (1 + a * u + b * v)
        result.append((p[0] + (a + u) * k, p[1] + (b + v) * k))
    return result


def rect(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def pattern(c):
    # Pattern master lives on a 540 by 690 grid in mm. Origin bottom left.
    x, y = 16, 32
    body = rect(x, y, 318, f.BODY)
    gus = [(389, 377), (418, 377), (520, 661), (369, 661)]
    assert max(q[0] for q in sides(gus, 10)) < 540
    for item in (body, gus):
        shape(c, sides(item, 10))
        shape(c, item, True)
    label(c, 46, 614, "A    /    Body", 12)
    label(c, 46, 601, "Cut one shell and one lining.   338 x 635.5 including seams.", 5)
    label(
        c, 46, 587, "Front edge   /   centre the rod sleeve between the marks", 5, TEAL
    )
    label(c, 46, 46, "Rear edge   /   centre the rod sleeve between the marks", 5, TEAL)
    for yy in (y, y + f.BODY):
        for xx in (25, 325):
            line(c, xx, yy - 3, xx, yy + 3, ORANGE)
    for yy in (y + f.REAR, y + f.REAR + 29):
        line(c, x - 10, yy, x + 328, yy, ORANGE, 0.3)
    for xx in (28, 322):
        for a, z, t in [
            (y, y + f.REAR, "284.7   BACK"),
            (y + f.REAR + 29, y + f.BODY, "301.8   FRONT"),
        ]:
            line(c, xx, a + 13, xx, z - 13, TEAL, 0.22)
            label(c, xx + 6, (a + z) / 2 - 16, t, 4, TEAL, 90)
    label(
        c,
        58,
        330,
        "29     /     FLOOR       Centre D here on the shell exterior.",
        5,
        ORANGE,
    )
    label(c, 48, 524, "OpenPlotter    /    Hanging pocket", 9)
    label(c, 48, 506, "01     CUT ON THE SOLID OUTLINE", 5, TEAL)
    label(c, 48, 496, "All dimensions are mm. Dashed = stitch. Orange = fold or mark.")
    label(
        c,
        48,
        487,
        "10 allowance around A and B. Transfer the two floor marks to both faces.",
    )
    label(c, 48, 470, "02     KEEP THE SMOOTH FACE INSIDE", 5, TEAL)
    label(
        c,
        48,
        460,
        "Attach D to the outside of A before closing either bag. Leave one end open.",
    )
    label(
        c,
        48,
        451,
        "Join the two mirror ends to each body separately. Pivot at the floor corners.",
    )
    label(
        c,
        48,
        442,
        "Leave a turning gap in one lining seam. Secure the sleeves in the rim seam.",
    )
    label(c, 48, 425, "03     CHECK THE FINISHED SHAPE", 5, TEAL)
    label(
        c,
        48,
        415,
        "Rod spacing 151. Target 318 clear width, 288 from rod centres to floor.",
    )
    label(
        c,
        48,
        406,
        "Baste and test first. Verify 4 mm rods slide through C after stitching.",
    )
    label(c, 48, 202, "SCALE CHECK    /    100 x 100", 5, ORANGE)
    shape(c, rect(48, 91, 100, 100))
    label(c, 59, 137, "Measure both axes at 100%.", 4)
    label(
        c,
        58,
        65,
        "A4 tiles run left to right, then down. Match four corner crosses per tile.",
        4,
    )
    label(c, 385, 639, "B    /    End", 9)
    label(c, 385, 627, "Two mirrored pairs", 5)
    label(c, 385, 616, "One pair shell, one lining", 4)
    label(c, 385, 593, "Opening    151", 5, TEAL)
    label(c, 385, 581, "Height       284", 5, TEAL)
    label(c, 385, 569, "Floor           29", 5, TEAL)
    label(c, 385, 545, "Rear inset    20", 4)
    label(c, 385, 535, "Front inset 102", 4)
    label(c, 395, 405, "BACK   284.7", 4, TEAL, 94)
    label(c, 424, 420, "FRONT   301.8", 4, TEAL, 70)
    for xx in (359, 400):
        shape(c, rect(xx, 19, 36, 310))
        line(c, xx + 18, 19, xx + 18, 329, ORANGE)
        for yy in (24, 324):
            line(c, xx, yy, xx + 36, yy, ORANGE, 0.28)
        for k in (10, 26):
            line(c, xx + k, 24, xx + k, 324, TEAL, 0.25)
        label(
            c,
            xx + 7,
            37,
            "C     /     310 x 36     /     ONE LINING STRIP HERE",
            4,
            INK,
            90,
        )
        label(
            c,
            xx + 24,
            37,
            "Turn 5 at ends. Fold along orange. Sew on teal.",
            3.7,
            TEAL,
            90,
        )
    shape(c, rect(449, 19, 76, 336))
    line(c, 487, 19, 487, 355, ORANGE)
    for yy in (29, 345):
        line(c, 449, yy, 525, yy, ORANGE)
    for xx in (459, 515):
        line(c, xx, 29, xx, 345, TEAL, 0.32)
    label(c, 471, 45, "D    /    336 x 76     /     Floor sleeve", 6, INK, 90)
    label(c, 481, 45, "Cut one lining strip. Turn 10 at both short ends.", 4, INK, 90)
    label(c, 498, 45, "Fold on orange. Join on teal. Turn right side out.", 4, TEAL, 90)
    label(c, 507, 45, "Slide in 310 x 23 stiffener after assembly.", 4, TEAL, 90)
    label(
        c,
        6,
        673,
        "OPENPLOTTER    /    TEXTILE RECEIVER     +     REV A      /     FIT STUDY",
        6,
    )
    label(
        c,
        6,
        7,
        "PRINT ACTUAL SIZE     /     CONFIRM 100 mm     /     See docs/fabric.md for sewing and loaded checks.",
        4,
        TEAL,
    )


def pdf(tiled):
    name = "fabric-a4" if tiled else "fabric-pattern"
    w, h = (210, 297) if tiled else (560, 710)
    c = Canvas(str(OUT / (name + ".pdf")), pagesize=(w * mm, h * mm), invariant=1)
    c.setTitle(
        "OpenPlotter | Fabric receiver | " + ("A4 tiles" if tiled else "Full pattern")
    )
    c.setAuthor("OpenPlotter")
    for i in range(9 if tiled else 1):
        c.scale(mm, mm)
        if tiled:
            row, col = divmod(i, 3)
            code = f"{'ABC'[row]}{col + 1}"
            label(c, 13, 282, "OPENPLOTTER   /   FABRIC    +    " + code, 5)
            label(
                c,
                13,
                271,
                "Trim on the corner crosses or overlap by 10. Join matching grid lines.",
                3.3,
                TEAL,
            )
            label(c, 13, 18, "100 mm", 3.2)
            line(c, 13, 14, 113, 14)
            for x in (13, 113):
                line(c, x, 12, x, 16)
            for a in range(3):
                for b in range(3):
                    c.setFillColor(HexColor(TEAL if (row, col) == (a, b) else PALE))
                    c.rect(175 + b * 7, 20 - a * 5, 6, 4, fill=1, stroke=0)
            c.saveState()
            p = c.beginPath()
            p.rect(10, 28, 190, 240)
            c.clipPath(p, stroke=0, fill=0)
            c.translate(15 - col * W, 33 - (2 - row) * H)
            pattern(c)
            c.restoreState()
            for x in (15, 195):
                for y in (33, 263):
                    line(c, x - 4, y, x + 4, y, ORANGE, 0.2)
                    line(c, x, y - 4, x, y + 4, ORANGE, 0.2)
        else:
            c.translate(10, 10)
            pattern(c)
        c.showPage()
    c.save()


if __name__ == "__main__":
    pdf(False)
    pdf(True)
