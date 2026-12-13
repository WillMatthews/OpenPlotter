"""Involute drive for a short 30 degree grit cam stroke. Dimensions in mm."""

from math import atan, cos, degrees, hypot, pi, radians, sin, sqrt, tan

import shapely
from shapely.affinity import rotate, translate
from shapely.geometry import Polygon

MODULE = 1.25
PRESSURE = radians(20)
LARGE, SMALL = 80, 20
SPACING = (LARGE + SMALL) * MODULE / 2
THIN = 0.12  # Reduce each gear's complete tooth thickness at pitch.


def point(r, a):
    return r * cos(a), r * sin(a)


def inv(r, base):
    t = sqrt(max(0.0, (r / base) ** 2 - 1))
    return t - atan(t)


def profile(z, thin=THIN):
    """Tooth zero faces positive Y. Sector retains the root stock inward to R31."""
    pitch = z * MODULE / 2
    base = pitch * cos(PRESSURE)
    outer = pitch + MODULE
    root = pitch - 1.25 * MODULE
    start = max(root, base)
    step = 2 * pi / z
    half = step / 4 - thin / (2 * pitch)

    def flank(r):
        return half + inv(pitch, base) - inv(r, base)

    section = z == LARGE
    first, last = (-3, 10) if section else (0, z - 1)
    coords = []

    def add(r, a):
        p = point(r, a)
        if not coords or hypot(p[0] - coords[-1][0], p[1] - coords[-1][1]) > 1e-7:
            coords.append(p)

    for tooth in range(first, last + 1):
        zero = tooth * step
        f = flank(start)
        for j in range(4):
            add(root, zero - step / 2 + j * (step / 2 - f) / 3)
        for j in range(10):
            r = start + (outer - start) * j / 9
            add(r, zero - flank(r))
        for j in range(1, 5):
            add(outer, zero + flank(outer) * (j / 2 - 1))
        for j in range(8, -1, -1):
            r = start + (outer - start) * j / 9
            add(r, zero + flank(r))
        for j in range(3):
            add(root, zero + f + j * (step / 2 - f) / 3)
    if section:
        add(root, (last + 0.5) * step)
        for i in range(last + 1, first - 1, -1):
            add(30.5, (i - 0.5) * step)
    if not Polygon(coords).is_valid:
        raise ValueError("invalid tooth profile")
    return coords


def pinion_angle(cam):
    return 180 + 180 / SMALL + cam * LARGE / SMALL


def screen(dx=0, dy=0, thin=THIN, step=0.1):
    sector = Polygon(profile(LARGE, thin))
    pinion = Polygon(profile(SMALL, thin))
    low = (float("inf"), None)
    high = 0
    for i in range(round(30 / step) + 1):
        a = step * i
        p = rotate(sector, -a, origin=(0, 0))
        q = translate(rotate(pinion, pinion_angle(a), origin=(0, 0)), SPACING + dx, dy)
        if p.intersects(q):
            return {"interference": True, "angle": a, "area": p.intersection(q).area}
        distance = shapely.distance(p, q)
        low = min(low, (float(distance), a))
        high = max(high, float(distance))
    return {"interference": False, "min_gap": low[0], "at": low[1], "max_gap": high}


def calculations():
    radii = [z * MODULE / 2 for z in (LARGE, SMALL)]
    length = sum(
        sqrt((r + MODULE) ** 2 - (r * cos(PRESSURE)) ** 2) for r in radii
    ) - SPACING * sin(PRESSURE)
    return {
        "contact_ratio": length / (pi * MODULE * cos(PRESSURE)),
        "backlash_deg": degrees(2 * THIN / radii[0]),
        "plus_020_deg": degrees((2 * THIN + 2 * 0.2 * tan(PRESSURE)) / radii[0]),
    }


if __name__ == "__main__":
    print(calculations())
    for x in (-0.4, -0.2, 0, 0.2):
        print(x, screen(x))
