"""Make the A4 bench kit and illustrated instructions with ReportLab."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

D = Path(__file__).parent
ink, green, rust, grey = "#123143", "#057669", "#B44628", "#516C76"


def diagram():
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 570" width="1120" height="570" font-family="DejaVu Sans,sans-serif">'
    ]

    def rect(x, y, w, h, col, r=0):
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}" rx="{r}"/>'
        )

    def label(x, y, s, size=18, col=ink, weight=400):
        parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" font-weight="{weight}">{s}</text>'
        )

    def line(x, y, u, v, c=ink, t=2):
        parts.append(
            f'<path d="M{x} {y}L{u} {v}" fill="none" stroke="{c}" stroke-width="{t}"/>'
        )

    def arrow(x, y, u, v, c):
        line(x, y, u, v, c, 3)
        if x == u:
            for e in (-6, 6):
                line(u + e, v - 10, u, v, c, 3)
        else:
            for e in (-6, 6):
                line(u - 10, v + e, u, v, c, 3)

    def wheel(x, y, r, c):
        for radius, colour in [(r, c), (r * 0.66, "#F8F9F5"), (r * 0.29, c)]:
            parts.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{colour}"/>')
        line(x, y - r * 0.72, x, y - r * 0.96, "#FFFFFF", 3)

    rect(0, 0, 1120, 570, "#F2F3EF")
    rect(0, 0, 1120, 106, ink)
    label(
        32,
        33,
        "OPENPLOTTER    /    POCKET EXIT     +     UNPOWERED CHECK",
        14,
        "#90D8BF",
        700,
    )
    label(32, 79, "Do both tyres grip the page?", 34, "white", 700)
    label(751, 76, "X −140 mm     /     X +140 mm", 19, "white")
    for x in (20, 568):
        rect(x, 125, 531, 330, "white", 14)
    label(42, 161, "01    Pull the paper towards you", 23, ink, 700)
    label(590, 161, "02    Check the loaded idler", 23, ink, 700)
    label(42, 190, "Compare raised and lowered readings.", 16, grey)
    label(590, 190, "Pin the upper shaft up. Pull the runner level.", 16, grey)
    wheel(170, 257, 41, green)
    wheel(170, 345, 41, ink)
    wheel(94, 271, 24, grey)
    rect(124, 299, 295, 5, "#F0A539")
    arrow(421, 301, 509, 301, rust)
    label(240, 251, "Top tyre stays still", 17, green, 700)
    line(231, 247, 209, 247, green)
    label(237, 358, "Bottom wheel turns", 17, ink, 700)
    line(227, 353, 210, 350, ink)
    label(389, 284, "4 mm stroke", 16, rust)
    label(43, 426, "Use two strips. Measure one side at a time.", 17, ink)
    wheel(681, 241, 29, green)
    wheel(681, 334, 29, ink)
    wheel(958, 334, 29, grey)
    rect(656, 297, 387, 8, ink)
    rect(740, 235, 50, 62, "#FFD893", 5)
    for j in range(5):
        line(740, 244 + 10 * j, 790, 244 + 10 * j, "#B66D0A", 1)
    arrow(765, 213, 765, 283, rust)
    label(810, 238, "Known mass", 16, rust, 700)
    label(810, 260, "over the runner", 16, grey)
    arrow(1045, 301, 1083, 301, rust)
    line(681, 375, 958, 375, grey, 1)
    for i in (681, 958):
        line(i, 368, i, 382, grey)
    label(731, 366, "100 mm centres", 15, grey)
    label(590, 426, "Allow for drag at the extra support as well.", 17, ink)
    rect(20, 473, 1079, 79, "#DDEDE7", 12)
    label(
        40,
        505,
        "Running pull   −   open baseline   −   2 × rolling drag   =   estimated useful pull",
        21,
        green,
        700,
    )
    label(
        40,
        534,
        "Use conservative bounds. A down switch can close while the tyre is still 0.23 mm above the sheet.",
        16,
        ink,
    )
    (D / "grip.svg").write_text("\n".join(parts + ["</svg>"]) + "\n")


def template():
    c = Canvas(str(D / "bench.pdf"), pagesize=A4, invariant=1)
    c.setTitle("OpenPlotter   /   Pocket exit bench cards")

    def text(x, y, s, size=9, col=ink, b=False):
        c.setFillColor(HexColor(col))
        c.setFont("Helvetica-Bold" if b else "Helvetica", size)
        c.drawString(x * mm, (297 - y) * mm, s)

    def line(x, y, u, v, col=grey, t=0.42):
        c.setStrokeColor(HexColor(col))
        c.setLineWidth(t)
        c.line(x * mm, (297 - y) * mm, u * mm, (297 - v) * mm)

    def box(x, y, w, h, col=ink):
        line(x, y, x + w, y, col)
        line(x, y + h, x + w, y + h, col)
        for a in (x, x + w):
            line(a, y, a, y + h, col)

    def page(i, s):
        text(
            15,
            15,
            f"OPENPLOTTER    /    EXIT GRIP     +     {i}  OF  3",
            9,
            green,
            True,
        )
        text(15, 27, s, 18, ink, True)
        line(15, 280, 115, 280, ink, 0.9)
        for x in (15, 115):
            line(x, 278, x, 282, ink)
        text(121, 281, "100 mm    /    A4    /    actual size", 9)

    page(1, "Blank pull strips    /    14 x 128 mm")
    text(
        15,
        37,
        "Turn this template 90 degrees over clean A4 stock. Cut the strips along the 210 mm dimension.",
    )
    text(
        15,
        43,
        "The top end goes into the nip. Leave the first 20 mm free of ink, glue, tape, cuts and folds.",
    )
    for i in range(12):
        x = 21 + 14 * i
        box(x, 57, 14, 128)
        text(x + 4, 54, str(i // 2 + 1) + ("R" if i % 2 else "L"), 8, green, True)
        text(x + 4, 178, str(i // 2 + 1) + ("R" if i % 2 else "L"), 8, green)
        line(x + 7, 161, x + 7, 172, green)
    for y, s in ((57, "0"), (62, "5"), (66, "9")):
        line(16, y, 21, y, rust)
        text(11, y + 0.8, s, 7, rust)
    text(
        15,
        198,
        "1    Keep both strips in place. On each, align a tiny edge mark 9 mm from the back end with the axle.",
        9,
        ink,
        True,
    )
    text(
        15,
        206,
        "2    Pull one strip level towards the front. End at 5 mm remaining. Keep the other strip slack.",
        9,
        ink,
        True,
    )
    text(
        15,
        214,
        "3    Watch both wheels. Reject upper shaft movement, an idler that slides or any contact with other parts.",
        9,
        ink,
        True,
    )
    text(
        15,
        229,
        "Use the edge marks only outside the wheel tracks. Never place a printed edge or a thick marker line under a tyre.",
    )
    text(
        15,
        236,
        "Pin the lift before placing or removing a strip. Disconnect power. Keep fingers, tools and hanging loads clear.",
    )
    text(15, 253, "Pair number / paper / face / dry time")
    line(15, 264, 195, 264)
    c.showPage()
    page(2, "Bench tools    /    transfer dimensions only")
    text(
        15,
        38,
        "Cut a flat 20 mm wide leaf from springy scrap. Clamp 20 mm. Apply the force 40 mm beyond the clamp.",
    )
    box(17, 52, 65, 20)
    line(37, 52, 37, 72, rust)
    line(77, 52, 77, 72, green)
    text(19, 63, "CLAMP", 8)
    text(43, 63, "40 mm free", 9)
    text(91, 58, "Light thread at green line, 5 mm from tip.", 9)
    text(91, 65, "Remove burrs. Never use cracked material.", 9)
    text(17, 86, "Pointer scale    /    mm only", 10, green, True)
    box(17, 91, 62, 19)
    for j in range(-5, 21):
        x = 30 + j
        line(x, 92, x, 99 if j % 5 == 0 else 96)
        if j % 5 == 0:
            text(x - 1.9, 103, str(j), 6)
    text(90, 97, "Fix to the handle. Read the thread position.", 9)
    text(90, 104, "Calibrate against mass before and after use.", 9)
    text(17, 127, "Idler runner    /    14 x 140 mm", 10, green, True)
    box(17, 136, 140, 14)
    for x, s in ((26, "0"), (62, "+36"), (126, "+100")):
        line(x, 136, x, 150, green)
        text(x - 2, 134, s, 7, green)
    line(22, 136, 22, 150, rust)
    text(18, 156, "End", 7, rust)
    text(52, 156, "Load centre", 7)
    text(113, 156, "Second roller", 7)
    text(
        17,
        167,
        "Zero is the exit axle at the start. At the end align the red rule with that axle. Forward travel goes right.",
    )
    text(
        17,
        174,
        "Use a stiff flat blank with a fresh paper underside. Maximum finished thickness 2 mm. Measure actual mass and balance.",
    )
    text(
        17,
        187,
        "Calibration    /    include the hanger and all thread below the force point",
        10,
        green,
        True,
    )
    for i, s in enumerate(
        ["Total g", "mN", "Rise mm", "Fall mm", "Repeat mm", "Error g"]
    ):
        text(18 + i * 29, 197, s, 8, ink, True)
    for j in range(9):
        line(17, 200 + j * 8, 191, 200 + j * 8)
    for j in range(7):
        line(17 + j * 29, 200, 17 + j * 29, 264)
    c.showPage()
    page(3, "Record    /    one row per side and trial")
    text(15, 39, "Date / operator / paper / grain / face / humidity")
    line(15, 48, 195, 48)
    text(15, 57, "Tube / spring / switch / loom / tread condition / temperature")
    line(15, 66, 195, 66)
    text(
        15,
        77,
        "Runner g / balance mm / reaction range mN / speed / calibration error g",
    )
    line(15, 86, 195, 86)
    text(
        15,
        98,
        "Use gram equivalents for pull readings. Record E_DOWN separately from observed two-sided grip.",
    )
    heads = [
        "Side",
        "Phase",
        "Down?",
        "Open g",
        "Run g",
        "Roll g",
        "Net mN",
        "Mark / slip",
    ]
    for i, s in enumerate(heads):
        text(16 + i * 22, 109, s, 8, ink, True)
    for j in range(17):
        line(15, 112 + j * 7.5, 191, 112 + j * 7.5)
    for j in range(9):
        line(15 + j * 22, 112, 15 + j * 22, 232)
    text(15, 243, "Page drag upper limit / edge share / worse margin / reject reason")
    line(15, 253, 195, 253)
    text(
        15,
        265,
        "Bench screening only. Remove every temporary tool and weight before any powered test.",
        9,
        rust,
        True,
    )
    c.save()


if __name__ == "__main__":
    diagram()
    template()
