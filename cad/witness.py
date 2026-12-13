"""M1 camera targets. Millimetres in CAD, positive y towards the wall."""

from pathlib import Path
import cadquery as cq
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4, landscape
from rig import NIP, assembly, block, check, OUT
from verify import check_stl

DEST = OUT / "witness"
DOC = Path(__file__).resolve().parents[1] / "docs"
TOP = NIP - 0.2


def stand():
    # Print inverted. Continuous face on the bed, three full-height walls.
    body = block(0, 0, TOP - 1.25, 28, 70, 2.5)
    for s in (-1, 1):
        body = body.union(block(s * 12.9, 0, (TOP - 1) / 2, 2.2, 70, TOP - 1))
    body = body.union(block(0, 0, (TOP - 1) / 2, 24, 2, TOP - 1))
    return body.clean()


def targets():
    path = DOC / "witness.pdf"
    c = Canvas(str(path), pagesize=landscape(A4), invariant=True)
    c.setTitle("OpenPlotter / M1 paper tracking targets")

    def centre(x, y, s, size=10):
        c.setFont("Helvetica", size)
        c.drawCentredString(x * mm, y * mm, s)

    def dots(x, y, r):
        c.circle(x * mm, y * mm, r * mm, fill=1, stroke=0)

    # The paper itself passes under the wheels. Keep all other ink off it.
    for x in (13.5, 283.5):
        dots(x, 151.5, 1.5)
    c.showPage()
    c.setLineWidth(0.16 * mm)
    centre(148.5, 188, "OPENPLOTTER     /     M1 CAMERA REFERENCES", 16)
    centre(
        148.5,
        174,
        "Cut one pair. Keep each centre dot level with the moving paper mark.",
    )
    for i in range(6):
        x = 48.5 + 40 * i
        c.rect((x - 14) * mm, 79 * mm, 28 * mm, 70 * mm)
        for y in (90, 114, 138):
            dots(x, y, 2)
    centre(
        148.5,
        65,
        "Fixed marks  /  48 mm between outer centres.   Paper marks on page one  /  270 mm apart.",
    )
    c.line(98.5 * mm, 46 * mm, 198.5 * mm, 46 * mm)
    for x in (98.5, 198.5):
        c.line(x * mm, 44 * mm, x * mm, 48 * mm)
    centre(
        148.5,
        37,
        "100 mm     /     Print actual size, landscape, single-sided. Check both axes.",
    )
    centre(
        148.5,
        24,
        "Use matching stock. Keep targets flat. Never feed a cut template through the mechanism.",
        9,
    )
    c.save()


def build():
    DEST.mkdir(exist_ok=True)
    part = stand()
    bb = part.val().BoundingBox()
    assert abs(bb.zmin) < 1e-6 and abs(bb.zmax - TOP) < 1e-6
    printed = part.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, TOP))
    stl = DEST / "reference.stl"
    cq.exporters.export(printed, str(stl))
    check_stl(stl)
    print(f"One stand {part.val().Volume() / 1000:.2f} cm3, {TOP:.2f} mm to top")
    for econ in (False, True):
        for narrow in (False, True):
            parts = assembly(economy=econ, narrow=narrow)
            for sign in (-1, 1):
                pos = part.translate((sign * 166, 144, 0))
                parts[f"stand_{sign}"] = (pos, "blue", False)
                for name, (obj, *_) in parts.items():
                    if name.startswith("stand") or name == "base":
                        continue
                    gap = pos.val().distance(obj.val())
                    if gap < 1.99:
                        raise ValueError(f"{sign} and {name}: {gap}")
            check(parts)
            print("clear", econ, narrow)
    target = DEST / "reference.step"
    cq.exporters.export(part, str(target))
    again = cq.importers.importStep(str(target))
    assert again.val().isValid() and len(again.solids().vals()) == 1
    targets()


if __name__ == "__main__":
    build()
