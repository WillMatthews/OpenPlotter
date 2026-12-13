"""Detachable output catcher. Dimensions in the machine's coordinate system."""

import cadquery as cq
from case import cabinet_frame
from rig import OUT, block, check, round_x, tube
from verify import check_stl

DEST = OUT / "tray"
AXIS_X = 156
AXIS_Z = 50
EXIT_Y = -61
INNER = 96
FLOOR_Z = -18


def along_y(x, y, z, length, d):
    return (
        cq.Workplane("XZ", origin=(x, y + length / 2, z)).circle(d / 2).extrude(length)
    )


def leaf():
    # Cut a notch for the free roller in each swinging support.
    wing = block((INNER + 156) / 2, -165, 53, 156 - INNER, 224, 1.8)
    # The transfer bearing and outer pivot keep a full-thickness seat.
    wing = wing.union(block(141, -165, 52.5, 30, 224, 2.8))
    wing = wing.union(block(INNER + 1.5, -165, 52.5, 3, 224, 2.8))
    wing = wing.edges("|Y and <X").fillet(0.65)
    wing = wing.union(along_y(156, -165, 50, 224, 8))
    wing = wing.cut(along_y(156, -165, 50, 226, 4.3))
    wing = wing.cut(block(140, EXIT_Y, 50, 13, 20, 22))
    wing = wing.union(block(130, EXIT_Y, 48, 6, 17, 8))
    wing = wing.union(block(149, EXIT_Y, 48, 4, 17, 8))
    return wing.cut(round_x(140, EXIT_Y, 46.3, 25, 4.2))


def half():
    floor = block(90, -165, -4, 179.6, 244, 4)
    # Leave a 1.8 mm skin and longitudinal supports at full height. Keep
    # the underside flat on the bed and the mounting zone solid.
    for x in range(16, 160, 28):
        pocket = block(x, -172, -2.6, 23, 216, 3.2).edges("|Z").fillet(4)
        if x >= 120:
            pocket = pocket.intersect(block(x, -190, -3, 24, 190, 6))
        floor = floor.cut(pocket)
    floor = floor.cut(cq.Workplane("XY", origin=(0, -287, -8)).circle(48).extrude(10))
    floor = floor.union(block(178, -165, 27, 3.6, 244, 58))
    floor = floor.union(block(112, -285, 7, 124, 4, 19))
    for y in (-49, -281):
        pillar = block(162, y, 35, 23, 6, 74)
        floor = floor.union(pillar.cut(along_y(AXIS_X, y, AXIS_Z + 16, 8, 4.4)))
    # Integrate the slotted journals with the outside wall. The original
    # separate uprights had no positive location or fastener at their feet.
    journal = block(172.8, EXIT_Y, 46, 7.6, 15, 96)
    journal = journal.cut(block(172.5, EXIT_Y, 80, 12, 8.5, 18))
    floor = floor.union(journal)
    for y in (-61, -80):
        for x in (129, 149):
            bore = cq.Workplane("XY", origin=(x, y, -7)).circle(2.25).extrude(6)
            sink = cq.Solid.makeCone(2.25, 4.75, 2.5, cq.Vector(x, y, -4.5))
            floor = floor.cut(bore).cut(sink)
    return floor.translate((0, 0, FLOOR_Z + 2))


def bracket():
    body = block(140, -23, -14, 36, 38, 4)
    body = body.union(block(140, -41.4, -19, 36, 2.8, 14))
    body = body.union(block(140, -66, -24, 36, 52, 4))
    for y in (-22, -61, -80):
        for x in (129, 149):
            body = body.cut(
                cq.Workplane("XY", origin=(x, y, -27)).circle(2.2).extrude(20)
            )
    return body


def tray(angle=0, engaged=False):
    parts = {}
    h = 62.4 if engaged else 67.4
    parts["exit_shaft"] = (round_x(0, EXIT_Y, h, 390, 8), "grey", False)
    for d, side in [(-1, "L"), (1, "R")]:

        def add(
            name, item, color="bone", moves=False, printed=False, *, d=d, side=side
        ):
            if moves:
                item = item.rotate((AXIS_X, 0, AXIS_Z), (AXIS_X, 1, AXIS_Z), -angle)
            if d < 0:
                item = item.mirror("YZ")
            parts["tray_" + name + side] = (item, color, printed)

        add("floor", half(), printed=True)
        add("shoe", bracket(), "ink", printed=True)
        add("wing", leaf(), "slate", True, True)
        add("hinge", along_y(156, -165, 50, 240, 4), "grey")
        add("idler", tube(140, EXIT_Y, 46.3, 11, 16, 4), "black", True)
        add("pin", round_x(140, EXIT_Y, 46.3, 23, 4), "grey", True)
        add("drive", tube(140, EXIT_Y, h, 10, 16, 8), "black")
    return parts


def export():
    cabinet = cabinet_frame()
    base = tray()
    check({**cabinet, **base})
    for angle in (0, 20, 45, 70, 90):
        parts = tray(angle)
        parts["stack"] = (block(0, -170, FLOOR_Z + 0.5, 297, 210, 1), "paper", False)
        if angle == 90:
            parts["falling"] = (block(0, -170, 31, 297, 210, 0.1), "paper", False)
        check(parts)
    for rear in (198, 3, -64):
        check(
            {
                **tray(engaged=rear != 198),
                "sheet": (block(0, rear - 105, 54.35, 297, 210, 0.1), "paper", False),
            }
        )
    DEST.mkdir(parents=True, exist_ok=True)
    model = cq.Assembly(name="Catcher")
    for n, (part, _, printed) in base.items():
        model.add(part, name=n)
        if printed:
            b = part.val().BoundingBox()
            stl = DEST / f"{n}.stl"
            cq.exporters.export(
                part.translate((-b.xmin, -b.ymin, -b.zmin)), str(stl), tolerance=0.02
            )
            check_stl(stl)
    model.export(str(DEST / "catcher.step"))
    print("Output tray sampled at five opening angles")


if __name__ == "__main__":
    export()
