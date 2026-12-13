"""Build the clickable board book from the published schematics and views."""

from pathlib import Path
from revisions import summary as revision_summary
from io import BytesIO
from csv import DictReader
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas
from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from PIL import Image
from reportlab.lib.utils import ImageReader


def preview(folder):
    buf = BytesIO()
    im = Image.open(folder / "preview.png").crop((40, 188, 1560, 872))
    im.save(buf, format="JPEG", quality=90, subsampling=0, optimize=True)
    buf.seek(0)
    return ImageReader(buf)


ROOT = Path(__file__).resolve().parents[1]
REVISION = revision_summary({f.parent.parent.name: f.parent.parent for f in sorted(ROOT.rglob("fab/bom.csv"))})
W, H = landscape(A4)
INK = "#182F39"
GREY = "#48606B"
ORANGE = "#B7401E"
PAPER = "#F5F3ED"
INDEX = [
    (
        "motion",
        "Motion control",
        1,
        "Drives the carriage, paper and pen.",
        "J1 motor 12 V    /    J2 logic 5.1 V    /    J9 UART",
    ),
    (
        "panel",
        "Front controls",
        1,
        "Three buttons and a status LED.",
        "J1 to motion J7    /    six wires, straight through",
    ),
    (
        "transport",
        "Sheet handling",
        1,
        "Moves sheets between the stack, grit wheels and pocket.",
        "Insert Pico WH after factory assembly. J5 leads to the switch.",
    ),
    (
        "mux",
        "Encoder switch",
        1,
        "Selects one roller at a time on the shared bus.",
        "Input on right    /    four outputs on left",
    ),
    (
        "angle",
        "Roller angle",
        4,
        "Reads a diametrically magnetised disc at each shaft end.",
        "Chip towards the disc    /    connector towards the rear",
    ),
    (
        "paper-reflect",
        "Reflective sensor",
        5,
        "Detects edges at registration, exit, separator and transfer.",
        "Transport J17, J18, J19, J21 and J22",
    ),
    (
        "paper-tx",
        "Infrared source",
        3,
        "Shines across the stock, pocket and transmission paths.",
        "Transport J23, J24 and J25    /    two wires",
    ),
    (
        "paper-rx",
        "Beam receiver",
        2,
        "Detects interrupted beams at the stack and pocket.",
        "Transport J16 and J20    /    three wires",
    ),
    (
        "paper-analog",
        "Transmission sensor",
        1,
        "Measures light through the paper for double-feed trials.",
        "Transport J6    /    analogue input only",
    ),
]


def page(draw):
    buf = BytesIO()
    c = Canvas(buf, pagesize=(W, H), invariant=True)
    c.setFillColor(HexColor(PAPER))
    c.rect(0, 0, W, H, stroke=0, fill=1)

    def text(x, y, s, size=11, bold=False, color=INK, right=False):
        c.setFillColor(HexColor(color))
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        (c.drawRightString if right else c.drawString)(x, y, s)

    text(36, H - 33, "OPENPLOTTER    /    ELECTRONICS", 10, True)
    text(W - 36, H - 33, REVISION.upper(), 10, True, ORANGE, True)
    for y in (H - 45, 46):
        c.setStrokeColor(HexColor(GREY))
        c.line(36, y, W - 36, y)
    draw(c, text)
    c.showPage()
    c.save()
    buf.seek(0)
    return PdfReader(buf).pages[0]


def build(dest):
    entries = []
    start = 1
    for name, title, count, summary, pins in INDEX:
        folder = ROOT / ("paper" if name.startswith("paper-") else "") / name
        drawing = PdfReader(folder / "drawing.pdf")
        circuit = PdfReader(folder / "schematic.pdf")
        entries.append((folder, title, count, summary, pins, start, drawing, circuit))
        start += 1 + len(drawing.pages) + len(circuit.pages)
    writer = PdfWriter()
    links = []

    def cover(c, t):
        t(36, H - 84, "Board drawings", 29, True)
        t(
            W - 36,
            H - 79,
            "9 designs     /     19 boards in the hanging machine",
            13,
            False,
            GREY,
            True,
        )
        t(
            36,
            H - 107,
            "Choose a board. Each section includes a 3D view, mounting dimensions, both faces, copper layers and circuit.",
        )
        for i, (folder, title, count, _, _, p, *_) in enumerate(entries):
            x = 36 + i % 3 * 259
            y = 342 - i // 3 * 139
            im = preview(folder)
            c.drawImage(im, x, y + 23, 230, 103, preserveAspectRatio=True)
            t(x, y + 5, f"{i + 1:02}    {title}", 11, True)
            t(x + 228, y + 5, f"p. {p + 1}", 10, True, ORANGE, True)
            links.append((0, (x, y, x + 232, y + 128), p))
        t(
            36,
            26,
            "Use the matching KiCad project and fabrication archive to order. Confirm the assembler preview before release.",
            10,
            color=GREY,
        )

    writer.add_page(page(cover))
    writer.add_outline_item("Board drawings", 0)
    for i, (folder, title, count, summary, pins, p, drawing, circuit) in enumerate(
        entries
    ):
        assert len(writer.pages) == p
        with (folder / "fab" / "placements.csv").open() as f:
            n = len(list(DictReader(f)))

        def front(c, t):
            t(36, H - 83, f"{i + 1:02}    {title}", 25, True)
            t(
                W - 36,
                H - 79,
                f"{count} per machine     /     {n} factory placements each",
                12,
                False,
                GREY,
                True,
            )
            t(36, H - 109, summary, 13)
            im = preview(folder)
            c.drawImage(im, 40, 115, W - 80, 337, preserveAspectRatio=True)
            t(36, 81, pins, 12, True)
            t(36, 25, "<    Board index", 10, True, ORANGE)
            links.append((p, (32, 12, 182, 43), 0))
            for x, caption, q in [
                (330, "Mounting", p + 1),
                (466, "Assembly map", p + 4),
                (601, "Copper", p + 5),
                (717, "Circuit", p + 1 + len(drawing.pages)),
            ]:
                t(x, 25, f"{caption}    {q + 1}", 10, True, ORANGE)
                links.append((p, (x - 5, 12, x + 104, 42), q))

        writer.add_page(page(front))
        parent = writer.add_outline_item(title, p)
        for k, sub in enumerate(drawing.pages):
            writer.add_page(sub)
            if k in (0, 3, 4):
                writer.add_outline_item(
                    {0: "Mounting", 3: "Assembly map", 4: "Copper"}[k],
                    p + k + 1,
                    parent=parent,
                )
        writer.add_outline_item("Schematic", len(writer.pages), parent=parent)
        for sub in circuit.pages:
            writer.add_page(sub)
    for p, box, q in links:
        writer.add_annotation(
            page_number=p, annotation=Link(rect=box, target_page_index=q)
        )
    writer.add_metadata(
        {"/Title": f"OpenPlotter {REVISION}   /   Board drawings", "/Author": "OpenPlotter"}
    )
    writer.compress_identical_objects()
    writer.write(dest)
    check = PdfReader(dest)
    assert len(check.pages) == start
    assert len(check.pages[0]["/Annots"]) == len(entries)
    print(start, "pages,", len(links), "navigation links")


if __name__ == "__main__":
    build(ROOT / "boards.pdf")
