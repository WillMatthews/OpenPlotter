"""Draw the actual DXF loops and issue a separate cut list for each prototype."""

import csv
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import cadquery as cq
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
INK = "#213943"
TEAL = "#117975"
OAT = "#dfd5c4"
layout = {
    "endL": (466, 128),
    "endR": (466, 88),
    "roof": (35, 350),
    "back": (35, 213),
    "front": (35, 86),
    "apron": (35, 133),
    "throat": (35, 96),
    "fascia": (35, 37),
    "sill": (468, 390),
    "lipL": (466, 201),
    "lipR": (504, 201),
    "sideL": (544, 96),
    "sideR": (687, 96),
}


def page(c, kind):
    folder = HERE / kind

    def label(x, y, t, size=9, col=INK):
        c.setFillColor(HexColor(col))
        c.setFont("Helvetica-Bold", size)
        c.drawString(x, y, t)

    label(
        35, 553, "OPENPLOTTER     /     01      +      CABINET     /     MKS", 10, TEAL
    )
    label(
        35,
        513,
        {
            "hand": "Hand feed",
            "pocket": "Pocket   /   top feed",
            "rail350": "Rail 350    /    FS90 and DLC32",
        }[kind],
        25,
    )
    label(
        35,
        490,
        "Full-width parts     /     Perimeters from the cut files     /     Dimensions in mm     /     Reference only",
        10,
    )
    label(
        550,
        553,
        "04     /     FRONT, ROOF, REAR" + ("" if kind == "rail350" else " AND LIPS"),
        10,
        TEAL,
    )
    label(550, 533, "05     /     SIDE WALLS ONLY", 10, TEAL)
    with (folder / "stock.csv").open() as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        name = row["part"]
        x, y = layout[name]
        w, h = float(row["width_mm"]), float(row["height_mm"])
        label(
            x,
            y + h + 7,
            name if name.startswith(("lip", "end")) else f"{name}    {w:g} x {h:g}",
        )
        if name == "endR":
            label(x, y - 14, "48 x 7 each")
        if name == "lipL":
            label(x, y - 16, "24 x 146")
            label(x, y - 29, "each")
        path = c.beginPath()
        profile = cq.importers.importDXF(str(folder / (name + ".dxf")))
        for wire in profile.wires().vals():
            points, _ = wire.sample(0.03)
            path.moveTo(x + points[0].x, y + points[0].y)
            for p in points[1:]:
                path.lineTo(x + p.x, y + p.y)
            path.close()
        c.setLineWidth(0.48)
        c.setStrokeColor(HexColor(INK))
        c.setFillColor(HexColor(OAT if row["colour"] == "bone" else INK))
        c.drawPath(path, fill=1, stroke=1, fillMode=0)
    label(545, 71, "FRONT   /   LOWER END OF BOTH SIDE VIEWS", 9, TEAL)
    label(545, 51, "Down the page on both side walls.", 9)
    label(545, 35, "Match port openings before ordering.", 9)
    c.showPage()


if __name__ == "__main__":
    c = Canvas(str(HERE / "profiles.pdf"), pagesize=landscape(A4), invariant=1)
    c.setTitle("OpenPlotter / Full-width cabinet profiles")
    for kind in ("hand", "pocket"):
        page(c, kind)
        with ZipFile(HERE / (kind + ".zip"), "w", compression=ZIP_DEFLATED) as z:
            for p in sorted((HERE / kind).glob("*.dxf")):
                z.write(p, p.name)
            z.write(HERE / kind / "stock.csv", "stock.csv")
    c.save()
