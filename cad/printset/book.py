"""Make a print-bed map from each actual STL, with the same IDs as the manifest."""

import csv
from functools import cache
from itertools import groupby
from pathlib import Path

import numpy as np
import shapely as sh
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen.canvas import Canvas
from selection import OUT

HERE = Path(__file__).resolve().parent
DARK = "#1c3441"
TEAL = "#11655d"
PALETTE = {
    "shell": "#d5c9b1",
    "graphite": "#67818d",
    "tall": "#55978f",
    "orange": "#ee723d",
}


@cache
def footprint(stl):
    faces = np.fromfile(
        OUT / stl, offset=84, dtype=[("n", "3f"), ("p", "(3,3)f"), ("id", "u2")]
    )["p"].astype(float)
    xy = faces[:, :, :2]
    xy -= xy.min(axis=(0, 1))
    up = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])[:, 2] > 1e-8
    # Only the projection is simplified, not the 3MF mesh.
    outline = sh.union_all(sh.polygons(xy[up]), grid_size=0.01).simplify(0.035)
    return [
        list(r.coords)
        for poly in sh.get_parts(outline)
        if poly.area > 0.001
        for r in [poly.exterior, *poly.interiors]
    ]


def book(kind):
    w, h = landscape(A4)
    c = Canvas(str(HERE / (kind + ".pdf")), pagesize=(w, h), invariant=1)
    family = (
        "MKS + " + kind.upper()
        if kind.startswith(("pocket", "hand", "rail350", "fitted"))
        else "CHANGE SET   /   " + kind.upper()
    )
    c.setTitle("OpenPlotter / " + kind + " prototype plates")

    def text(x, y, s, size=9, bold=False, col=DARK):
        c.setFillColor(HexColor(col))
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(x, y, s)

    with (HERE / (kind + ".csv")).open() as f:
        groups = [
            (k, list(g)) for k, g in groupby(csv.DictReader(f), key=lambda r: r["bed"])
        ]
    for index, (key, items) in enumerate(groups, 1):
        tone = key.split("-")[-1].split(".")[0]
        lines = 26 if len(items) > 42 else 21
        if len(items) > 2 * lines:
            raise ValueError("add a table column")
        text(
            30,
            556,
            "OPENPLOTTER    /    " + family + "    /    PROTOTYPE",
            10,
            True,
            TEAL,
        )
        text(730, 556, f"BED  {index:02}  /  {len(groups):02}", 10, True, TEAL)
        text(30, 519, key, 22, True)
        volume = sum(float(r["solid_cm3"]) for r in items)
        text(
            458,
            521,
            f"{len(items)} objects    /    {volume:.1f} cubic cm solid geometry",
            12,
            True,
        )
        x0, y0 = 30, 72
        scale = 408 / 256
        c.setFillColor(HexColor("#f7f5ee"))
        c.rect(x0, y0, 408, 408, stroke=0, fill=1)
        c.setStrokeColor(HexColor("#dedbd2"))
        c.setLineWidth(0.45)
        for k in range(0, 257, 32):
            u = scale * k
            c.line(x0, y0 + u, x0 + 408, y0 + u)
            c.line(x0 + u, y0, x0 + u, y0 + 408)
        for j, item in enumerate(items):
            x, y, b, d, z = [
                float(item[f + "_mm"]) for f in ("x", "y", "width", "depth", "height")
            ]
            path = c.beginPath()
            for ring in footprint(item["source_stl"]):
                for index2, (u, v) in enumerate(ring):
                    (path.moveTo if not index2 else path.lineTo)(
                        x0 + scale * (x + u), y0 + scale * (y + v)
                    )
                path.close()
            c.setFillColor(HexColor(PALETTE[tone]))
            c.setStrokeColor(HexColor(DARK))
            c.setLineWidth(0.45)
            c.drawPath(path, fill=1, stroke=1, fillMode=0)
            px = x0 + scale * (x + b / 2)
            py = y0 + scale * (y + d / 2)
            c.setFillColor(HexColor(DARK))
            c.circle(px, py, 6.1, fill=1, stroke=0)
            c.setFont("Helvetica-Bold", 7.2)
            c.setFillColor(HexColor("#ffffff"))
            c.drawCentredString(px, py - 2.45, item["id"])
            col = 458 + 184 * (j // lines)
            row = 455 - (14.5 if lines == 26 else 18) * (j % lines)
            if j % lines == 0:
                text(col, 477, "ID       INSTALLED NAME", 8, True, TEAL)
                text(col + 143, 477, "Z mm", 8, True, TEAL)
            text(col, row, item["id"], 9, True, TEAL)
            text(col + 21, row, item["installed_part"])
            text(col + 143, row, f"{z:.1f}")
        text(
            458,
            67,
            {
                "shell": "Check the full usable area and panel flatness.",
                "graphite": "Inspect supports, bridges and fastener pockets.",
                "tall": "Use separate brims. Check stability of narrow tubes.",
                "orange": "Check free movement before final fitting.",
            }[tone],
            10,
            True,
            TEAL,
        )
        text(30, 46, "256 mm bed   /   Lower left origin   /   32 mm squares", 10, True)
        text(
            30,
            29,
            "Geometry only. Check orientation, supports, adhesion and printer exclusions in the slicer. The grid is a layout reference.",
            9,
        )
        c.showPage()
    c.save()


if __name__ == "__main__":
    book("hand")
    book("pocket")
    book("hand-cut")
    book("pocket-cut")
