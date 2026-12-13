"""Rebuild the illustrated paper worksheet in the full simulation environment."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

INK = "#153749"
SECOND = "#436372"
GREEN = "#096C62"
ORANGE = "#AD451F"
LIGHT = "#EAF3EF"
RULE = "#92A8AB"
W = 273


def build(path):
    c = Canvas(str(path), pagesize=landscape(A4), invariant=True)
    c.setTitle("OpenPlotter / Ink and stock / Three bench cards")

    def text(x, y, s, size=10, col=INK, bold=False, align="left"):
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.setFillColor(HexColor(col))
        {"left": c.drawString, "mid": c.drawCentredString, "right": c.drawRightString}[
            align
        ](x * mm, (210 - y) * mm, s)

    def line(x, y, X, Y, col=RULE, width=0.23):
        c.setLineWidth(width * mm)
        c.setStrokeColor(HexColor(col))
        c.line(x * mm, (210 - y) * mm, X * mm, (210 - Y) * mm)

    def box(x, y, w, h, col=LIGHT):
        c.setFillColor(HexColor(col))
        c.rect(x * mm, (210 - y - h) * mm, w * mm, h * mm, fill=1, stroke=0)

    def field(x, y, w, s):
        text(x, y, s, 9, SECOND, True)
        line(
            x + c.stringWidth(s, "Helvetica-Bold", 9) / mm + 2, y + 0.4, x + w, y + 0.4
        )

    def head(n, label, filename):
        text(12, 14, "OPENPLOTTER     /     INK AND STOCK", 10, GREEN, True)
        text(
            285, 14, f"0{n}    /    03      +      {filename}", 10, GREEN, True, "right"
        )
        line(12, 17, 285, 17, GREEN, 0.6)
        text(12, 27, label, 20, INK, True)
        field(193, 26, 92, "Run ID")
        text(
            12,
            200,
            "Bench worksheet only     /     Keep out of the feeder     /     Print A4 landscape at actual size",
            9,
            SECOND,
        )
        text(
            285, 200, "Blank = unknown     /     Yes = fault", 9, ORANGE, True, "right"
        )

    def table(y, headers, widths, keys, h=8):
        assert sum(widths) == W
        yy = y + 8 + len(keys) * h
        box(12, y, W, 8)
        x = 12
        for i, (name, w) in enumerate(zip(headers, widths, strict=True)):
            line(x, y, x, yy)
            text(x + w / 2, y + 5.3, name, 8.5, INK, True, "mid")
            x += w
        line(x, y, x, yy)
        line(12, y, x, y)
        for j, row in enumerate(keys):
            y0 = y + 8 + j * h
            line(12, y0, x, y0)
            for i, s in enumerate(row):
                text(
                    12 + sum(widths[:i]) + widths[i] / 2,
                    y0 + h * 0.65,
                    str(s),
                    9,
                    GREEN,
                    True,
                    "mid",
                )
        line(12, yy, x, yy)

    def arrow(x, y, w):
        line(x, y, x + w, y, ORANGE, 0.6)
        line(x + w - 2, y - 1.3, x + w, y, ORANGE, 0.6)
        line(x + w - 2, y + 1.3, x + w, y, ORANGE, 0.6)

    head(1, "Mount, timing and line quality", "setup.csv   +   head.csv")
    text(
        12,
        35,
        "Use one stock face, nib, speed and holder throughout. Retain the proof, a clean follower and video at the recorded frame rate.",
    )
    for y, keys in [
        (46, ("Pen / SKU", "Nib", "Ink / age")),
        (56, ("Stock / lot", "gsm and face", "Speed in mm/s")),
        (
            66,
            (
                "Holder / height / tip force",
                "Conditions / date",
                "Artwork / full proof ID",
            ),
        ),
    ]:
        for i, k in enumerate(keys):
            field(12 + i * 92, y, 89, k)
    text(
        12,
        78,
        "01    Watch the tip and the first XY movement together",
        13,
        GREEN,
        True,
    )
    box(12, 82, 88, 25)
    line(17, 101, 95, 101, SECOND, 0.5)
    for x, base in [(23, 101), (54, 94), (83, 94)]:
        box(x - 1.8, 85, 3.6, base - 88, INK)
        line(x, base - 3, x, base, INK, 0.8)
    arrow(61, 90, 13)
    text(23, 105, "Settled", 8, INK, False, "mid")
    text(54, 105, "Clear", 8, INK, False, "mid")
    text(83, 105, "Travel", 8, INK, False, "mid")
    text(
        105,
        87,
        "Count frames from the first visible downward movement to both settling and drawing.",
        10,
    )
    text(
        105,
        94,
        "Start a new count at upward movement for clearance and travel. Measure the smallest raised gap.",
        10,
    )
    text(
        105,
        101,
        "Keep the table in frames, even for slow-motion footage. Record the original capture fps.",
        10,
    )
    field(12, 115, 78, "Capture fps")
    field(103, 115, 85, "Gap error in mm")
    field(198, 115, 87, "Clock error in s")
    table(
        120,
        [
            "Site",
            "Settled f",
            "Draw f",
            "Clear f",
            "Travel f",
            "Gap mm",
            "Video / timecode",
        ],
        [30, 33, 32, 32, 32, 32, 82],
        [[s] for s in ["Left", "Centre", "Right"]],
    )
    text(
        12,
        163,
        "02    Inspect the full pen proof, then the clean follower",
        13,
        GREEN,
        True,
    )
    table(
        168,
        [
            "Missed / 48",
            "Tails / 48",
            "Wet drag?",
            "Bleed?",
            "Roller ink?",
            "Poor detail?",
            "Binding?",
        ],
        [39] * 7,
        [[]],
        9,
    )
    text(
        12,
        192,
        "Check both faces. Circle the first damaged hatch or turn on the proof. A longer drying delay cannot repair a travel tail.",
        10,
    )
    c.showPage()
    head(2, "Ink transfer and sliding contact", "contacts.csv")
    text(
        12,
        35,
        "Use two fresh wet patches per row. Measure each actual age from final ink to first touch. Handle sheets only after raised, parked Idle.",
    )
    for i in range(2):
        x = 12 + i * 139
        box(x, 41, 134, 31)
        for j in range(4):
            line(x + 5, 63 + j, x + 41, 63 + j, SECOND, 0.4)
        for j in range(7):
            line(x + 16 + j, 60, x + 16 + j, 63, ORANGE, 0.55)
        for j in range(4):
            line(x + 5, 51 + j, x + 41, 51 + j, GREEN, 0.4)
        if i:
            arrow(x + 13, 47, 20)
        else:
            for u in (13, 31):
                line(x + u, 56, x + u, 60, ORANGE, 0.5)
                for side in (-1, 1):
                    line(x + u + side, 58.5, x + u, 60, ORANGE, 0.5)
        text(
            x + 45,
            48,
            "Slide once by 20 mm" if i else "Press for 60 seconds",
            11,
            INK,
            True,
        )
        text(
            x + 45,
            55,
            "Move the witness stack together."
            if i
            else "Lift straight up without sliding.",
            9,
        )
        text(
            x + 45,
            62,
            "Inspect for smeared or copied ink."
            if i
            else "Check for ink offset and sticking.",
            9,
        )
        text(x + 45, 68, "Give each patch a unique label.", 9, SECOND)
    text(
        12,
        80,
        "Lay a clean same-stock sheet over the proof with eight blanks above it. Keep the load and paper face identical. Record actual ages in seconds.",
        10,
    )
    table(
        85,
        [
            "Target s",
            "Pair",
            "Press ID",
            "Age s",
            "Offset?",
            "Stuck?",
            "Slide ID",
            "Age s",
            "Smear?",
        ],
        [23, 16, 53, 24, 26, 26, 53, 24, 28],
        [[age, r] for age in (15, 30, 60) for r in range(1, 4)],
        9,
    )
    text(
        12,
        181,
        "Use the shortest consistent group only to plan a supervised page trial. Retest any contradictory later mark.",
        10,
        INK,
        True,
    )
    text(
        12,
        189,
        "For custom times cross out the target labels and write the new values. Leave unused rows blank.",
        9,
        SECOND,
    )
    line(252, 186, 272, 186, GREEN, 0.55)
    for x in (252, 272):
        line(x, 184, x, 188, GREEN, 0.55)
    text(262, 182, "20 mm check", 8, GREEN, True, "mid")
    c.showPage()
    head(3, "Time and inspect the output pages", "pages.csv")
    text(
        12,
        35,
        "Use the densest real artwork. Check the receiver empty and nearly full. Verify the underside of each next page and the final witness.",
    )
    x = 12
    for i, (label, w) in enumerate(
        [
            ("Feed", 39),
            ("Plot to Idle", 66),
            ("Dry", 39),
            ("Eject to seat", 64),
            ("Service", 65),
        ]
    ):
        box(x, 41, w - 1, 11, [GREEN, INK, ORANGE, INK, GREEN][i])
        text(x + w / 2, 48, label, 10, "#FFFFFF", True, "mid")
        x += w
    text(
        12,
        60,
        "Log each second once. Add only extra hands-on work to service. Tip idle overlaps these phases and stays out of the total.",
        10,
    )
    table(
        66,
        [
            "No.",
            "Sheet ID",
            "Feed",
            "Plot",
            "Dry",
            "Eject",
            "Service",
            "Tip idle",
            "Skip?",
            "Offset?",
            "Smear?",
            "Marks?",
            "Stuck?",
            "Fault?",
        ],
        [12, 34, 17, 21, 16, 17, 21, 21, 17, 20, 20, 20, 18, 19],
        [[j] for j in range(1, 11)],
        9,
    )
    text(
        12,
        172,
        "All times in seconds. Record zero for a measured absence of service. Stop for a fault. Keep the original sheet order and unresolved entries.",
        10,
    )
    field(12, 182, 273, "Evidence / page numbers / first visible fault")
    field(12, 192, 273, "Service work / nib condition / next experiment")
    c.showPage()
    c.save()


if __name__ == "__main__":
    build(Path(__file__).with_name("card.pdf"))
