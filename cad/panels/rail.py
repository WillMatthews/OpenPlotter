"""Seam-free front and flat-stock body for Rail 350. Use with the 37-part kit."""

from zipfile import ZIP_DEFLATED, ZipFile

import cadquery as cq
from case import on_bed
from hand import audit, model, power
from manual import model as manual
from panels import book, build
from hand_lever import model as release
from visor import model as visor
from pen_wire.wire import box
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen.canvas import Canvas
from rig import check, round_x
from verify import check_stl

Z = (18, 53)
Y = -15
HERE = build.HERE


def bracket():
    # Lacing holes stay open on both faces. Drill and tap before fitting.
    p = power.tab().union(box(197, 204, -20, -10, 13, 58))
    for low, high in ((13, 19), (27, 44), (52, 58)):
        p = p.union(box(197, 204, -23.5, -20, low, high))
    for z in Z:
        p = p.cut(round_x(200, Y, z, 12, 2.5))
    return p


def install(data):
    parts = data.copy()
    cut = {}
    for name in ("front", "back", "roof"):
        cut[name] = build.join(data, name), data[name + "L"][1], data[name + "L"][2]
        for suffix in "LR":
            del parts[name + suffix]
    cut["sideL"] = parts["sideL"]
    panel = manual.frame()["sideR"][0]
    for z in Z:
        panel = panel.cut(round_x(206.5, Y, z, 8, 3.4))
        bolt = round_x(204, Y, z, 10, 2.4).union(round_x(210.5, Y, z, 3, 5.5))
        parts["tab_bolt" + str(z)] = bolt, "grey", None
    cut["sideR"] = panel, "bone", "side"
    parts.update(cut)
    parts["buck_tab"] = bracket(), "ink", "side"
    return parts, cut


def export():
    machine, profiles = install(model.build(rear=198, keys=True))
    check(machine)
    print("checked", len(machine), flush=True)
    # The joined face fits inside the two full-width swept prisms plus ends.
    audit.service({k: v for k, v in machine.items() if k != "front"})
    build.profiles("rail350", profiles)
    # Keep the alternative profile away from the five standard cuts.
    extra = HERE / "rail350-handle"
    for angle in (0, release.OPEN):
        combined, cuts = install(visor.fit(release.build(angle, tool=True)))
        check(combined)
        print("combined", angle, len(combined), flush=True)
    build.profiles(extra.name, {"sideL": cuts["sideL"]})
    file = HERE / "buck_tab.stl"
    cq.exporters.export(
        on_bed(bracket(), "side"), str(file), tolerance=0.01, angularTolerance=0.08
    )
    check_stl(file)
    doc = Canvas(str(HERE / "rail350.pdf"), pagesize=landscape(A4), invariant=1)
    book.page(doc, "rail350")
    doc.save()
    directory = HERE / "rail350"
    with ZipFile(HERE / "rail350.zip", "w", compression=ZIP_DEFLATED) as z:
        for item in sorted([directory / "stock.csv", *directory.glob("*.dxf")]):
            z.write(item, item.name)
        z.write(extra / "sideL.dxf", "lever-option/sideL.dxf")


if __name__ == "__main__":
    export()
