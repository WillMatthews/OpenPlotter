"""Render an open base from the mounted STEP tessellation. Run inside Blender."""

import json
import re
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1 :]
source = Path(args[0]).resolve()
preview = "preview" in args
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.world = bpy.data.worlds.new("Photographic studio")
scene.world.color = (0.53, 0.57, 0.64)
scene.render.engine = "CYCLES"
scene.cycles.samples = 9 if preview else 64
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 2
scene.cycles.sample_clamp_indirect = 1.25
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.025
scene.render.resolution_percentage = 40 if preview else 100
scene.render.resolution_x = 1980
scene.render.resolution_y = 1350
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.10


def rgb(col):
    return [(int(col[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]


def material(name, colour, rough=0.43, metal=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = rgb(colour)
    node.inputs["Metallic"].default_value = metal
    node.inputs["Roughness"].default_value = rough
    return mat


def connect(mat, src, target):
    mat.node_tree.links.new(src, target)


def wood():
    mat = material("Birch", "cbac7e", 0.56)
    nodes = mat.node_tree.nodes
    coords = nodes.new("ShaderNodeTexCoord")
    scale = nodes.new("ShaderNodeVectorMath")
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = (3, 88, 35)
    connect(mat, coords.outputs["Generated"], scale.inputs[0])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1
    noise.inputs["Detail"].default_value = 3
    connect(mat, scale.outputs[0], noise.inputs["Vector"])
    mix = nodes.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value = rgb("aa7044")
    mix.inputs[2].default_value = rgb("eed4a2")
    connect(mat, noise.outputs["Fac"], mix.inputs[0])
    connect(mat, mix.outputs[0], nodes["Principled BSDF"].inputs["Base Color"])
    return mat


def board_texture(board):
    mat = material(board, "006752", 0.38)
    nodes = mat.node_tree.nodes
    rgb_out = None
    for layer, col in [("Cu", "11826a"), ("Silkscreen", "fbffed")]:
        svg = HERE.parent / board / "layers" / (board + "-F_" + layer + ".svg")
        target = source.parent / (board + "-" + layer + ".png")
        subprocess.run(
            ["inkscape", "-w", "1800", str(svg), "-o", str(target)],
            check=True,
            stderr=subprocess.DEVNULL,
        )
        img = nodes.new("ShaderNodeTexImage")
        img.image = bpy.data.images.load(str(target))
        mix = nodes.new("ShaderNodeMixRGB")
        connect(mat, img.outputs["Alpha"], mix.inputs[0])
        if rgb_out is None:
            mix.inputs[1].default_value = rgb("005140")
        else:
            connect(mat, rgb_out, mix.inputs[1])
        mix.inputs[2].default_value = rgb(col)
        rgb_out = mix.outputs[0]
    connect(mat, rgb_out, nodes["Principled BSDF"].inputs["Base Color"])
    bounds = re.search(r'width="([.0-9]+)mm" height="([.0-9]+)mm"', svg.read_text())
    return mat, tuple(map(float, bounds.groups()))


def texture(mesh, board):
    mat, (width, height) = board_texture(board)
    uv = mesh.uv_layers.new(name="PCB coordinates")
    for loop in mesh.loops:
        x, y, _z = mesh.vertices[loop.vertex_index].co
        u, v = {
            "motion": (113 + x, 90 - y),
            "transport": (x - 2, 90 - y),
            "mux": (171 - y, 12 - x),
        }[board]
        uv.data[loop.index].uv = ((u + 0.025) / width, 1 - (v + 0.025) / height)
    return mat


birch = wood()
black = material("Black", "202a31", 0.42)
ink = material("Midnight", "193246", 0.37)
body = material("Warm shell", "e8e4d6", 0.39)
pale = material("Ivory", "f5f4e9", 0.29)
steel = material("Steel", "b3bdc1", 0.28, 0.72)
gold = material("Gold", "e9b659", 0.27, 0.73)
pico = material("Pico", "4e8533", 0.44)
terminal = material("DC input", "046879", 0.35)
ceramic = material("Ceramic", "b59d75")
floor = material("Studio", "bfcace", 0.61)
secondary = material("Fastener", "657687", 0.33, 0.45)
driver = material("Stepper motor", "334550")
included = {
    "base",
    "shaft",
    "left_bearing",
    "right_bearing",
    "left_cheek",
    "right_cheek",
    "motor",
    "motor_shaft",
    "20T",
    "shaft_60T",
    "belt",
    "left_grit",
    "right_grit",
    "riser_112",
    "riser_198",
    "sled",
    "sideR",
    "sideL",
    "backR",
    "backL",
}


def assign(group, key, mesh):
    if group == "Shelf":
        if key.startswith("riser_") or key == "base":
            return birch
        if key in ("sideL", "sideR", "backL", "backR"):
            return body
        if key == "motor":
            return driver
        if key == "belt" or key.endswith("_grit"):
            return black
        if key.endswith("_cheek") or key == "sled":
            return ink
        if key.endswith("_post"):
            return black
        if key in ("20T", "shaft_60T"):
            return gold
        if key.startswith("foot"):
            return ink
        return (
            steel
            if key in ("shaft", "motor_shaft") or key.endswith("_bearing")
            else secondary
        )
    if key == "pcb":
        return texture(mesh, group)
    if key == "pico_pins":
        return gold
    if key == "pico":
        return pico
    if key.startswith("J"):
        if (group == "transport" and key == "J3") or (
            group == "motion" and key in ("J1", "J2")
        ):
            return terminal
        if (group == "transport" and (key in ("J1", "J2") or int(key[1:]) >= 30)) or (
            group == "motion" and key == "J8"
        ):
            return black
        return pale
    if key.startswith("C"):
        return steel if max(v.co.z for v in mesh.vertices) > 16 else ceramic
    return black


def accents(group, key, mesh, main):
    # Material zones change appearance only. Every triangle comes from STEP.
    if group == "Shelf" or key == "pcb":
        return
    z = max(v.co.z for v in mesh.vertices)
    mesh.materials.append(steel)
    mesh.materials.append(gold)
    mesh.materials.append(black)
    for p in mesh.polygons:
        c = p.center
        if key == "pico":
            if c.z > 23.5:
                p.material_index = 1 if c.y < 15 or c.y > 32 else 3
        elif key == "pico_pins" and c.z > 18:
            p.material_index = 3
        elif main == terminal and c.z > z - 0.5:
            p.material_index = 1
        elif (
            main == black
            and key.startswith("J")
            and c.z > 12.5
            and key not in ("J1", "J2")
        ):
            p.material_index = 2
        elif (
            main == pale and c.z < 13.7 or key.startswith(("R", "U")) and c.z < z - 0.7
        ):
            p.material_index = 1


def model():
    count = 0
    with source.open() as stream:
        for line in stream:
            count += 1
            group, key, _, points, faces = json.loads(line)
            if group == "Shelf":
                if key not in included and not key.startswith(
                    ("foot", "board_screw_", "base_screw_", "transport_", "mux_")
                ):
                    continue
            elif group not in ("mux", "transport", "motion"):
                continue
            mesh = bpy.data.meshes.new(group + "_" + key)
            mesh.from_pydata(points, [], faces)
            mesh.update()
            main = assign(group, key, mesh)
            mesh.materials.append(main)
            accents(group, key, mesh, main)
            obj = bpy.data.objects.new(mesh.name, mesh)
            scene.collection.objects.link(obj)
            if group == "Shelf":
                weld = obj.modifiers.new("Join CAD faces", "WELD")
                weld.merge_threshold = 0.001
                bevel = obj.modifiers.new("Edge highlights", "BEVEL")
                bevel.width = 0.35
                bevel.segments = 3
                bevel.harden_normals = True
                obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    if count != 738:
        raise ValueError(("Incomplete STEP mesh stream", count))
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, -17.01))
    bpy.context.object.data.materials.append(floor)


def setup():
    for pos, power, size in [
        ((-215, -260, 460), 3350000, 330),
        ((380, -45, 320), 1900000, 245),
        ((30, 375, 425), 2650000, 290),
    ]:
        bpy.ops.object.light_add(type="AREA", location=pos)
        lamp = bpy.context.object
        lamp.data.energy = power
        lamp.data.shape = "DISK"
        lamp.data.size = size
        lamp.rotation_euler = (
            (Vector((0, 60, 0)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )
    bpy.ops.object.camera_add()
    camera = bpy.context.object
    scene.camera = camera
    camera.data.type = "ORTHO"
    camera.data.clip_end = 4000
    focus = Vector((0, 88, 38))
    offset = Vector((80, -490, 1550))
    camera.location = focus + offset
    camera.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = 566
    scene.render.filepath = str(
        source.parent / "preview.png" if preview else HERE / "cutaway.png"
    )


model()
setup()
bpy.ops.render.render(write_still=True)
