"""Orthographic illustrations from the actual parts, invoked by scene.py."""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

folder = Path(sys.argv[-1])
palette, settings = json.loads((folder / "render.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 6
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.image_settings.color_mode = "RGBA"
scene.world = bpy.data.worlds.new("Diffuse")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (
    0.63,
    0.67,
    0.69,
    1,
)
materials = {}
for name, hexcode in palette.items():
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = tuple(
        (v / 255) ** 2.2 for v in bytes.fromhex(hexcode)
    ) + (1,)
    materials[name] = m
for pos, w in [((-410, -480, 690), 6e6), ((350, 40, 480), 2e6)]:
    bpy.ops.object.light_add(type="AREA", location=pos)
    l = bpy.context.object
    l.rotation_euler = (-l.location).to_track_quat("-Z", "Y").to_euler()
    l.data.energy = w
    l.data.size = 420
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.type = "ORTHO"
cam.data.clip_end = 2000
for name, (view, margin) in settings.items():
    for ob in list(scene.objects):
        if ob.type == "MESH":
            bpy.data.objects.remove(ob, do_unlink=True)
    q = (-Vector(view)).to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    vs = []
    for p in folder.glob(name + "-*.stl"):
        bpy.ops.wm.stl_import(filepath=str(p))
        ob = bpy.context.object
        ob.data.materials.append(materials[p.stem.split("-")[1]])
        vs.extend(q.inverted() @ v.co for v in ob.data.vertices)
    dims = [(min(b), max(b)) for b in zip(*vs)]
    dx, dy = [b - a for a, b in dims[:2]]
    cam.location = (
        q @ Vector([(a + b) / 2 for a, b in dims]) + Vector(view).normalized() * 760
    )
    cam.data.ortho_scale = max(dx, dy) * margin
    scene.render.resolution_percentage = 100
    scale = (1650 if name == "overall" else 1024) / max(dx, dy)
    scene.render.resolution_x = int(dx * scale)
    scene.render.resolution_y = int(dy * scale)
    scene.render.filepath = str(folder / (name + ".png"))
    bpy.ops.render.render(write_still=True)
