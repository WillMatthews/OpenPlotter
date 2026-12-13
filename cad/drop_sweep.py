"""Certify nominal tray swing against rigid obstacles between sampled poses."""

from functools import lru_cache
from math import hypot, radians

from rig import block
from sweep import prove, solids
from tray import AXIS_X, AXIS_Z, FLOOR_Z, INNER, tray


def sweep():
    # Bilateral symmetry about X=0. Hinge is concentric with the through bore.
    complete = solids(tray())
    moving = {s: complete["tray_" + s + "R"] for s in ("wing", "pin", "idler")}
    obstacles = {s: complete["tray_" + s + "R"] for s in ("floor", "shoe", "drive")}
    obstacles["shaft"] = complete["exit_shaft"]
    obstacles["stack"] = block(0, -170, FLOOR_Z + 0.5, 297, 210, 1).val()
    count = 0
    for name, shape in moving.items():
        box = shape.BoundingBox()
        radius = max(
            hypot(x - AXIS_X, z - AXIS_Z)
            for x in (box.xmin, box.xmax)
            for z in (box.zmin, box.zmax)
        )
        # No point can approach the opposite half. All Y coordinates are
        # invariant and outboard of the cabinet front, under the upper guard.
        if radius >= AXIS_X or box.ymax >= -40 or box.zmax >= 59:
            raise ValueError(name)

        @lru_cache(maxsize=1024)
        def transform(angle, shape=shape):
            return shape.rotate((AXIS_X, 0, AXIS_Z), (AXIS_X, 1, AXIS_Z), -angle)

        for fixed, obstacle in obstacles.items():
            count += prove(
                transform, obstacle, radians(radius), 0, 90, f"{name}/{fixed}"
            )
    span = 2 * moving["wing"].BoundingBox().xmin
    if abs(span - 2 * INNER) > 0.001:
        raise ValueError("wing span")
    return {"intervals": count, "span_mm": round(span, 3), "stack_mm": 1.0}


if __name__ == "__main__":
    print(sweep())
