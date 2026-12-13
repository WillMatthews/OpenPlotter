"""Hanging A4 receiver. Dimensions in mm, loads in N. Prototype sensitivity study."""

import json
from math import acos, cos, degrees, hypot, pi, radians, sin, sqrt

import basket as b
import numpy as np
from scipy.optimize import brentq, minimize_scalar

DEST = b.DEST / "fabric"
SEAM = 10
SLEEVE = 36
H = b.RIM - 4 - b.FLOOR
MOUTH = b.FRONT - b.REAR
FLOOR = b.FOLD_FRONT - b.FOLD_REAR
BACK = b.FOLD_REAR - b.REAR
TILT = b.FRONT - b.FOLD_FRONT
REAR = hypot(BACK, H)
FRONT = hypot(TILT, H)
BODY = REAR + FLOOR + FRONT
G = 9.80665


def suspension(t=0.30):
    # Arc and two tangent legs around a rigid 4 mm rod, at fabric mid-thickness.
    r = 2 + t / 2
    length = SLEEVE / 2 - SEAM

    def half(d):
        return sqrt(d * d - r * r) + r * (pi - acos(r / d))

    if half(r) > length:
        raise ValueError("sleeve too short")
    return brentq(lambda d: half(d) - length, r, 10)


def structure(pages=10, outer=110, lining=73, insert=1, allowance=1.20):
    area = (BODY * b.CLEAR + H * (MOUTH + FLOOR)) * 1e-6
    # Apply trim/seam factor to the two full shells. Separate tapes and floor.
    shell_g = (
        area * (outer + lining) * allowance
        + lining * (2 * 310 * SLEEVE + 336 * 76) * 1e-6
    )
    insert_g = 310 * 23 * insert * 0.00090
    page_g = pages * 297 * 210 * 80e-6
    mass = shell_g + insert_g + page_g
    load = mass * G / 1000
    span = b.CHEEK * 2

    def rod(d, share):
        moment = pi * d**4 / 64
        dead = G * span * pi * d * d / 4 * 7.85e-6
        carried = load * share
        sag = 5 * (carried + dead) * span**3 / (384 * 200000 * moment)
        upper = (carried + 5 * dead / 8) * span**3 / (48 * 200000 * moment)
        return {
            "self_n": dead,
            "carried_n": carried,
            "uniform_mm": sag,
            "centred_mm": upper,
        }

    # Centre point load in a 1 mm wide transverse strip over the floor. All
    # weight of a stack spread uniformly along its 297 mm bottom edge.
    strip = page_g * G / 1000 / 297 * 23**3 / (48 * 1200 * (insert**3 / 12))
    return {
        "area_m2": area,
        "shell_g": shell_g,
        "insert_g": insert_g,
        "page_g": page_g,
        "weight_n": load,
        "rod_balanced": rod(4, 0.5),
        "rod_heavy": rod(4, 0.85),
        "insert_sag_mm": strip,
    }


def sling(theta):
    # Coordinates positive out from rear rod and down from seam. Floor pivots
    # freely at both seams. Select the lower circle intersection.
    dx = MOUTH - FLOOR * cos(theta)
    dz = -FLOOR * sin(theta)
    length = hypot(dx, dz)
    along = (REAR**2 - FRONT**2 + length**2) / (2 * length)
    across = sqrt(REAR**2 - along**2)
    x = (along * dx - across * dz) / length
    z = (along * dz + across * dx) / length
    return x, z, x + FLOOR * cos(theta), z + FLOOR * sin(theta)


def equilibrium(slack=0):
    # Both diagonal distances in the two end pieces constrain shear. Cloth
    # can wrinkle in compression. Resolve one possible gravity equilibrium.
    def excess(a):
        x, z, u, w = sling(a)
        return (
            max(
                hypot(MOUTH - x, z) - hypot(MOUTH - BACK, H),
                hypot(u, w) - hypot(BACK + FLOOR, H),
            )
            - slack
        )

    if slack < 0:
        raise ValueError("negative slack")
    lo, hi = map(radians, (-60, 60))
    if slack == 0:
        lo = hi = 0
    else:
        if excess(lo) > 0:
            lo = brentq(excess, lo, 0)
        if excess(hi) > 0:
            hi = brentq(excess, 0, hi)

    def potential(a):
        _, z, _, w = sling(a)
        return -(z + w) / 2

    theta = min(
        (lo, hi, minimize_scalar(potential, bounds=(lo, hi), method="bounded").x),
        key=potential,
    )
    x, z, u, w = sling(theta)
    return {
        "angle_deg": degrees(theta),
        "rear_mm": x,
        "front_mm": u,
        "depth_mm": (z + w) / 2,
        "higher_edge_mm": H - min(z, w),
        "min_deg": degrees(lo),
        "max_deg": degrees(hi),
    }


def capture(
    bend, curl=0, tilt=0, *, hem=4, sag=0.2, intrusion=3, length=b.LENGTH - b.STOP_SHORT
):
    x, z, _ = b.drape(length, bend, curl, tilt)
    threshold = b.MID - b.RIM + sag
    # A page has to get below the sewn seam and between the inner surfaces.
    seam = threshold + suspension()
    overlap = z[-1] - seam
    if overlap < 0:
        return False, overlap, None
    heights = np.r_[threshold, seam, z[z > seam]]
    travel = b.A + np.interp(heights, z, x)
    u = np.maximum(heights - seam, 0) / H
    allowed = (
        min(np.min(travel - b.REAR - u * BACK), np.min(b.FRONT - u * TILT - travel))
        - hem
    )
    return bool(allowed >= intrusion), float(overlap), float(allowed)


def report():
    result = {
        "body_mm": BODY,
        "rear_mm": REAR,
        "front_mm": FRONT,
        "hem_drop_mm": suspension(),
        "empty": structure(0),
        "full": structure(),
        "heavy": structure(10, 220, 90),
        "floor": {s: equilibrium(s) for s in [0, 0.25, 0.5, 1, 2, 4, 8, 40]},
    }
    sag = result["heavy"]["rod_heavy"]["centred_mm"]
    result["entry"] = {}
    for key, thickness, e in [
        ("thin", 0.09, 1800),
        ("long_grain", 0.103, 1800),
        ("short_grain", 0.103, 4600),
    ]:
        bend = e * b.WIDTH * thickness**3 / 12
        values = [
            capture(bend, c, t, sag=sag)
            for c in (-0.002, 0, 0.002)
            for t in (-0.09, 0, 0.09)
        ]
        result["entry"][key] = {
            "passes": sum(v[0] for v in values),
            "min_depth_mm": float(min(v[1] for v in values)),
            "min_inward_budget_mm": min(
                (v[2] for v in values if v[2] is not None), default=None
            ),
            "nominal": values[4],
        }
    result["floor_gauge"] = {error: b.clearance(210, error) for error in (0, 5, 10, 15)}
    return result


if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    output = json.dumps(report(), indent=2, allow_nan=False)
    (DEST / "load.json").write_text(output + "\n")
    print(output)
