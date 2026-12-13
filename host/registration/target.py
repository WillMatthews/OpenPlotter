"""Rebuild the independently printed reference in the full simulation environment."""

from pathlib import Path

from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

from sim.registration_camera.optics import GRID, RADIUS

from .ladder import STATIONS


def draw(path):
    c = Canvas(str(path), pagesize=(297 * mm, 210 * mm), invariant=True)
    c.setTitle("OpenPlotter   /   Two-edge reversal ladder   /   100% A4 landscape")
    c.scale(mm, mm)
    c.translate(148.5, 105)
    for x, y in GRID:
        c.circle(x, -y, RADIUS, fill=1, stroke=0)

    # Keep text much paler than the grid even if the original is printed in greyscale.
    def label(x, y, text, size=8, bold=False):
        colour = (0.39, 0.65, 0.65) if bold else (0.5, 0.61, 0.64)
        c.setFillColorRGB(*colour)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size / mm)
        c.drawCentredString(x, -y - size * 0.11, text)

    label(-52, -90, "OPENPLOTTER   /   REGISTRATION     01", 10, True)
    label(52, -90, "REAR    /    THIS EDGE AWAY FROM YOU", 9, True)
    label(0, -62, "TWO-EDGE REVERSAL", 18, True)
    label(0, -40, "01    PRINT THIS PAGE AT 100% ON A4", 10, True)
    label(
        0, -34, "Check middle dot spans     /     268 mm across     /     150 mm down"
    )
    label(0, -15, "02    LOAD SQUARE AND PLOT LADDER.NC", 10, True)
    label(0, -9, "Keep both pinches engaged. Let the ink dry before scanning.")
    label(0, 10, "03    SCAN THE FULL SHEET", 10, True)
    label(
        0,
        16,
        "Keep the extra dot at upper left. Save the original with the measurements.",
    )
    label(0, 35, "OUT              RETURN              OUT", 10, True)
    label(0, 41, "Look for a step at the middle dash of each group. Check both sides.")
    label(
        0, 62, "7 STATIONS      /      180 mm SPAN      /      232 mm BASELINE", 9, True
    )
    label(0, 88, "FRONT    /    THIS EDGE TOWARDS YOU", 9, True)
    for y in STATIONS:
        for side in (-1, 1):
            label(side * 87, 102 - y, f"Y {y:.1f}", 8, True)
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw(Path(__file__).with_name("target.pdf"))
