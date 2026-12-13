"""Build the A4 bench booklet. The evaluator reads CSV and needs no PDF library."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from dry import layout

HERE = Path(__file__).resolve().parent
INK = "#163644"
TEAL = "#056C63"
RED = "#A33E22"
FAINT = "#E6EFED"
LINE = "#9FB5BA"
W, H = A4


def booklet():
    c = Canvas(str(HERE / "form.pdf"), pagesize=A4, invariant=True)
    c.setTitle("OpenPlotter / Dry batch record")

    def text(x, y, s, size=10, bold=False, col=INK, limit=563):
        font = "Helvetica-Bold" if bold else "Helvetica"
        if stringWidth(s, font, size) + x > limit:
            raise ValueError((x, y, s))
        c.setFont(font, size)
        c.setFillColor(HexColor(col))
        c.drawString(x, H - y, s)

    def box(x, top, w, h, col=None):
        if col:
            c.setFillColor(HexColor(col))
        c.setStrokeColor(HexColor(LINE))
        c.setLineWidth(0.55)
        c.rect(x, H - top - h, w, h, fill=int(bool(col)), stroke=1)

    def line(x1, y, x2=562):
        c.setStrokeColor(HexColor(LINE))
        c.setLineWidth(0.6)
        c.line(x1, H - y, x2, H - y)

    def head(title, number):
        text(33, 35, "OPENPLOTTER   /   HAND-OPERATED A4", 10, True, TEAL)
        text(385, 35, "POCKET TRIAL    /    NO POWER", 10, True, RED)
        line(33, 46)
        text(33, 78, title, 22, True)
        line(33, 795)
        text(
            33,
            813,
            "Keep all pages, including stops, exclusions and retries. Use a fresh booklet for a new run.",
            9,
        )
        text(516, 813, f"{number:02} / 07", 10, True)

    def check(y, caption):
        box(35, y - 9, 10, 10)
        text(54, y, caption)

    head("01    Set up a dry trial", 1)
    text(
        33,
        104,
        "One setup, one paper lot, one uninterrupted series. Record before the first attempt.",
        11,
        True,
    )
    for i, name in enumerate(
        [
            "Run ID / date",
            "Operator",
            "Machine revision / fixture",
            "Paper lot / weight / grain",
            "Conditions / fixed marks",
            "Photo or video references",
        ]
    ):
        y = 137 + 31 * i
        text(33, y, name, 10, True)
        line(169, y + 2)
    text(33, 326, "Measurement error bounds per reading", 14, True, TEAL)
    for x, n in (
        (33, "Edge ±               mm"),
        (206, "Entry ±               mm"),
        (387, "Time ±               ms"),
    ):
        box(x, 339, 157, 31)
        text(x + 10, 359, n, 11, True)
    text(
        33,
        389,
        "Use positive limits from repeat checks. Unknown error means the result is incomplete.",
        10,
    )
    text(33, 425, "Isolate and prepare", 14, True, TEAL)
    check(
        451,
        "Low, restrained bench. Isolate USB, motor and logic supplies. Remove pen and support lifts.",
    )
    check(
        475,
        "Disconnect drive couplings. Use accessible hand controls only. Keep hands outside nips.",
    )
    check(
        499,
        "Receiver fixed and empty. Mark the seam, drop line and edge stations. Set a fixed camera.",
    )
    check(
        523,
        "Label fresh dry blanks 1-34 in advance. Use 35-104 only for a predeclared extended trial.",
    )
    text(33, 560, "Three stop drills before moving any paper", 14, True, TEAL)
    text(
        33,
        581,
        "Use a visible cue with the rig stationary. Record HELD or CONTINUED and note the reason.",
    )
    for i, s in enumerate(
        ["No paper available", "Path marked blocked", "Tail marked retained"]
    ):
        y = 614 + 30 * i
        text(33, y, s, 10, True)
        line(150, y + 2)
    text(33, 716, "Stop on a fault or doubt", 14, True, RED)
    text(
        33,
        737,
        "Leave the remaining rows marked not_run. Never erase a failed attempt. A new trial needs",
    )
    text(
        33,
        753,
        "a fresh record and inspection. These checks cannot certify powered feeding or automatic use.",
    )
    text(
        33,
        779,
        "Sequence       A  /  1 sheet       B  /  3 sheets       T01-T03  /  10 each       Optional T04-T10",
        10,
        True,
    )
    c.showPage()
    batches = {}
    for batch, slot, key in layout(3):
        batches.setdefault(batch, []).append((slot, key))
    batches["_____"] = [(str(i), "") for i in range(1, 11)]
    for num, (batch, rows) in enumerate(batches.items(), 2):
        head(
            f"Batch  {batch}     /     {len(rows)} dry sheet"
            + ("s" if len(rows) > 1 else ""),
            num,
        )
        text(33, 109, "Run ID", 10, True)
        line(77, 111, 292)
        text(310, 109, "Evidence", 10, True)
        line(370, 111)
        check(
            139,
            "Drives isolated, receiver empty, arms supported, blank IDs checked before loading.",
        )
        check(
            162,
            "Mark both edges at the same stations. Check for visible skew and clean reversals.",
        )
        text(
            33,
            190,
            "Two slow full reversals per sheet for T01. Use one for every other batch.",
            11,
            True,
            TEAL,
        )
        widths = [29, 29, 47, 52, 52, 55, 55, 55, 155]
        assert sum(widths) == 529
        x = 33
        for title, w in zip(
            (
                "Slot",
                "ID",
                "Found",
                "L mm",
                "R mm",
                "Entry",
                "Drop",
                "Seat",
                "Result + note reference",
            ),
            widths,
            strict=True,
        ):
            box(x, 205, w, 25, FAINT)
            text(x + 5, 222, title, 9, True, limit=x + w)
            x += w
        for i in range(10):
            y = 230 + i * 29
            x = 33
            for w in widths:
                box(x, y, w, 29, FAINT if i >= len(rows) else None)
                x += w
            if i < len(rows):
                text(40, y + 19, rows[i][0], 10, True)
                text(68, y + 19, rows[i][1], 10, True)
            else:
                text(467, y + 19, "Outside batch", 9, False, TEAL)
        text(
            33,
            543,
            "Found = actual ID in delivery order. L / R = signed origin errors. Entry = smaller corner depth in mm.",
            9.8,
        )
        text(
            33,
            560,
            "Time in ms from release. Drop = first tip crossing at Z -166. Seat = final rest at the bottom.",
            9.8,
        )
        text(
            33,
            583,
            "Write ok only after the path clears, the page seats independently and both faces pass inspection.",
            10,
            True,
        )
        text(
            33,
            602,
            "Otherwise record all defects, e.g. jam+exit+crease. Use excluded only with a recorded reason.",
            10,
        )
        text(
            33,
            621,
            "Stop on any touch-up, hang, double, skew, mark or uncertain reading. Mark unused slots not_run.",
            10,
            True,
            RED,
        )
        text(
            33,
            657,
            "Notes    /    sheet ID, stage, damage, interventions and evidence",
            12,
            True,
            TEAL,
        )
        for y in range(684, 779, 23):
            line(33, y)
        c.showPage()
    c.save()


if __name__ == "__main__":
    booklet()
