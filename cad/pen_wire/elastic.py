"""Check flexible centreline samples against the fitted terminal hardware."""

import numpy as np
import wire as w
from pen_elastica import Loop, solve
from shapely.geometry import LineString, box


def strips(parts, moving):
    # Clip to the working plane, allowing a further 0.5 mm each side.
    slab = w.box(-207, 207, -32.1, -25.9, 100.9, 177).val()
    for name, p in parts.items():
        if name in ("railL", "railR"):
            continue
        for s in p.val().intersect(slab).Solids():
            b = s.BoundingBox()
            yield name, moving, b


def audit():
    solids = list(strips(w.moving(), True)) + list(strips(w.fixed(), False))
    errors = []
    margin = 1000
    for x in np.linspace(-132, 130, 27):
        sh = solve(Loop(), x / 1000)
        path = LineString(np.column_stack((1000 * sh.x, 102 + 1000 * sh.z)))
        footprint = path.buffer(1, cap_style=2)
        if footprint.bounds[0] < -161 or footprint.bounds[3] > 177:
            errors.append(("range", x))
        for name, moving, b in solids:
            dx = x if moving else 0
            item = box(b.xmin + dx, b.zmin, b.xmax + dx, b.zmax)
            area = footprint.intersection(item).area
            if area > 1e-5:
                errors.append((name, x, area))
            if name not in ("land", "cap", "support", "screw_0", "screw_1"):
                margin = min(margin, item.distance(footprint))
    if errors:
        raise ValueError(errors)
    print(
        f"27 elastic shapes, {len(solids)} projected bounds. Minimum outside clamps {margin:.3f} mm."
    )
    return margin


if __name__ == "__main__":
    audit()
