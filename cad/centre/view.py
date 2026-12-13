"""Orthographic assembly detail from STEP. Uses only CadQuery, Pillow and NumPy."""

import cadquery as cq
import numpy as np
from centre.model import HERE
from PIL import Image


def unit(v):
    return np.asarray(v) / np.linalg.norm(v)


def render():
    shapes = cq.importers.importStep(str(HERE / "entry.step")).solids().vals()
    swatches = [
        "294958",
        "98a9ab",
        "fffdf4",
        "2dac9a",
        "dc9141",
        "dc9141",
        "ffad30",
        "ffad30",
    ]
    depth = unit((0.38, -1, 0.62))
    xaxis = unit(np.cross([0, 0, 1], depth))
    down = np.cross(xaxis, depth)
    rotation = np.stack([xaxis, down, depth]).T
    width, height = 2600, 1170
    rgb = np.empty((height, width, 3), dtype=np.uint8)
    rgb[:] = (247, 246, 240)
    z = np.full((height, width), -np.inf)
    light = unit((-0.45, -0.72, 0.87))
    for s, hue in zip(shapes, swatches, strict=True):
        base = np.array(list(bytes.fromhex(hue)))
        vertices, faces = s.tessellate(0.04, 0.15)
        points = np.array([v.toTuple() for v in vertices])
        q = (points - [0, -32, 51]) @ rotation * 5.7 + [width / 2, height * 0.45, 0]
        for face in faces:
            a, b, c = points[list(face)]
            normal = unit(np.cross(b - a, c - a))
            if normal @ depth <= 0:
                continue
            level = 0.64 + 0.47 * max(normal @ light, 0)
            colour = np.clip(base * level, 0, 255)
            triangle = q[list(face)]
            l, t = np.maximum(np.floor(triangle[:, :2].min(0)).astype(int), 0)
            r, d = np.minimum(
                np.ceil(triangle[:, :2].max(0)).astype(int) + 1, [width, height]
            )
            if r <= l or d <= t:
                continue
            y, x = np.ogrid[t:d, l:r]
            a, b, c = triangle
            u, v = b - a, c - a
            den = u[0] * v[1] - u[1] * v[0]
            if abs(den) < 1e-8:
                continue
            f = ((x - a[0]) * v[1] - (y - a[1]) * v[0]) / den
            g = ((y - a[1]) * u[0] - (x - a[0]) * u[1]) / den
            elev = a[2] + u[2] * f + v[2] * g
            sub = z[t:d, l:r]
            mask = (f >= -1e-7) & (g >= -1e-7) & (f + g <= 1.0000001) & (elev > sub)
            sub[mask] = elev[mask]
            rgb[t:d, l:r][mask] = colour
    Image.fromarray(rgb).resize((1300, 585), Image.Resampling.LANCZOS).save(
        HERE / "entry.png"
    )


if __name__ == "__main__":
    render()
