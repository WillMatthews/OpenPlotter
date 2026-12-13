"""Render the choice panels with Blender. Pass keys after -- to rebuild a subset."""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "mesh" / "choices"
OUT = ROOT.parent / "docs" / "hardware"
OUT.mkdir(exist_ok=True)
PALETTE = {
    "bone": "e8dcc2",
    "ink": "243641",
    "slate": "657982",
    "sun": "f15a24",
    "mint": "65b69e",
    "grey": "9da5a6",
    "cream": "ddd5bc",
    "gold": "df9933",
    "wood": "bea17d",
    "blue": "276079",
    "orange": "f16a29",
    "black": "252d37",
    "paper": "fff8eb",
    "teal": "139387",
    "smoke": "6d858c",
    "backdrop": "efece3",
    "text": "192e38",
    "quiet": "155954",
}
FONT = Path("/usr/share/fonts/truetype/dejavu")


def object_at(name, data, pos):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    return obj


def text(body, x, y, size, bold):
    curve = bpy.data.curves.new(body, "FONT")
    curve.body = body
    curve.font = bpy.data.fonts.load(
        str(FONT / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"))
    )
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    obj = object_at(body, curve, (x, y, 450))
    obj.data.materials.append(bpy.data.materials["text" if bold else "quiet"])
    obj.visible_shadow = False
    bpy.context.view_layer.update()
    if obj.dimensions.x > 565:
        curve.size *= 565 / obj.dimensions.x


def draw(key):
    print("View", key, flush=True)
    folder = SOURCE / key
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 40
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 3
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 510
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("Studio")
    sc.world.color = (0.68, 0.71, 0.74)
    for name, tint in PALETTE.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        node = mat.node_tree.nodes.get("Principled BSDF")
        color = [(int(tint[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]
        node.inputs["Base Color"].default_value = color
        if name == "backdrop":
            node.inputs["Base Color"].default_value = [0.65 * x for x in color[:3]] + [
                1
            ]
            node.inputs["Emission Color"].default_value = color
            node.inputs["Emission Strength"].default_value = 0.38
        if name in ("text", "quiet"):
            node.inputs["Base Color"].default_value = (0, 0, 0, 1)
            node.inputs["Emission Color"].default_value = color
            node.inputs["Emission Strength"].default_value = 1
            node.inputs["Specular IOR Level"].default_value = 0
        if name in ("grey", "gold"):
            node.inputs["Metallic"].default_value = 0.55
            node.inputs["Roughness"].default_value = 0.31
    for i, (title, subtitle, angle, files) in enumerate(
        json.loads((folder / "panels.json").read_text())
    ):
        R = Vector(angle).to_track_quat("Z", "Y").inverted().to_matrix().to_4x4()
        objects = []
        pts = []
        for path, color in files:
            bpy.ops.wm.stl_import(filepath=str(folder / path))
            ob = bpy.context.object
            objects.append(ob)
            ob.data.materials.append(bpy.data.materials[color])
            pts.extend(R @ p.co for p in ob.data.vertices)
        lo, hi = [Vector([f(axis) for axis in zip(*pts)]) for f in (min, max)]
        s = min(540 / (hi.x - lo.x), 322 / (hi.y - lo.y), 380 / max(1, hi.z - lo.z))
        mid = (hi + lo) / 2
        mid.z = lo.z
        x = 640 * i - 320
        T = (
            Matrix.Translation((x, 42, 10))
            @ Matrix.Scale(s, 4)
            @ Matrix.Translation(-mid)
            @ R
        )
        for ob in objects:
            ob.matrix_world = T
        text(title, x, -163, 44, True)
        text(subtitle, x, -209, 33, False)
    bpy.ops.mesh.primitive_plane_add(size=4000)
    bpy.context.object.data.materials.append(bpy.data.materials["backdrop"])
    for pos, energy, size in [
        ((-430, 580, 1100), 11200000, 840),
        ((640, 0, 980), 5800000, 680),
    ]:
        data = bpy.data.lights.new("Softbox", "AREA")
        data.energy = energy
        data.size = size
        object_at("Softbox", data, pos)
    camera = bpy.data.cameras.new("Camera")
    camera.type = "ORTHO"
    camera.ortho_scale = 1280
    camera.clip_end = 4000
    sc.camera = object_at("Camera", camera, (0, 0, 2000))
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 94
    sc.render.filepath = str(OUT / (key + ".jpg"))
    bpy.ops.render.render(write_still=True)


keys = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
for key in keys or sorted(
    f.name for f in SOURCE.iterdir() if (f / "panels.json").exists()
):
    draw(key)
