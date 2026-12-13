"""A4 cam sections from the support law with the drive viewed from the right."""

from math import cos, radians

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

from cad.exit_cam import law

HERE = law.Path(__file__).parent
INK = "#163545"
TEAL = "#58828A"
LIGHT = "#E4ECE8"
PALE = "#F3EEE1"
ORANGE = "#E97337"
c = Canvas(str(HERE / "timing.pdf"), pagesize=A4, invariant=1)
c.setTitle("OpenPlotter / 140 degree pocket cam")
c.scale(mm, mm)


def label(x, y, s, size=9, col=INK, bold=False):
    c.setFillColor(HexColor(col))
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size / mm)
    c.drawString(x, y, s)


def line(x, y, X, Y, col=INK, t=0.22):
    c.setLineWidth(t)
    c.setStrokeColor(HexColor(col))
    c.line(x, y, X, Y)


def rect(x, y, w, h, col):
    c.setFillColor(HexColor(col))
    c.rect(x, y, w, h, stroke=0, fill=1)


def lobe(x, z, angle, scale=2.65):
    h = law.rise(angle)
    c.saveState()
    c.translate(x, z)
    c.scale(scale, scale)
    rect(-12, h - 11.8, 24, 17.1, TEAL)
    rect(-9.5, h - 10.1, 19, 13.6, PALE)
    if angle == law.SERVICE:
        rect(-14, -2.1, 5, 4.2, "#FFFFFF")
        rect(-14, -0.6, 10, 1.2, INK)
    c.rotate(angle)
    p = c.beginPath()
    for i in range(360):
        pt = law.point(i)
        (p.lineTo if i else p.moveTo)(*pt)
    p.close()
    c.setFillColor(HexColor(ORANGE))
    c.drawPath(p, fill=1, stroke=0)
    c.rotate(-law.SET)
    rect(-1.25, 2, 2.5, 6.8, PALE)
    rect(-1.17, 2, 2.34, 5, INK)
    c.setFillColor(HexColor(INK))
    c.circle(0, 0, 2, fill=1, stroke=0)
    c.restoreState()


def title(name):
    label(
        14,
        280,
        "OPENPLOTTER     /     PAPER EXIT                                        POCKET    +    TRIAL",
        10,
        TEAL,
        True,
    )
    label(14, 266, name, 20, INK, True)
    line(14, 260, 196, 260)
    label(
        14,
        10,
        "A4    /    mm    +    Profile study only.   Verify lift, free movement and grip by hand with power removed.",
        8,
        TEAL,
    )


def chart():
    title("Two cams, one setting")
    label(
        14,
        251,
        "Right end looking left.   The sheet leaves to the left.   The dark radial bar is an M3 x 5 set screw.",
    )
    for x, a, s in (
        (40, 0, "Down  /  0 deg"),
        (105, 140, "Up  /  140 deg"),
        (170, law.SERVICE, "Assembly  /  -110 deg"),
    ):
        lobe(x, 212, a, 2.25)
        label(x - 23, 181, s, 10, INK, True)
        label(x - 23, 175, f"Slide lift   {law.rise(a):.1f} mm", 9, TEAL)
    label(14, 159, "Lift at the exit roller", 13, INK, True)
    label(136, 159, "5 mm stroke", 10, ORANGE, True)
    for j in range(6):
        line(24, 102 + 8.5 * j, 186, 102 + 8.5 * j, LIGHT)
        label(16, 101 + 8.5 * j, str(j), 9)
    for a in range(0, 181, 30):
        label(22 + a * 0.9, 96, str(a), 8)
    for start, colour, fn in [
        (180, TEAL, lambda a: max(0, 2.2 - 2.8 * cos(radians(a)))),
        (140, ORANGE, law.rise),
    ]:
        for i in range(start):
            line(
                24 + 0.9 * i,
                102 + 8.5 * fn(i),
                24 + 0.9 * (i + 1),
                102 + 8.5 * fn(i + 1),
                colour,
                0.72,
            )
    label(24, 87, "Rod angle (degrees)", 9)
    label(90, 87, "Original 180", 9, TEAL, True)
    label(138, 87, "Trial 140", 9, ORANGE, True)
    label(14, 72, "Set up without the servo", 12, INK, True)
    notes = [
        "1    Slide the rod through both cams. Keep both screw heads facing the front, with the slides",
        "      raised 2.2 mm. Use the front access holes and a straight driver to secure both screws.",
        "2    Support the roller. From this service pose turn the rod 110 degrees anticlockwise as seen",
        "      above. Align and secure the knob with its third hole towards the front and below the rod.",
        "3    Mark the down position. Travel a further 140 degrees anticlockwise. Check both heights",
        "      and the lock at each end. Do not rotate through the unused back of the profile.",
    ]
    for i, s in enumerate(notes):
        label(14, 64 - i * 6, s)
    label(
        14,
        20,
        "The front driver is for assembly only. Remove it before turning the rod.",
        9,
        ORANGE,
        True,
    )


if __name__ == "__main__":
    chart()
    c.save()
