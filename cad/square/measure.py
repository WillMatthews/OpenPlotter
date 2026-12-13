"""Check rear-edge readings after removing both cabinet keys. All lengths in mm."""

import argparse
from math import atan, degrees, isfinite


def screen(left, right, error, length=210):
    if (
        not all(isfinite(x) for x in (left, right, error, length))
        or min(left, right, length) <= 0
        or error < 0
    ):
        raise ValueError("use positive distances and a nonnegative per-mark error")
    centre = (left + right) / 2
    slope = (right - left) / 240
    bound = (abs(right - left) + 2 * error) / 240
    # For a corner outside the two witness marks, interpolation becomes
    # extrapolation. The absolute weights add to 148.5 / 120.
    corner = abs(centre - 198) + 148.5 * bound
    return {
        "rear_centre_mm": centre,
        "yaw_deg": degrees(atan(slope)),
        "edge_difference_bound_mm": 297 * bound,
        "corner_error_bound_mm": corner,
        "front_ink_margin_lower_mm": length - 207 - corner,
        "rear_grip_margin_lower_mm": 3 - corner,
        "max_loading_error_within_0.2_mm": corner <= 0.2,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("left", "right", "error"):
        p.add_argument(k, type=float)
    p.add_argument(
        "--length", type=float, default=210, help="lower bound on actual sheet length"
    )
    try:
        for k, v in screen(**vars(p.parse_args())).items():
            print(k, v if isinstance(v, bool) else round(v, 4))
    except ValueError as exc:
        p.error(str(exc))
