"""Regenerate the study illustration and two separate A4 target sheets."""

from pathlib import Path

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

from climate import strain

BASE = Path(__file__).resolve().parent
INK = "#173a43"
SOFT = "#526769"
TEAL = "#007b73"
ORANGE = "#b2421b"
s = [
    """<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="760" viewBox="0 0 1120 760" role="img" aria-labelledby="title desc">
<title id="title">Paper expansion and the two travel checks</title>
<desc id="desc">A 180 mm span of one stock, starting at 50 percent RH, grows about 0.39 mm across grain at 60 percent RH compared with 0.08 along the grain. Two diagrams contrast one-way travel of the same marks with a return-only diagnostic using two rows.</desc>
<rect width="1120" height="760" fill="#f6f4ed"/>
<g font-family="DejaVu Sans, sans-serif">"""
]


def text(x, y, label, size=16, col=INK, bold=False, align="start"):
    weight = 700 if bold else 400
    s.append(
        f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}" fill="{col}" font-weight="{weight}">{label}</text>'
    )


def rule(x, y, x2, y2, c="#ccd6d2", w=1, dash="none"):
    s.append(
        f'<path d="M{x},{y} L{x2},{y2}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>'
    )


def rect(x, y, w, h, c):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="5"/>')


def dot(x, y, c, r=5):
    s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')


def plot():
    text(42, 44, "OPENPLOTTER    /    PAPER TRAVEL", 16, TEAL, True)
    text(42, 90, "How much can a 180 mm span change?", 32, INK, True)
    text(
        42,
        121,
        "One 80 g/m² office stock at 23 °C    ·    Start at 50% RH    ·    Equilibrium model",
        18,
        SOFT,
    )
    X = lambda r: 110 + (r - 40) * 29
    Y = lambda v: 297 - v * 290
    rect(110, 239, 580, 116, "#e2eee6")
    for v in (-0.4, -0.2, 0, 0.2, 0.4):
        rule(110, Y(v), 690, Y(v), INK if v == 0 else "#bdcfc8")
        text(95, Y(v) + 5, f"{v:+.1f}" if v else "0", 15, SOFT, False, "end")
    text(60, 155, "mm", 14, SOFT)
    for rh in range(40, 61, 5):
        rule(X(rh), 166, X(rh), 426)
        text(X(rh), 451, str(rh), 15, SOFT, False, "middle")
    text(400, 478, "Final relative humidity (%)", 16, INK, True, "middle")
    for axis, col in [("CD", ORANGE), ("MD", TEAL)]:
        pts = " ".join(
            f"{X(r / 10):.2f},{Y(180 * strain(50, r / 10, axis)):.2f}"
            for r in range(400, 601)
        )
        s.append(
            f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="4"/>'
        )
        for r in (40, 45, 50, 55, 60):
            dot(X(r), Y(180 * strain(50, r, axis)), col)
    for i, (name, col, delta) in enumerate(
        [("Across grain", ORANGE, "+0.39 mm"), ("Along grain", TEAL, "+0.08 mm")]
    ):
        y = 190 + 107 * i
        rule(751, y - 6, 779, y - 6, col, 5)
        text(795, y, name + " at 60%", 18, col, True)
        text(795, y + 39, delta, 29, INK, True)
    rect(751, 382, 30, 24, "#e2eee6")
    text(795, 400, "±0.20 mm comparison band", 16, INK)
    text(751, 435, "Uniform free change only.", 15, SOFT)
    text(751, 457, "No timing or slip prediction.", 15, SOFT)
    rule(42, 504, 1078, 504, INK)
    for x, name in (
        (42, "01   Same dots, two stops"),
        (585, "02   Two rows at one stop"),
    ):
        text(x, 543, name, 20, INK, True)
        rect(x, 564, 231, 160, "#e4e6dc")
        rule(x + 6, 682, x + 225, 682, SOFT, 2, "5 4")
        text(x + 242, 688, "Nip", 15, SOFT)
        for dx in (27, 204):
            if x == 42:
                rule(x + dx, 581, x + dx, 700, ORANGE, 2)
                dot(x + dx, 581, TEAL)
                dot(x + dx, 700, ORANGE)
            else:
                dot(x + dx, 587, TEAL)
                dot(x + dx, 653, TEAL)
    text(157, 631, "180 mm", 19, INK, True, "middle")
    text(157, 659, "towards front", 14, SOFT, False, "middle")
    text(284, 587, "Start at Y +153", 16, TEAL, True)
    text(284, 715, "Finish at Y −27", 16, ORANGE, True)
    text(700, 626, "100 mm", 19, INK, True, "middle")
    text(827, 593, "Far row Y +144", 16, TEAL, True)
    text(827, 659, "Near row Y +44", 16, TEAL, True)
    text(
        1078,
        747,
        "Top views    /    machine Y in mm    /    not to scale",
        13,
        SOFT,
        False,
        "end",
    )
    (BASE / "climate.svg").write_text("\n".join(s + ["</g></svg>\n"]))


def target(path, title, heights):
    pdf = Canvas(str(BASE / path), pagesize=landscape(A4), invariant=1)
    pdf.setTitle(title)
    for y in heights:
        for x in (28.5, 268.5):
            pdf.circle(x * mm, (y + 7.5) * mm, 1.5 * mm, fill=1, stroke=0)
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    plot()
    target("travel.pdf", "One-way travel   /   153 to -27", [153])
    target("rows.pdf", "Two-row strain diagnostic   /   144 and 44", [144, 44])
