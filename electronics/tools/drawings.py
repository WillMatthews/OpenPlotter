"""Assembly plates and copper previews using native KiCad plots and 3D models."""

from subprocess import run
from math import ceil
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.utils import ImageReader

PAPER = "#f5f3ed"
INK = "#182f39"
GREY = "#48606b"
ORANGE = "#bd4825"
TITLES = {
    "angle": "Roller angle",
    "panel": "Front controls",
    "paper-rx": "Paper receiver",
    "paper-tx": "Infrared source",
    "paper-analog": "Thickness sensor",
    "paper-reflect": "Surface detector",
    "transport": "Sheet handling",
    "motion": "Motion control",
    "mux": "Encoder switch",
}


def font(px, bold=False):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans"
        + ("-Bold" if bold else "")
        + ".ttf",
        px,
    )


def fit(size, area):
    w, h = size
    x, y, a, b = area
    s = min(a / w, b / h)
    return x + (a - s * w) / 2, y + (b - s * h) / 2, s * w, s * h


def place(sheet, im, area):
    x, y, w, h = map(round, fit(im.size, area))
    im = im.resize((w, h), Image.Resampling.LANCZOS)
    sheet.paste(im, (x, y), im)


def revision(board):
    from revisions import revision as read_revision
    return read_revision(board.sch)


def plate(board, height):
    bg = Image.new("RGB", (1600, height), PAPER)
    g = ImageDraw.Draw(bg)
    g.text(
        (64, 44),
        f"OPENPLOTTER    /    ELECTRONICS                                         {revision(board)}   •   PROTOTYPE",
        INK,
        font(21, True),
    )
    g.line((64, 96, 1536, 96), GREY, 2)
    g.text((64, 116), TITLES[board.name], INK, font(44, True))
    g.text(
        (1536, 131),
        f"{board.width:g} × {board.height:g} mm    /    {board.layers} layers",
        GREY,
        font(26),
        anchor="ra",
    )
    return bg, g


def plots(b, tmp, cli):
    layers = tmp / "layers"
    layers.mkdir()
    cli(
        "pcb",
        "export",
        "svg",
        "--mode-multi",
        "--layers",
        ",".join(b.copper + ["F.Fab", "F.Silkscreen", "B.Silkscreen"]),
        "--common-layers",
        "Edge.Cuts",
        "--page-size-mode",
        "2",
        "--exclude-drawing-sheet",
        "-o",
        layers,
        b.path,
    )
    images = {}
    for path in sorted(layers.glob("*.svg")):
        layer = path.stem[len(b.name) + 1 :].replace("_", ".")
        target = tmp / (layer + ".png")
        run(
            [
                "inkscape",
                str(path),
                "--export-width=2400",
                "--export-filename=" + str(target),
            ],
            check=True,
            capture_output=True,
        )
        images[layer] = Image.open(target).convert("RGBA")
    return images


def render(b, tmp, cli, side, iso=False):
    name = "iso" if iso else side
    target = tmp / (name + ".png")
    args = ["--rotate", "-38,0,20"] if iso else []
    res = cli(
        "pcb",
        "render",
        "--width",
        "1720",
        "--height",
        "1320",
        "--quality",
        "high" if iso else "basic",
        "--side",
        side,
        "--background",
        "transparent",
        *args,
        "-o",
        target,
        b.path,
    )
    if "missing model" in res.lower():
        print(res)
    im = Image.open(target).convert("RGBA")
    # Remove KiCad's translucent floor silhouettes around the board.
    im.putalpha(im.getchannel("A").point(lambda a: max(0, (a - 80) * 255 / 175)))
    box = im.getbbox()
    if not box or 0 in box[:2] or box[2] == im.width or box[3] == im.height:
        raise ValueError(f"{name} rendering cropped or empty")
    return im.crop(box)


def book(b, tmp, images, views):
    w, h = landscape(A4)
    c = Canvas(
        str(tmp / "drawing.pdf"), pagesize=(w, h), invariant=True, pageCompression=1
    )
    c.setTitle("OpenPlotter / " + TITLES[b.name])

    def label(x, y, s, size=10, colour=INK, bold=False, align="left"):
        c.setFillColor(HexColor(colour))
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        {"left": c.drawString, "mid": c.drawCentredString, "right": c.drawRightString}[
            align
        ](x, y, s)

    def line(x, y, x1, y1, colour=GREY, weight=0.7):
        c.setStrokeColor(HexColor(colour))
        c.setLineWidth(weight)
        c.line(x, y, x1, y1)

    def page(title, n, caption):
        label(
            36, h - 38, "OPENPLOTTER    /    " + TITLES[b.name].upper(), 10, INK, True
        )
        label(
            w - 36,
            h - 38,
            f"PCB    /    {b.name.upper()}    /    {revision(b)}       +       {n:02}",
            10,
            ORANGE,
            True,
            "right",
        )
        line(36, h - 48, w - 36, h - 48)
        label(36, h - 82, title, 23, INK, True)
        label(36, 30, caption, 10, GREY)
        line(36, 48, w - 36, 48)
        label(w - 36, 30, "PROTOTYPE    /    DO NOT SCALE", 9, ORANGE, True, "right")

    def show(im, area):
        x, y, a, d = fit(im.size, area)
        c.drawImage(ImageReader(im), x, y, a, d, mask="auto")

    page(
        "Mounting and orientation",
        1,
        "All dimensions in mm from the lower left, looking at the component side. Confirm with the outline Gerber.",
    )
    x, y, a, d = fit((b.width, b.height), (82, 132, 464, 300))
    s = a / b.width
    show(images["F.Fab"], (x, y, a, d))
    line(x, y - 6, x, 94)
    line(x + a, y - 6, x + a, 94)
    line(x, 100, x + a, 100)
    label(x + a / 2, 82, f"{b.width:g}", 12, INK, True, "mid")
    line(x - 6, y, 48, y)
    line(x - 6, y + d, 48, y + d)
    line(53, y, 53, y + d)
    c.saveState()
    c.translate(44, y + d / 2)
    c.rotate(90)
    label(0, 0, f"{b.height:g}", 12, INK, True, "mid")
    c.restoreState()
    label(588, 453, "BOARD", 11, ORANGE, True)
    label(588, 429, f"{b.layers} copper layers   /   {b.thickness:g} mm nominal", 11)
    label(588, 395, "MOUNTING HOLES", 11, ORANGE, True)
    for xx, t in zip((588, 643, 707, 765), ("Ref", "X", "Y", "Dia.")):
        label(xx, 373, t, 10, GREY, True)
    for i, (r, u, v, diam) in enumerate(b.holes):
        c.setStrokeColor(HexColor(ORANGE))
        c.setFillColor(HexColor("#FFFFFF"))
        c.circle(x + u * s, y + v * s, s * diam / 2, stroke=1, fill=1)
        label(
            x + u * s,
            y + v * s + (-2.8 if s * diam > 15 else -16 if v > b.height / 2 else 10),
            r,
            8,
            ORANGE,
            True,
            "mid",
        )
        for xx, t in zip((588, 643, 707, 765), (r, f"{u:g}", f"{v:g}", f"{diam:g}")):
            label(xx, 352 - 18 * i, t)
    if not b.holes:
        label(588, 352, "No dedicated mounting holes.")
    label(588, 210, "POPULATION", 11, ORANGE, True)
    label(588, 187, f"{len(b.footprints)} parts on the component face")
    label(588, 168, "Check pin 1 before releasing assembly.")
    label(588, 135, "Use layers/*.svg for vector inspection.")
    label(588, 116, "Use fab/gerbers.zip for manufacture.")
    c.showPage()
    for n, (title, im, caption) in enumerate(
        [
            (
                "Component side",
                views[0],
                "Front view. Match connector mouths, marked ends, IC pin 1 and board orientation.",
            ),
            (
                "Solder side",
                views[1],
                "Looking at the underside. Copper plots on the following pages all use the front viewpoint.",
            ),
            (
                "Assembly map",
                images["F.Fab"],
                "Footprint references from KiCad F.Fab. Cross-check placement coordinates with the parts list.",
            ),
            *[
                (
                    f"Copper {i + 1}   /   {l}",
                    images[l],
                    "Viewed from above. No mirroring. Holes and outline are for reference.",
                )
                for i, l in enumerate(b.copper)
            ],
        ],
        2,
    ):
        page(title, n, caption)
        show(im, (44, 64, w - 88, h - 167))
        c.showPage()
    c.save()


def draw(b, tmp, cli):
    images = plots(b, tmp, cli)
    iso = render(b, tmp, cli, "top", True)
    views = [render(b, tmp, cli, side) for side in ("top", "bottom")]
    bg, g = plate(b, 960)
    place(bg, iso, (68, 200, 1464, 658))
    g.text((64, 883), "01    /    ASSEMBLY", ORANGE, font(22, True))
    g.text((1536, 883), "KiCad 3D    •    component side", GREY, font(23), anchor="ra")
    bg.save(tmp / "preview.png", optimize=True)
    row = max(240, min(572, int(b.height / b.width * 720) + 80))
    bg, g = plate(b, 220 + row * (1 + ceil(b.layers / 2)))
    for i, (im, name) in enumerate(
        zip(
            views + [images[l] for l in b.copper],
            ["Front", "Back   /   viewed from below", *b.copper],
        )
    ):
        x = 64 + (i % 2) * 755
        y = 202 + (i // 2) * row
        place(bg, im, (x + 4, y + 42, 702, row - 74))
        g.text(
            (x, y),
            f"{i + 1:02}    /    " + name,
            ORANGE if i < 2 else INK,
            font(22, True),
        )
    bg.save(tmp / "layers.png", optimize=True)
    book(b, tmp, images, views)
