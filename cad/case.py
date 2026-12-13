"""Enclosure for the shared base. Run with the CAD environment from README."""

import cadquery as cq
from rig import OUT, assembly, block, check
from verify import check_stl

DEST = OUT / "case"
MESH = OUT.parent / "mesh" / "case"
ANGLE = 7
# Reference is the upper face of the rear hinge edge.
HINGE = (0, 110, 112)


def incline(part):
    return part.rotate((0, 0, 0), (1, 0, 0), ANGLE).translate(HINGE)


def shell():
    parts = {}

    def add(name, part, color="bone", bed=None):
        parts[name] = (part, color, bed)

    def panel(name, part, color="bone", bed="front"):
        for side, x in (("L", -105), ("R", 105)):
            half = part.intersect(block(x, 80, 55, 209.6, 270, 160))
            add(name + side, half, color, bed)

    front = block(0, -38, 23, 408, 4, 46).edges("|Y").fillet(3)
    # Print the vents as through slots to avoid a thin unsupported backing.
    for i in range(16):
        vent = (
            cq.Workplane("XZ", origin=(-178 + i * 5, -35, 23))
            .slot2D(21, 2.6, 90)
            .extrude(6)
        )
        front = front.cut(vent)
    panel("apron", front)
    panel("throat", block(0, -38, 49, 408, 4, 6), "ink")
    upper = block(0, -38, 76.5, 408, 4, 35)
    for i in range(3):
        x = 112 + i * 29
        upper = upper.cut(block(x, -38, 79, 21, 6, 11).edges("|Y").fillet(2))
        key = (
            block(x, -39, 79, 19.8, 7, 9.8)
            .edges("|Y")
            .fillet(1.6)
            .edges("<Y")
            .fillet(0.7)
        )
        add("key" + str(i), key, "sun" if i == 0 else "slate", "front")
    upper = upper.cut(cq.Workplane("XZ", origin=(88, -35, 79)).circle(2.2).extrude(6))
    add("light", cq.Workplane("XZ", origin=(88, -35, 79)).circle(2).extrude(6), "mint")
    panel("fascia", upper, "ink")
    for d, side in ((-1, "L"), (1, "R")):
        # Side spine rests outside the 400 wide base. Flanges screw into base edges.
        cheek = (
            cq.Workplane("YZ", origin=(204, 0, 0))
            .polyline([(-40, -12), (210, -12), (210, 112), (110, 112), (-40, 93.58)])
            .close()
            .extrude(5)
            .edges("|X")
            .fillet(3)
        )
        for y in (-20, 84, 190):
            cheek = cheek.cut(
                cq.Workplane("YZ", origin=(203, y, -6)).circle(2.2).extrude(8)
            )
        if d == -1:
            for y, dia in [(138, 12.5), (160, 16)]:
                cheek = cheek.cut(
                    cq.Workplane("YZ", origin=(203, y, 23)).circle(dia / 2).extrude(8)
                )
            cheek = cheek.cut(block(206, 183, 23, 8, 14, 8).edges("|X").fillet(2))
        add("side" + side, cheek if d == 1 else cheek.mirror("YZ"), "bone", "side")
        add("end" + side, block(d * 180, -38, 55.5, 48, 4, 7), "ink", "front")
        # Slim side rails frame the acrylic without obstructing the pen.
        add("lip" + side, incline(block(d * 192, -73, -2, 24, 146, 4)), "bone", "slope")
        for y in (-17, 182):
            add(
                "foot" + side + str(y),
                cq.Workplane("XY", origin=(180 * d, y, -17)).circle(10).extrude(5),
                "ink",
            )
    rear = block(0, 158.3, 110, 408, 95.4, 4)
    for d in (-1, 1):
        for i in range(19):
            slot = (
                cq.Workplane("XY", origin=(d * (74 + 6 * i), 171, 107))
                .slot2D(46, 3, 90)
                .extrude(6)
            )
            rear = rear.cut(slot)
    panel("roof", rear, "bone", "top")
    panel("back", block(0, 208, 54, 408, 4, 108), "bone")
    # Two independent flat stock pieces. The front one lifts off for tall pens.
    add("window", incline(block(0, -51, -1.5, 359, 102, 3)), "smoke")
    add("insert", incline(block(0, -118.5, -1.5, 359, 32, 3)), "smoke")
    panel("sill", incline(block(0, -140.5, -2, 359, 11, 4)), "ink", "slope")
    return parts


def on_bed(part, bed):
    if bed == "slope":
        part = part.rotate((0, 0, 0), (1, 0, 0), -ANGLE)
    elif bed == "side":
        part = part.rotate((0, 0, 0), (0, 1, 0), 90)
    elif bed == "front":
        part = part.rotate((0, 0, 0), (1, 0, 0), 90)
    b = part.val().BoundingBox()
    return part.translate((-b.xmin, -b.ymin, -b.zmin))


def cabinet_frame():
    parts = shell()
    frame = assembly()
    # Trim the back of the deck by 2 mm and set front riser 1 mm back.
    frame["deck"] = (
        frame["deck"][0].cut(block(0, 210, 54, 310, 10, 10)),
        "cream",
        False,
    )
    frame["riser_-30"] = (frame["riser_-30"][0].translate((0, 1, 0)), "wood", False)
    full = {**frame, **parts}
    return full


def export():
    full = cabinet_frame()
    parts = shell()
    check(full)
    for rear in (3, 105, 202.5):
        check(
            dict(
                full, sheet=(block(0, rear - 105, 54.35, 297, 210, 0.1), "cream", False)
            )
        )
    for angle in (1, 30, 60, 85):
        lid = parts["window"][0].rotate(HINGE, (1, 110, 112), -angle)
        check(dict(full, window=(lid, "smoke", None)))
    DEST.mkdir(parents=True, exist_ok=True)
    MESH.mkdir(parents=True, exist_ok=True)
    files = []
    model = cq.Assembly(name="Cabinet")
    for name, (p, color, bed) in parts.items():
        model.add(p, name=name)
        if bed:
            stl = DEST / f"{name}.stl"
            cq.exporters.export(on_bed(p, bed), str(stl), tolerance=0.025)
            check_stl(stl)
    for name, (p, color, _) in full.items():
        files.append(f"{color}-{name}.stl")
        cq.exporters.export(p, str(MESH / files[-1]), tolerance=0.03)
    (MESH / "manifest.txt").write_text("\n".join(files))
    model.export(str(DEST / "cabinet.step"))
    print(len(parts), "case solids checked")


if __name__ == "__main__":
    export()
