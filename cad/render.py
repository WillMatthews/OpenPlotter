"""Run with Blender in background mode after rig.py --render."""

from pathlib import Path

import bpy
from mathutils import Vector

here = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.001
palette = {
    "blue": "236080",
    "grey": "a0aeb7",
    "wood": "cfaa77",
    "gold": "e8ab3c",
    "cream": "e2e7e9",
    "orange": "f56f3a",
    "black": "26333b",
}
for color, hex_value in palette.items():
    mat = bpy.data.materials.new(color)
    mat.diffuse_color = [
        float(int(hex_value[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)
    ] + [1]
    mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs[
        "Base Color"
    ].default_value = mat.diffuse_color
for filename in (here / "mesh" / "manifest.txt").read_text().splitlines():
    path = here / "mesh" / filename
    color, name = path.stem.split("-", 1)
    bpy.ops.wm.stl_import(filepath=str(path))
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(bpy.data.materials[color])
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.world = bpy.data.worlds.new("Studio")
scene.world.color = (0.68, 0.72, 0.76)
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (
    0.63,
    0.72,
    0.8,
    1,
)
for pos, energy, size in [
    ((-200, -300, 450), 3500000, 350),
    ((350, 100, 300), 2100000, 240),
]:
    bpy.ops.object.light_add(type="AREA", location=pos)
    lamp = bpy.context.object
    lamp.data.energy = energy
    lamp.data.shape = "DISK"
    lamp.data.size = size
    lamp.rotation_euler = (
        (Vector((0, 60, 0)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
    )
bpy.ops.object.camera_add()
scene.camera = camera = bpy.context.object
camera.data.type = "ORTHO"
camera.data.clip_end = 3000
scene.render.resolution_x = 1440
scene.render.resolution_y = 810
scene.render.resolution_percentage = 100
for view, focus, offset, width in [
    ("rig", (0, 75, 12), (355, -730, 455), 535),
    ("nip", (151, 0, 51), (-220, -350, 145), 145),
]:
    camera.location = Vector(focus) + Vector(offset)
    camera.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = width
    scene.render.filepath = str(here.parent / "docs" / f"{view}.png")
    bpy.ops.render.render(write_still=True)
