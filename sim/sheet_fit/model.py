"""Project both 8 mm tread lines and the pen footprint into a fed rectangle."""

from dataclasses import astuple, dataclass
from math import atan, cos, isfinite, sin

import numpy as np

from sim import mechanics as m


@dataclass(frozen=True)
class Load:
    width: float = 297
    length: float = 210
    offset: float = 0  # sheet centre X at the nip before motion
    left: float = 198  # rear-edge Y at X=-120
    right: float = 198  # rear-edge Y at X=+120
    pen_radius: float = 0.25
    tread_width: float = 8
    patch_depth: float = 0  # full Y length of assumed rectangular contact

    def __post_init__(self):
        if (
            not all(map(isfinite, astuple(self)))
            or min(self.width, self.length, self.left, self.right, self.tread_width)
            <= 0
            or min(self.pen_radius, self.patch_depth) < 0
        ):
            raise ValueError("finite physical dimensions required")


DEFAULT_LOAD = Load()


def margins(pose, load):
    tip, pen_y, cx, cy, turn, *_ = pose
    phi = atan((load.right - load.left) / 240)
    c, s = cos(phi), sin(phi)
    rear = (load.left + load.right) * c / 2
    # Coordinates relative to the sheet midline and initial world origin in Y.
    x = (cx - load.offset) * c + cy * s
    y = cy * c - cx * s
    a, b = np.cos(turn - phi), np.sin(turn - phi)
    result = {}
    for side, dx in (("left", -m.TRACK / 2), ("right", m.TRACK / 2)):
        # Project all four corners via support distances, including tread yaw.
        half_x = (abs(a) * load.tread_width + abs(b) * load.patch_depth) / 2
        half_y = (abs(b) * load.tread_width + abs(a) * load.patch_depth) / 2
        result[side + "_side"] = load.width / 2 - abs(x + dx * a) - half_x
        result[side + "_rear"] = rear - (y + dx * b) - half_y
        result[side + "_front"] = load.length - rear + y + dx * b - half_y
    px = x + tip * a - pen_y * b
    py = y + tip * b + pen_y * a
    result["ink_side"] = load.width / 2 - abs(px) - load.pen_radius
    result["ink_front"] = load.length - rear + py - load.pen_radius
    result["ink_rear"] = rear - py - load.pen_radius
    return result


def inspect(samples, cfg, down, load=DEFAULT_LOAD):
    """Signed geometric clearances at sampled instants, independent of traction."""
    t, x, y = samples[:3]
    if (
        t.size == 0
        or down.shape != t.shape
        or down.dtype != np.bool_
        or not np.isfinite(samples).all()
    ):
        raise ValueError("need finite samples and one contact flag per instant")
    values = margins(m.pose(x, y, cfg), load)
    result = {}
    first = None
    for key, v in values.items():
        if key.startswith("ink"):
            if not down.any():
                continue
            v = np.where(down, v, np.inf)
        i = int(np.argmin(v))
        result[key] = {"mm": float(v[i]), "time_s": float(t[i]), "feed_mm": float(y[i])}
        bad = np.flatnonzero(v <= 0)
        if bad.size and (first is None or bad[0] < first[0]):
            first = (bad[0], key)
    return {
        "clear": first is None,
        "first_touch": None
        if first is None
        else {
            "edge": first[1],
            "time_s": float(t[first[0]]),
            "feed_mm": float(y[first[0]]),
        },
        "minima": result,
    }
