"""A4 edge section, cut list and right-hand full-scale seat witness."""

from glazing import model as g
from glazing.sag import RAISED
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

ink = "#183741"
bone = "#E9E0CD"
smoke = "#648491"
accent = "#E56936"
grey = "#A8B7B5"

c = Canvas(str(g.HERE / "assembly.pdf"), pagesize=A4, invariant=1)
c.setTitle("OpenPlotter / Raised window")
c.scale(mm, mm)


def label(x, y, s, size=9, colour=ink, bold=False):
    c.setFillColor(HexColor(colour))
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size / mm)
    c.drawString(x, y, s)


def rect(x, y, w, h, col):
    c.setFillColor(HexColor(col))
    c.rect(x, y, w, h, fill=1, stroke=0)


def line(x1, y1, x2, y2, col=ink):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(0.18)
    c.line(x1, y1, x2, y2)


def title(page, name):
    label(
        14,
        281,
        "OPENPLOTTER    /    HAND FEED                                          LIFT-OFF GLAZING     0"
        + page,
        10,
        smoke,
        True,
    )
    label(14, 267, name, 21, ink, True)
    line(14, 261, 196, 261)
    label(
        14,
        10,
        "A4    /    mm      +      Check against stock before cutting.      +      CAD study, no physical qualification.",
        8,
        smoke,
    )


title("1", "Window and insert")
c.drawImage(
    str(g.HERE / "detail.png"), 14, 162, 112, 93, preserveAspectRatio=True, mask="auto"
)
for i, (name, value) in enumerate(
    [
        ("01    SIDE TRIMS", "1 left + 1 right"),
        ("02    CAST ACRYLIC", "357 x 99 x 3"),
        ("03    STORAGE STRIP", "357 x 28 x 3"),
        ("04    TURN BUTTONS", "6 identical prints"),
        ("05    CAP SCREWS", "6 x M3 x 8"),
    ]
):
    label(134, 246 - 17 * i, name, 9, accent, True)
    label(134, 240 - 17 * i, value, 11)
label(14, 151, "Right side through a retainer     /     diagram at 3:1", 12, ink, True)


def section(x, z, dx, dz, col):
    rect(14 + (x - 154) * 3, 117 + z * 3, dx * 3, dz * 3, col)


section(174.5, -4, 5.5, 3.5, bone)
section(180, -4, 16, 7.8, bone)
section(154, -0.5, 24.5, 3, smoke)
section(174, 3.8, 19, 3, ink)
section(186.25, -2.4, 2.5, 6.2, "#FFFFFF")
section(186.3, -1.2, 2.4, 8, grey)
section(184.75, 6.8, 5.5, 3, grey)
label(16, 121, "3 mm    /    smoke", 10, "#FFFFFF", True)
label(16, 110, "4 mm nominal bearing", 9)
line(68, 109, 81, 114)
label(142, 139, "3 mm tab", 9)
label(142, 133, "1.3 mm air", 9)
label(142, 127, "2.5 pilot", 9)
label(142, 121, "6.2 deep", 9)
label(14, 91, "1    Dry fit", 12, ink, True)
label(
    14,
    84,
    "Remove the original lips, window and insert. Keep the sill. Check shelf level and panel flatness.",
)
label(
    14,
    78,
    "Fit both trims, flat bottoms down. Trial tap a coupon first. Keep each screw clear of the pilot floor.",
)
label(14, 67, "2    Set the retainers", 12, ink, True)
label(
    14,
    60,
    "Turn all six parallel to the trim. Lower the glazing normal to its seat. Check all four corners.",
)
label(
    14,
    54,
    "Swing the four rear tabs inward. Check overlap and drag. They must clear the acrylic without clamping.",
)
label(14, 43, "3    Check travel", 12, ink, True)
label(
    14,
    36,
    "Store the thin strip off the machine when a pen is fitted. With power isolated, move the carriage",
)
label(
    14,
    30,
    "through its full range and measure the gap under the warm pane. Never lean on the glazing.",
)
c.showPage()
c.scale(mm, mm)
title("2", "Check the right trim")
label(
    14,
    250,
    "Print at actual size. This is the top view before installation. Mirror for the left side.",
)
x, y = 28, 89
rect(x, y, 24, 146, bone)
rect(x - 0.5, y, 0.5, 11, bone)
rect(x - 5.5, y + 11, 5.5, 135, smoke)
for local, depth in ((-1, 1), (-104, 3), (-135, 2)):
    rect(x - 5.5, y + 146 + local, 5.5, depth, accent)
for dy in g.SCREWS:
    cy = y + 146 + dy
    c.setFillColor(HexColor("#FFFFFF"))
    c.circle(x + 7.5, cy, 1.25, fill=1, stroke=1)
    line(x + 4.5, cy, x + 10.5, cy)
    line(x + 7.5, cy - 3, x + 7.5, cy + 3)
    line(x + 12, cy, 57, cy)
    label(59, cy - 1, str(-dy), 9)
label(24, 239, "REAR", 9, ink, True)
label(24, 82, "FRONT", 9, ink, True)
for i, (s, col, bold) in enumerate(
    [
        ("Pilot centres", ink, True),
        ("7.5 out from inner lip wall at X180.", ink, False),
        ("18, 81 and 118 down the slope from the rear.", ink, False),
        ("Seat limits", ink, True),
        ("Orange bars stop the panes sliding forwards.", ink, False),
        ("Rear opening 1 to 101. Front 104 to 133.", ink, False),
        ("Seat width 5.5. Clear span between walls 360.", ink, False),
        ("Nominal running gaps", ink, True),
        ("1.5 per side and 0.5 at each end when centred.", ink, False),
        ("Check actual cut size and heat expansion.", ink, False),
        ("The buttons pivot 90 degrees.", ink, False),
        ("Static gravity screen", ink, True),
        ("Short-term 3 mm acrylic, 3210 MPa.", ink, False),
        (f"Beam estimate {RAISED.deflection():.2f} sag. Allow for creep.", ink, False),
        ("Reject loose pivots, binding or lost overlap.", ink, False),
        ("Do not run with a cracked or distorted cover.", ink, False),
    ]
):
    label(87, 232 - 8.7 * i, s, 10 if bold else 9, col, bold)
line(22, 63, 122, 63)
for xx in range(22, 123, 10):
    line(xx, 61, xx, 65)
label(22, 54, "100 mm    /    confirm scale", 10, ink, True)
label(
    22,
    40,
    "The mirrored pair replaces the original lips. Keep the 7 degree incline and the existing roof.",
)
label(
    22,
    34,
    "The coloured area is a gauge for the printed part. Do not cut the cover to this shape.",
)
c.save()
