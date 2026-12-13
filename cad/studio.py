"""Blender studio views of the actual cabinet export with illustrative decals and ink."""

import sys
from math import pi, sin
from pathlib import Path

import bpy

concept = sys.argv[-1] if "--" in sys.argv else ""
from mathutils import Vector

wiring = concept == "wiring"
visor = concept == "visor"
fitted = concept == "fitted"
hand = concept == "hand" or wiring or visor or fitted
if hand:
    concept = ""
square = concept == "square"
if square:
    concept = ""
fabric = concept == "fabric"
pocket = concept == "basket" or fabric
batch = concept == "batch" or pocket
if batch:
    concept = ""
root = Path(__file__).resolve().parent
folder = root / "mesh" / ("basket" if pocket else "batch" if batch else "case")
if square:
    folder = root / "mesh" / "square"
if hand:
    folder = root / "mesh" / ("fitted" if fitted else "hand")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1600
scene.render.resolution_y = 1000
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
palette = {
    "bone": "eee7d6",
    "ink": "202931",
    "slate": "546370",
    "sun": "ff6424",
    "mint": "60ffbb",
    "smoke": "778d9c",
    "grey": "969f9f",
    "cream": "c8ccca",
    "gold": "e9ac44",
    "wood": "26292b",
    "blue": "315465",
    "orange": "d55723",
    "black": "18232a",
    "desk": "a59f96",
    "paper": "fffdf7",
    "teal": "146886",
}
if concept:
    scene.cycles.samples = 48
    scene.render.resolution_x = 1344
    scene.render.resolution_y = 840
    palette["desk"] = "b4b1a9"
    palette["screen"] = "090e12"
    palette.update(
        {
            "A": {
                "bone": "eeeFEB",
                "slate": "c3c9c7",
                "ink": "435260",
                "mint": "19c9af",
                "smoke": "516a70",
            },
            "B": {
                "bone": "e2e4e7",
                "ink": "333943",
                "black": "15191e",
                "slate": "505863",
                "sun": "ff9a37",
                "smoke": "465569",
            },
            "C": {
                "bone": "efdfc2",
                "ink": "135258",
                "slate": "2d7174",
                "mint": "a7ffe3",
                "sun": "ff712d",
                "smoke": "4ca599",
            },
        }[concept]
    )
if pocket:
    palette.update(desk="d2cfc5", birch="ceb597", felt="65798B", rail="847d72")
    scene.cycles.samples = 48 if fabric else 96
    scene.render.resolution_x = 1250
    scene.render.resolution_y = 1450
for key, value in palette.items():
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    rgba = [(int(value[i : i + 2], 16) / 255) ** 2.2 for i in [0, 2, 4]] + [1]
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = 0.38
    if key == "smoke":
        shader.inputs["Transmission Weight"].default_value = 0.18 if concept else 0.83
        shader.inputs["Roughness"].default_value = 0.14
        shader.inputs["IOR"].default_value = 1.49
    if key == "mint":
        shader.inputs["Emission Color"].default_value = rgba
        shader.inputs["Emission Strength"].default_value = 2.5


def finish(obj, color, bevel=0):
    obj.data.materials.append(bpy.data.materials[color])
    if bevel:
        edge = obj.modifiers.new("Soft tooling edges", "BEVEL")
        edge.width = bevel
        edge.segments = 4
        edge.harden_normals = True
        obj.modifiers.new("Normals", "WEIGHTED_NORMAL")


for path in [] if concept else (folder / "manifest.txt").read_text().splitlines():
    if fabric and path == "felt-pocket.stl":
        continue
    bpy.ops.wm.stl_import(filepath=str(folder / path))
    color, name = Path(path).stem.split("-", 1)
    obj = bpy.context.object
    obj.name = name
    finish(
        obj,
        color,
        0
        if name.startswith("fascia")
        else 0.65
        if color in ("ink", "bone", "smoke", "slate")
        else 0,
    )


if visor:
    for key in ("turnL2", "turnR2"):
        bpy.data.objects[key].hide_render = True
    for key in ("ink-socketL", "ink-socketR", "smoke-visor"):
        path = root / "mesh" / "visor" / (key + ".stl")
        bpy.ops.wm.stl_import(filepath=str(path))
        colour, name = key.split("-")
        obj = bpy.context.object
        obj.name = name
        finish(obj, colour, 0.3)


def box(pos, size, color, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    finish(obj, color, bevel)


def stroke(points, color, r):
    curve = bpy.data.curves.new("Stroke", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = r
    curve.bevel_resolution = 2
    line = curve.splines.new("POLY")
    line.points.add(len(points) - 1)
    for vertex, xyz in zip(line.points, points):
        vertex.co = (*xyz, 1)
    obj = bpy.data.objects.new("Ink", curve)
    scene.collection.objects.link(obj)
    finish(obj, color)


def label(x, z, word, size, color="bone", y=-40.12):
    bpy.ops.object.text_add(location=(x, y, z), rotation=(pi / 2, 0, 0))
    t = bpy.context.object
    font = Path("/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf")
    if font.exists():
        t.data.font = bpy.data.fonts.load(str(font))
    t.data.body = word
    t.data.align_x = "CENTER"
    t.data.align_y = "CENTER"
    t.data.size = size
    t.data.space_character = 1.07
    finish(t, color)


if not concept:
    before = set(bpy.data.objects)
    label(-136, 77, "OpenPlotter", 12)
    for i in range(3):
        stroke(
            [(-189 + i * 4, -40.2, 72), (-184 + i * 4, -40.2, 82)],
            ["sun", "bone", "bone"][i],
            1.1,
        )
    label(-73, 76.8, "A4   /   01", 5, "slate")
    if hand:
        label(153, 77, "350   /   HAND", 5.5, "bone")
        for x in range(105, 136, 5):
            stroke(
                [(x, -40.15, 74), (x, -40.15, 80 if x % 10 == 0 else 77)],
                "sun" if x == 120 else "slate",
                0.45,
            )
    for i, word in enumerate([] if hand else ["LOAD", "PAUSE", "PEN"]):
        label(112 + 29 * i, 67.8, word, 3.9)
    for i in range(0 if hand else 3):
        box((111 + i * 29, -42.6, 79), (6, 0.15, 0.85), "bone")
    if batch:
        for obj in set(bpy.data.objects) - before:
            obj.location.y -= 46
    for x in (-148.5, 148.5):
        stroke([(x - 2, -40.15, 41), (x, -40.15, 44), (x + 2, -40.15, 41)], "ink", 0.4)

else:
    from math import cos

    def disc(x, z, r, depth, y, col):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=80,
            radius=r,
            depth=depth,
            rotation=(pi / 2, 0, 0),
            location=(x, y, z),
        )
        finish(bpy.context.object, col, 0.55)

    def lid(z, width, depth, offset, thick, color, bevel):
        box((0, offset, z), (width, depth, thick), color, bevel)
        bpy.context.object.rotation_euler.x = 0.055

    def pill(x, y, z, w, h, color):
        # Capsule in the face plane.
        box((x, y, z), (w - h, 0.6, h), color)
        for sign in (-1, 1):
            disc(x + sign * (w - h) / 2, z, h / 2, 0.6, y, color)

    if concept == "A":
        # Ceramic white shell, soft radii, diffused status line.
        box((0, 85, 25), (418, 250, 56), "bone", 14)
        box((0, 85, 76), (418, 250, 36), "bone", 14)
        box((0, 88, 55), (397, 236, 15), "ink", 7)
        for d in (-1, 1):
            box((d * 187, 86, 57), (44, 245, 34), "bone", 11)
        lid(94, 398, 224, 85, 12, "bone", 5)
        lid(102, 352, 143, 64, 5, "smoke", 2.4)
        pill(0, -40.4, 77, 55, 1.75, "mint")
        label(-146, 77, "openplotter", 9, "ink", -40.6)
        disc(168, 77, 9, 2, -40, "slate")
        disc(168, 77, 8, 2, -41, "bone")
        stroke(
            [(166, -42.1, 74), (171, -42.1, 77), (166, -42.1, 80), (166, -42.1, 74)],
            "teal",
            0.42,
        )
        for x in (125, 143):
            disc(x, 77, 4.7, 1, -40.1, "slate")
        for x in (124, 126):
            box((x, -40.8, 77), (0.6, 0.3, 3.6), "ink")
        stroke([(141, -40.85, 76), (143, -40.85, 78), (145, -40.85, 76)], "ink", 0.46)
    elif concept == "B":
        # Dark tool, flush glass, inset amber OLED and tactile dial.
        box((0, 85, 23), (416, 248, 56), "ink", 5)
        box((0, 85, 79), (416, 248, 41), "ink", 5)
        box((0, 88, 55), (398, 226, 15), "black", 3)
        for d in (-1, 1):
            box((d * 190, 86, 55), (36, 243, 31), "ink", 4)
        lid(100, 416, 245, 85, 8, "black", 3)
        lid(106, 405, 225, 83, 4, "smoke", 1.5)
        for i in range(43):
            box((207, -19 + i * 5.0, 24), (3, 2.1, 40), "slate", 0.7)
        box((0, -39.6, 79), (399, 2, 30), "black", 0.9)
        label(-150, 79, "OPENPLOTTER", 8, "bone", -40.8)
        label(-91, 79, "01", 8, "sun", -40.8)
        box((101, -40.8, 79), (80, 0.5, 23), "screen")
        label(100, 82, "03 / 10      68%", 7, "sun", -41.2)
        box((101, -41.2, 74), (60, 0.3, 0.9), "slate")
        box((91, -41.5, 74), (40, 0.3, 1.2), "sun")
        disc(172, 79, 15, 5, -42, "slate")
        disc(172, 79, 13, 7, -44, "ink")
        for i in range(40):
            a = 2 * pi * i / 40
            box(
                (172 + 13 * cos(a), -45, 79 + 13 * sin(a)),
                (0.85, 4, 0.85),
                "slate",
                0.25,
            )
        box((172, -47.6, 88), (1, 0.35, 5), "sun", 0.1)
        disc(36, 79, 5, 2, -41, "sun")
        disc(17, 79, 5, 2, -41, "slate")
    else:
        # Ribbed, warm mineral base, contrasting deep-water cassette and physical keys.
        box((0, 85, 24), (414, 248, 55), "bone", 9)
        box((0, 85, 77), (418, 250, 37), "ink", 8)
        box((0, 86, 54), (400, 230, 13), "black", 4)
        for d in (-1, 1):
            box((d * 187, 85, 55), (40, 242, 26), "ink", 6)
        lid(97, 414, 245, 85, 10, "ink", 4)
        lid(103, 359, 130, 39, 6, "smoke", 2)
        for i in range(14):
            box((0, 119 + i * 5.4, 105.5 + i * 0.3), (380, 3, 3), "slate", 1.3)
        for i in range(92):
            box((-182 + i * 4, -39.1, 23), (2, 0.95, 31), "bone", 0.46)
        label(-134, 77, "OpenPlotter", 12, "bone", -40.4)
        for i in range(3):
            stroke([(-190 + 4 * i, -40.3, 71), (-184 + 4 * i, -40.3, 83)], "mint", 1.1)
        pill(115, -40.1, 77, 134, 24, "black")
        for i, name in enumerate(["LOAD", "HOLD", "PEN"]):
            x = 78 + 37 * i
            box((x, -43, 77), (33, 7, 17), "sun" if i == 0 else "bone", 3)
            label(x, 77, name, 5, "black", -46.65)
        for i in range(10):
            box(
                (7 + i * 3, -40.2, 77),
                (1.5, 0.4, 6),
                "mint" if i < 6 else "slate",
                0.15,
            )
    box((0, 86, -9), (385, 222, 16), "black", 6)
if square:
    box((0, 0, -19), (5000, 5000, 4), "desk")
    scene.cycles.samples = 96
    scene.render.resolution_x = 1250
    scene.render.resolution_y = 850
    for side in ("L", "R"):
        obj = bpy.data.objects["stop" + side]
        finish_edge = obj.modifiers.new("Break edge", "BEVEL")
        finish_edge.width = 0.35
        finish_edge.segments = 3
elif pocket:
    import json

    # Context only. Shelf and receiver are the CAD parts. Vertical wall
    # standards, brackets, fasteners and finish are illustrative.
    box((0, 297, 0), (5000, 18, 5000), "desk")
    for side in (-1, 1):
        x = side * 258
        box((x, 274, 0), (28, 28, 1900), "bone", 1.5)
        for k in range(-14, 16):
            for dx in (-6, 6):
                box((x + dx, 259.8, k * 32), (3.6, 1, 15), "rail", 0.45)
        box((x, 116, -52), (18, 288, 20), "bone", 1.5)
        box((x, 254, -98), (18, 14, 112), "bone", 1.2)
        stroke([(x, 250, -142), (x, 55, -58)], "bone", 6)
    # Sheet follows the elastica coordinates instead of a straight overhang.
    path = json.loads((folder / "path.json").read_text())
    mesh = bpy.data.meshes.new("Long grain drape")
    vertices = [(x, y, z) for y, z in path for x in (-148.5, 148.5)]
    mesh.from_pydata(
        vertices, [], [(i, i + 2, i + 3, i + 1) for i in range(0, len(vertices) - 2, 2)]
    )
    sheet = bpy.data.objects.new("Active page", mesh)
    scene.collection.objects.link(sheet)
    finish(sheet, "paper")
    sheet.modifiers.new("Stock", "SOLIDIFY").thickness = 0.10
    for k in range(47):
        pts = []
        for j in range(301):
            f = j / 300
            u = 2 * pi * f
            length = (
                70
                + 25 * sin(u * 2 + k * 0.075) * sin(0.5 * u)
                + 0.87 * (k - 23)
                + 6 * sin(5 * u - k * 0.04)
            )
            index = length / 146 * (len(path) - 2) + 1
            i = int(index)
            t = index - i
            y, z = [a * (1 - t) + b * t for a, b in zip(path[i], path[i + 1])]
            pts.append((246 * (f - 0.5), y - 0.15, z + 0.15))
        stroke(pts, "sun" if 26 <= k <= 31 else "teal", 0.25)
    if fabric:
        sys.path.insert(0, str(root))
        from fabric_scene import sew

        sew(finish, stroke)
    box((0, -85, -285), (297, 0.8, 210), "paper")
else:
    if hand:
        scene.cycles.samples = 28
        scene.render.resolution_x = 1500
        scene.render.resolution_y = 975
    if batch:
        box((0, 85, -21.5), (418, 250, 9), "wood")
        box((0, -190, -24), (359, 190, 4), "wood")
    box((0, 0, -28 if batch else -19), (5000, 5000, 4), "desk")
    if not batch:
        box((0, -34, 54.37), (297, 210, 0.12), "paper")
    else:
        for k in range(38):
            r = 10 + k * 1.4
            stroke(
                [
                    (
                        1.8 * r * sin(t * pi / 100),
                        -186 + r * sin(t * pi / 100 + 1 + k * 0.026),
                        -17.53,
                    )
                    for t in range(201)
                ],
                "teal",
                0.2,
            )
    for i in range(56):
        t = i / 55
        pts = []
        for j in range(301):
            x = j / 300
            a = x * 2 * pi
            y = (
                -94
                + 24 * sin(a * 2 + t * 3) * sin(a * 0.5)
                + 23 * (t - 0.5)
                + 6 * sin(5 * a - t * 2)
            )
            pts.append((246 * (x - 0.5), y, 54.46))
        stroke(pts, "sun" if 33 <= i <= 39 else "teal", 0.165)
scene.world = bpy.data.worlds.new("Ambient")
scene.world.color = (0.38, 0.41, 0.45)
for pos, energy, size in [
    ((-280, -380, 610), 5400000, 480),
    ((300, 260, 440), 3600000, 310),
    ((400, -250, 220), 1200000, 360),
]:
    bpy.ops.object.light_add(type="AREA", location=pos)
    lamp = bpy.context.object
    lamp.data.energy = energy
    lamp.data.size = size
    lamp.rotation_euler = (
        (Vector((0, 50, 30)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
    )
bpy.ops.object.camera_add()
scene.camera = cam = bpy.context.object
cam.data.clip_end = 5000
cam.data.lens = 62
for name, focus, offset in (
    [
        ("rail350", (0, 37, 68), (371, -834, 425)),
        ("return", (136, -23, 60), (121, -305, 147)),
    ]
    if hand
    else [
        ("ready", (0, 86, 62), (450, -675, 555)),
        ("section", (120, 193, 88), (187, -113, 81)),
    ]
    if square
    else [
        ("fabric", (0, 10, -12), (670, -1360, 275)),
        ("fabric-detail", (65, -138, -225), (392, -543, 167)),
    ]
    if fabric
    else [("basket", (0, 10, -12), (670, -1360, 275))]
    if pocket
    else [("batch", (0, -10, 128), (730, -1435, 738))]
    if batch
    else (
        [("option-" + concept, (0, 35, 33), (410, -840, 410))]
        if concept
        else [
            ("openplotter", (0, 35, 33), (410, -840, 410)),
            ("panel", (-105, -30, 65), (-165, -320, 86)),
        ]
    )
):
    if fitted:
        offset = (-435, -870, 365)
        focus = (-9, 36, 70)
        scene.cycles.samples = 50
    if (visor or fitted) and name == "return":
        continue
    if wiring and name != "return":
        continue
    if name == "fabric-detail":
        scene.render.resolution_x = 1250
        scene.render.resolution_y = 930
        cam.data.lens = 55
    cam.location = Vector(focus) + Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(root.parent / "docs" / f"{name}.png")
    if hand:
        scene.render.filepath = str(root / "hand" / f"{name}.png")
        if fitted:
            scene.render.filepath = str(root / "fitted" / "rail.png")
        if visor:
            scene.render.filepath = str(root / "visor" / "covered.png")
        if name == "return":
            bpy.data.objects["frontR"].hide_render = True
            bpy.data.objects["lipR"].hide_render = True
            bpy.data.objects["frontL"].hide_render = True
            for obj in bpy.data.objects:
                if obj.type in ("FONT", "CURVE") or obj.name.startswith(
                    ("turnR", "pinR")
                ):
                    obj.hide_render = True
    if square:
        scene.render.filepath = str(root / "square" / f"{name}.png")
        if name == "section":
            for key in ("sideR", "roofR", "roofL", "window", "lipR"):
                bpy.data.objects[key].hide_render = True
            bpy.data.objects["sheet"].data.materials[0] = bpy.data.materials["teal"]
    bpy.ops.render.render(write_still=True)
