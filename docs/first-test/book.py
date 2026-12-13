"""Print one A4 bench record for a wheel comparison."""

from pathlib import Path

from hand import book as b
from hand.book import ACC, GREY, INK, TEAL, WHITE, image, line, note, rect, text
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "cad/out"


def page(i, title):
    c = b.c
    c.scale(b.mm, b.mm)
    text(12, 197, "OPENPLOTTER    /    FIRST HARDWARE TEST", 3.3, TEAL, True)
    text(285, 197, f"JIG    /    0{i}", 3.3, ACC, True, True)
    text(12, 182, title, 8, INK, True)
    line(12, 176, 285, 176, INK, 0.45)
    line(12, 14, 285, 14, GREY)
    text(12, 8, "HAND DRIVE ONLY    /    DIMENSIONS IN mm", 2.8, GREY, True)
    text(285, 8, "UNBUILT PROTOTYPE    /    RECORD ACTUAL FIT", 2.8, GREY, True, True)


def fit():
    page(1, "Which bearing pocket fits your printer?")
    image(HERE.parent / "hardware/fit.jpg", 12, 82, 164, 90)
    x, y = 22, 27
    rect(x, y, 135, 45, "#e6f0ef")
    b.c.setLineWidth(0.4)
    for i, w in enumerate(("22.0", "22.1", "22.2")):
        a = x + 22.5 + 45 * i
        b.c.setFillColorRGB(1, 1, 1)
        b.c.circle(a, y + 22.5, float(w) * 0.75, fill=1)
        text(a - 5, y + 21, w, 4, INK, True)
    b.c.circle(x + 6, y + 6, 2.25, fill=1)
    text(
        22,
        19,
        "Index hole at the tight end    /    Diagram enlarged to 150%",
        3.2,
        TEAL,
        True,
    )
    y = note(
        185,
        163,
        99,
        "1    Print the coupon first",
        "Use the actual material, orientation and settings planned for the bearing cheeks. Try PETG with four walls. Clear bridge sag and burrs. Check a real 608 bearing, 8 × 22 × 7. Keep it square.",
    )
    y = note(
        185,
        y,
        99,
        "2    Start loose",
        "Use the dot for orientation. Test the loose end opposite it first. Try the middle pocket, then the tightest only if needed. Press on the outer ring. Stop if the plastic cracks or the bearing binds. Check for rocking and easy removal.",
    )
    y = note(
        185,
        y,
        99,
        "3    Choose a seat",
        "The supplied jig uses 22.1. If another size works better, update BEARING_POCKET and regenerate the cheeks and plate before printing. Verify the bearing axis on the finished cheeks.",
    )
    text(185, y, "Filament / settings", 3.4, TEAL, True)
    line(185, y - 10, 284, y - 10, GREY, 0.2)
    text(185, y - 19, "Best pocket / measured fit", 3.4, TEAL, True)
    line(185, y - 29, 284, y - 29, GREY, 0.2)
    b.c.showPage()


def build():
    page(2, "Build the hand jig   /   Split handwheel on the right")
    image(OUT / "jig/jig.png", 12, 75, 157, 96)
    y = note(
        12,
        67,
        156,
        "1    Base, decks and adjuster",
        "Tap 3.2 pilots M4 and the transverse 2.5 clevis bore M3. Seat the two decks with their overhangs facing inwards, 18 apart. Slide an M4 nut into the clevis. Fit the adjuster from below. Start at a 4 gap with the spring off. The upper side of the base carries both cheeks.",
    )
    y = note(
        181,
        163,
        103,
        "2    Fit the arm",
        "From the right fit M4 × 30 through arm, 3.5 bush, free roller, 1 washer and locknut. Contact the inner race only. Fit the upper spring hook on M3 × 14 from the left. Pivot on M5 × 35 from the left through the arm, 6 bush and right cheek.",
    )
    y = note(
        181,
        y,
        103,
        "3    Install the shaft",
        "Bearing openings face out. Set the 8 × 16 × 8 test collar under the pinch on the 8 shaft. Tighten below the curved rim. Apply a single butt joint opposite the screw. Check crown, runout and seam. Aim at 0.20 above deck.",
    )
    y = note(
        181,
        y,
        103,
        "4    Retain and index",
        "Fit a 1.5 shim on each inner race and a plain collar, about 0.1 play each end. Fit the split handwheel over the right collar. Align the radial hole with its screw. Clamp with M3 × 20. Mark wheel and shaft.",
    )
    note(
        181,
        y,
        103,
        "5    Check spring travel",
        "Fit the lower hook on M3 × 10 from the right. Check rated extension before lifting. Adjust only when unloaded. Use the least pinch that feeds without slip. The arm and both bearings must move freely.",
    )
    b.c.showPage()


def test():
    page(3, "Mark the front lip twice, then reverse")
    text(12, 165, "SIDE VIEW    /    FRONT TO LEFT    /    ONE TURN", 3.3, TEAL, True)
    for i in range(2):
        b.c.saveState()
        b.c.translate(59 + 180 * i, 125)
        b.c.scale(0.80, 0.80)
        b.c.translate(0, -125)
        x = 0
        rect(x - 49, 120, 40, 5, "#d6dfdf")
        rect(x + 9, 120, 40, 5, "#d6dfdf")
        for z, r, col in [(116.9, 8.3, "#bd7b3b"), (133.3, 8, INK)]:
            b.c.setFillColor(b.HexColor(col))
            b.c.circle(x, z, r, fill=1, stroke=0)
        line(x - 55 - 52 * i, 125.25, x + 105 - 52 * i, 125.25, TEAL, 0.42)
        line(x - 49, 121, x - 49, 132, ACC, 0.65)
        if i:
            line(x - 101, 121, x - 101, 132, ACC, 0.65)
            line(x - 101, 144, x - 49, 144, INK, 0.3)
            for x1 in (x - 101, x - 49):
                line(x1, 141, x1, 147, INK, 0.3)
            text(x - 94, 148, "about 52.15", 3.6, ACC, True)
        text(
            x - 44,
            104,
            ("A    Set index upright" if not i else "B    Stop at same index"),
            3.4,
            TEAL,
            True,
        )
        b.c.restoreState()
    line(12, 97, 285, 97, GREY, 0.2)
    note(
        12,
        88,
        85,
        "Prepare the strip",
        "Cut 15 × 160 for one turn or 15 × 297 for three. Use unprinted test stock, flat and dry. Leave enough behind the nip for the full travel. Place the first mark near the leading end at the front lip.",
    )
    note(
        105,
        88,
        85,
        "Measure forward travel",
        "Turn by hand towards the front. Mark the strip at the same lip. Record the full distance between marks. Reverse the same turn count. Record the signed gap from the first mark, positive towards the front.",
    )
    note(
        198,
        88,
        85,
        "Change only the test core",
        "Keep the pinch, paper batch and measured force fixed. Inspect both faces after every pass. Use new film after moving a screw. Repeat on the final full-width assembly with both wheels at their working positions.",
    )
    text(
        12,
        22,
        "Do not use this drawing as a scale. Print one copy of page 4 for each turn count. Measure with an independent reference.",
        3.3,
        INK,
        True,
    )
    b.c.showPage()


def record():
    page(4, "Ten trials per wheel   /   Forward distances and signed returns")
    text(
        12,
        164,
        "Date ____________     Stock _____________________     Upper roller ____________     Pin pull ______ N     Turns per trial   1   /   3",
        3.7,
    )
    text(
        12,
        153,
        "Left ID __________    Right ID __________    Reading bound ± ______ mm    Temperature ______ °C    Relative humidity ______ %",
        3.7,
    )
    xs = [12, 26, 62, 98, 134, 170, 285]
    rect(12, 132, 273, 12, TEAL)
    for x, label in zip(
        xs,
        [
            "#",
            "L forward",
            "R forward",
            "L return",
            "R return",
            "Seam, dents, slip or witness marks",
        ],
    ):
        text(x + 3, 136, label, 3.5, WHITE, True)
    for i in range(10):
        y = 132 - 9 * i
        text(15, y - 6, str(i + 1), 3.2, TEAL, True)
        line(12, y - 9, 285, y - 9, GREY, 0.16)
    for x in xs:
        line(x, 132, x, 42, GREY, 0.16)
    text(
        12,
        31,
        "Mean forward     L ____________     R ____________     Absolute difference ____________     Observed spread     L __________     R __________",
        3.4,
    )
    text(
        12,
        21,
        "Save a CSV in wheels.html. Keep the raw observations. This check cannot establish 200-return registration.",
        3.3,
        ACC,
        True,
    )
    b.c.showPage()


if __name__ == "__main__":
    b.c = Canvas(str(HERE / "bench.pdf"), pagesize=landscape(A4), invariant=1)
    b.c.setTitle("OpenPlotter / First wheel trial")
    for f in (fit, build, test, record):
        f()
    b.c.save()
