"""Optional sacrificial underside index sheet and aperture contrast screen."""

import sys
from pathlib import Path

from experiment import BAR, INDEX

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))


def pdf(path):
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import mm
    from reportlab.pdfgen.canvas import Canvas

    c = Canvas(str(path), pagesize=landscape(A4), invariant=True)
    c.setTitle("OpenPlotter M1 underside marks / eight pairs / front margin 23.5 mm")
    for centre in INDEX:
        for x in (-BAR, BAR):
            c.rect(
                (148.5 + x - 8) * mm,
                (17.5 + centre - 4) * mm,
                16 * mm,
                8 * mm,
                stroke=0,
                fill=1,
            )
    c.showPage()
    c.save()


def photometry():
    from sim.edge_light import THRESHOLD, spot

    field = spot()
    full = float(field.current[-1])
    maximum = THRESHOLD / full
    print(
        f"Assumed 70% white {full * 0.70:.2f} uA. Critical dark fraction {maximum:.3f}."
    )
    for dark in (0.05, 0.15, 0.21, 0.25):
        print(
            f"{dark:.2f} gives {full * dark:.2f} uA, contrast crosses comparator = {dark < maximum < 0.70}"
        )


if __name__ == "__main__":
    pdf(HERE / "index.pdf")
    photometry()
