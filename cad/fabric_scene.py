"""Blender representation of sewn seams and full fabric gussets. Dimensions in mm."""

from math import cos, pi, sin

import bpy


def sew(finish, stroke):
    mats = bpy.data.materials
    for name, color in (
        ("textile", "536d80"),
        ("lining", "8395a0"),
        ("thread", "a8b7b8"),
        ("edge", "475c6c"),
        ("tag", "f36c30"),
    ):
        mat = mats.new(name)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        p = nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value = [
            (int(color[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)
        ] + [1]
        p.inputs["Roughness"].default_value = 0.84
        p.inputs["Sheen Weight"].default_value = 0.215
        if name == "textile":
            link = mat.node_tree.links.new
            uv = nodes.new("ShaderNodeTexCoord")
            noise = nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 1.15
            noise.inputs["Detail"].default_value = 2
            link(uv.outputs["Object"], noise.inputs["Vector"])
            bump = nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.42
            bump.inputs["Distance"].default_value = 0.4
            link(noise.outputs["Fac"], bump.inputs["Height"])
            link(bump.outputs["Normal"], p.inputs["Normal"])

    def surface(name, fn, n, m, mat, thick=0.64):
        mesh = bpy.data.meshes.new(name)
        verts = [fn(i / n, j / m) for j in range(m + 1) for i in range(n + 1)]
        faces = [
            (a, a + 1, a + n + 2, a + n + 1)
            for j in range(m)
            for i in range(n)
            if (a := i + (n + 1) * j) >= 0
        ]
        mesh.from_pydata(verts, [], faces)
        for face in mesh.polygons:
            face.use_smooth = True
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        finish(obj, mat)
        obj.data.materials.append(mats["lining"])
        solid = obj.modifiers.new("Cloth and lining", "SOLIDIFY")
        solid.thickness = thick
        solid.offset = 0
        solid.material_offset = 1

    def edge(t, front):
        return -202 + 102 * t if front else -51 - 20 * t

    def cloth(u, t, front):
        x = 318 * (u - 0.5)
        wave = sin(pi * t)
        depth = (
            (
                5.5
                + 2 * sin(11 * u + 2 * t)
                + 1.8 * sin(31 * u - 4 * t)
                + 0.75 * sin(60 * u)
            )
            * sin(pi * u) ** 0.64
            * wave
        )
        y = edge(t, front) + (-depth if front else depth)
        z = -106 - 284 * t - 1.2 * sin(pi * u) * sin(pi * t)
        return x, y, z

    for front in (True, False):
        surface(
            "Outer",
            lambda u, v, front=front: cloth(1 - u if front else u, v, front),
            96,
            70,
            "textile",
        )
        y = edge(0, front)
        stroke([(-155, y, -102), (155, y, -102)], "edge", 2.7)
        stroke([(-155, y, -104.3), (155, y, -104.3)], "textile", 1.87)
        stroke([(-159, y, -106), (159, y, -106)], "edge", 0.86)
        for x in range(-155, 155, 5):
            a, b, c = cloth((159 + x) / 318, 0.017, front)
            stroke([(a, b - 0.48, c), (a + 3, b - 0.48, c)], "thread", 0.23)
        for u in (0, 1):
            stroke([cloth(u, t / 60, front) for t in range(61)], "edge", 1.05)

    for sign in (-1, 1):

        def side(u, t, sign=sign):
            v = 1 - u if sign > 0 else u
            return (
                sign * (159 + 3 * sin(pi * t) * sin(pi * v)),
                edge(t, True) * (1 - v) + edge(t, False) * v,
                -106 - 284 * t,
            )

        surface("Gusset", side, 32, 52, "textile")
        stroke([side(0, 0), side(1, 0)], "edge", 0.88)
        for i in range(56):
            v = i / 56
            a, b, c = side(0.96 if sign > 0 else 0.04, v)
            stroke(
                [(a + sign * 0.5, b, c), (a + sign * 0.5, b + 1, c - 2.7)],
                "thread",
                0.24,
            )
    surface(
        "Base", lambda u, v: (318 * (u - 0.5), -100 + 29 * v, -390.6), 4, 4, "textile"
    )
    stroke([(-159, -100, -390), (159, -100, -390)], "edge", 1.1)

    # Short folded identification tab in the outside right seam.
    def tag(u, v):
        t = 0.125 + 0.048 * v
        return (
            159 + 10 * sin(pi * u),
            edge(t, True) - 1.45 * cos(pi * u),
            -106 - 284 * t,
        )

    surface("Tab", tag, 20, 4, "tag", 0.6)
