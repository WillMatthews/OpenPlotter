"""Illustrated A4 build notes plus full-size support cutouts."""

import subprocess
import sys
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
INK = "#172f38"
QUIET = "#405e67"
ACCENT = "#aa411f"
TEAL = "#147473"
BG = "#f6f4ee"


def ink(s):
    pdf.setFillColor(HexColor(s))


def box(x, y, w, h, c):
    ink(c)
    pdf.rect(x, y, w, h, stroke=0, fill=1)


def text(x, y, s, h=3, c=INK, bold=False, right=False):
    ink(c)
    pdf.setFont("Helvetica-Bold" if bold else "Helvetica", h)
    (pdf.drawRightString if right else pdf.drawString)(x, y, s)


def note(x, y, w, s, h=3.3):
    for line in simpleSplit(s, "Helvetica", h, w):
        text(x, y, line, h, QUIET)
        y -= 1.38 * h
    return y


def page(n, title):
    pdf.scale(mm, mm)
    if n != 4:
        box(0, 0, 297, 210, BG)
    text(12, 197, "OPENPLOTTER    /    LEAN     +     400 mm", 3.2, TEAL, True)
    text(
        285, 197, f"MANUAL FEED    /    {n:02d}     OF     04", 3.2, ACCENT, True, True
    )
    text(12, 182, title, 7.3, INK, True)
    box(12, 176, 273, 0.42, INK)
    box(12, 15, 273, 0.23, QUIET)
    text(
        12, 8, "A4    /    DIMENSIONS IN mm     +     BENCH PROTOTYPE", 2.7, QUIET, True
    )
    text(
        285,
        8,
        "ACTUAL SIZE   /   CHECK THE SCALE BAR"
        if n == 4
        else "ILLUSTRATIONS FROM CAD   /   DO NOT SCALE",
        2.7,
        QUIET,
        True,
        True,
    )


def art(name, x, y, w, h):
    image = Image.open(folder / (name + ".png")).convert("RGBA")
    if name == "harness":
        image = image.transpose(Image.Transpose.ROTATE_180)
    backing = Image.new("RGB", image.size, BG)
    backing.paste(image, (0, 0), image)
    data = BytesIO()
    backing.save(data, format="JPEG", quality=91, subsampling=0)
    data.seek(0)
    scale = min(w / image.width, h / image.height)
    a = image.width * scale
    b = image.height * scale
    pdf.drawImage(
        ImageReader(data), x + (w - a) / 2, y + (h - b) / 2, a, b, mask="auto"
    )


def panel(x, y, w, title, s):
    text(x, y, title, 3.85, TEAL, True)
    return note(x, y - 7, w, s)


def book():
    pdf.setTitle("OpenPlotter   /   Lean hand feed")
    page(1, "The 400 mm guide in the shelf cabinet")
    art("overall", 12, 60, 273, 113)
    for i, (s, t) in enumerate(
        [
            (
                "01    The same cabinet",
                "Base 400 x 250. The cover, deck, front riser and paper are hidden here. Take the pen out before opening the lid.",
            ),
            (
                "02    Common changes",
                "Orange rail ends replace the centre beam. Match the four Y shims, then check pulley alignment before fitting the side covers.",
            ),
            (
                "03    Choose one control set",
                "Socket board shown. Use pages 3 and 4 only for this version. The MKS build keeps the original tray, supports and drilling plan.",
            ),
        ]
    ):
        panel(12 + 92 * i, 51, 86, s, t)
    pdf.showPage()
    page(2, "Rail seats, drive stack and pressure wheels")
    art("end", 12, 100, 85, 72)
    art("drive", 105, 100, 85, 72)
    art("sleeve", 197, 100, 86, 72)
    for i, (title, s, t) in enumerate(
        [
            (
                "01    Rail seats",
                "Right side shown. Keep the slim front case strips. Fit the two orange supports above the original stands. Tap M5 from below and M3 from the guide face.",
                "Centre the rail at Y44, Z82. End holes are 12.5 and 37.5 from each tip. Fit M3 x 12 from the front, M5 x 25 up through each stand and M5 x 14 through each shelf. Dry-fit the carriage first.",
            ),
            (
                "02    Y drive",
                "Seat four equal 3 mm spacers between motor and slotted web. Drive M3 x 12 into the motor through the 5 mm web. Confirm permissible engagement on the actual motor.",
                "Face at X168, belt centre X186. The hub faces inward. Verify flat contact, shaft length and set screw access before closing the right side. Check the entire belt by hand, unpowered.",
            ),
            (
                "03    Free wheel",
                "Right side, exploded. Press a 10 mm length of 12 ID x 15 OD silicone over two 624ZZs side by side. The sleeve surrounds both outer races.",
                "From the arm inwards fit the 4 mm spacer, two bearings, 1 mm washer and M4 locknut. Use 6 OD spacer and washer on inner races only. Spin under load and reject sleeve walk, drag or unequal grip.",
            ),
        ]
    ):
        x = 12 + 92 * i
        h = panel(x, 94, 86, title, s)
        assert note(x, h - 4, 86, t) > 16
    pdf.showPage()
    page(3, "Keep the buck and its return leads on the sled")
    art("harness", 12, 22, 144, 149)
    for k, (title, s) in enumerate(
        [
            (
                "01    Left wall / front below",
                "Route USB through the Ø16 side opening at Y160 and the small timber port. Bring protected 24 V through the Y138 opening. Check polarities and connector ratings separately.",
            ),
            (
                "02    Rear / fixed supply",
                "Unplug the source and USB first. Remove the back-left cover, then separate the yellow two-pole connector by its housings. Keep both fixed saddles on the supply side.",
            ),
            (
                "03    Rear / moving tail",
                "J1 goes to the removable supply plug. J2 connects to the small green buck. Insulate, support and restrain the module. Check every wire label against the controller pin sheet.",
            ),
            (
                "04    Front / service",
                "Remove the lower front and timber. Unplug the USB cable and motor, home, optical and pen leads. Undo four sled screws from underneath. Pull straight forward 190. Support the loose board.",
            ),
        ]
    ):
        assert panel(164, 166 - 37 * k, 120, title, s) > 15
    pdf.showPage()
    page(4, "Socketed option only   /   two timber cuts")
    for index, (y, offset, w, h, tag) in enumerate(
        [(114, 21, 104, 23, "Y112"), (33, 52, 94, 36, "Y198")]
    ):
        x = 13
        pdf.setLineWidth(0.25)
        pdf.setStrokeColor(HexColor(INK))
        box(x, y, 165, 52.1, "#edf3f0")
        pdf.rect(x, y, 165, 52.1)
        box(x + offset, y, w, h, "#fff2ea")
        pdf.rect(x + offset, y, w, h)
        text(x + offset + 4, y + 5, f"REMOVE     {w} x {h}", 3.3, ACCENT, True)
        text(x + offset + 4, y + 11, f"{offset} from left edge", 3, INK)
        if index == 0:
            box(x + 3, y + 15.84, 15, 14, "#fff2ea")
            pdf.rect(x + 3, y + 15.84, 15, 14)
            text(x + 4, y + 21, "USB", 3, ACCENT, True)
        text(x + 3, y + 44, tag + "   /   FRONT VIEW", 3.6, TEAL, True)
        text(x + 163, y + 44, "continues to 296", 3, QUIET, False, True)
        text(
            x, y - 5, "Align left and bottom edges. Shaded orange is waste.", 2.9, QUIET
        )
    panel(
        189,
        163,
        96,
        "Middle support",
        "Carry the bottom opening right through the 12 thick stock. USB through slot 15 wide x 14 high starts 3 from the left and 15.84 from the bottom. Back the thin webs while cutting. Check cable and plug before gluing.",
    )
    panel(
        189,
        104,
        96,
        "Rear support",
        "Keep the top edge continuous. Open the lower edge to reach the inline plug. Attach the left back panel reversibly. Confirm access from behind before installing on the shelf.",
    )
    panel(
        189,
        55,
        96,
        "Base change",
        "Only F1 and F2 move on the top-face schedule. Use holes.csv. Both Ø2.5 blind pilots stop 9 below the top face.",
    )
    box(185, 23, 100, 0.35, INK)
    for x in (185, 285):
        box(x - 0.125, 21, 0.25, 4, INK)
    text(228, 26, "100 mm", 3, INK, True)
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tmp)
        if len(sys.argv) == 1:
            subprocess.run([sys.executable, HERE / "scene.py", folder], check=True)
        pdf = Canvas(str(HERE / "assembly.pdf"), pagesize=landscape(A4), invariant=1)
        book()
        subprocess.run(
            [
                "pdftoppm",
                "-singlefile",
                "-png",
                "-scale-to",
                "1450",
                HERE / "assembly.pdf",
                HERE / "overview",
            ],
            check=True,
        )
