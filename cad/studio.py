"""Blender studio views of the actual cabinet export with illustrative decals and ink."""

from math import pi, sin
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent
folder = root / "mesh" / "case"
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
for key, value in palette.items():
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    rgba = [(int(value[i : i + 2], 16) / 255) ** 2.2 for i in [0, 2, 4]] + [1]
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = 0.38
    if key == "smoke":
        shader.inputs["Transmission Weight"].default_value = 0.83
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


for path in (folder / "manifest.txt").read_text().splitlines():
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


label(-136, 77, "OpenPlotter", 12)
for i in range(3):
    stroke(
        [(-189 + i * 4, -40.2, 72), (-184 + i * 4, -40.2, 82)],
        ["sun", "bone", "bone"][i],
        1.1,
    )
label(-73, 76.8, "A4   /   01", 5, "slate")
for i, word in enumerate(["LOAD", "PAUSE", "PEN"]):
    label(112 + 29 * i, 67.8, word, 3.9)
for i in range(3):
    box((111 + i * 29, -42.6, 79), (6, 0.15, 0.85), "bone")
for x in (-148.5, 148.5):
    stroke([(x - 2, -40.15, 41), (x, -40.15, 44), (x + 2, -40.15, 41)], "ink", 0.4)
box((0, 0, -19), (5000, 5000, 4), "desk")
box((0, -34, 54.37), (297, 210, 0.12), "paper")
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
for name, focus, offset in [
    ("openplotter", (0, 35, 33), (410, -840, 410)),
    ("panel", (-105, -30, 65), (-165, -320, 86)),
]:
    cam.location = Vector(focus) + Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(root.parent / "docs" / f"{name}.png")
    bpy.ops.render.render(write_still=True)
