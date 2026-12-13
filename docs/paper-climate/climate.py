"""Offline paper-strain and travel diagnostics. Every coordinate is in mm."""

import argparse
import csv
import json
from math import exp, isfinite
from pathlib import Path

BETA = {"MD": 0.052, "CD": 0.25}
LIMIT = 0.20
FIELDS = ["run", "station", "left_mm", "right_mm", "rh_pct", "temp_c"]


def moisture(rh):
    """van der Sman et al., eq. 8. Enter percent RH, not a fraction."""
    if not 25 <= rh <= 85:
        raise ValueError("Use 25–85 percent RH within the fitted cycle")
    return 0.022776 * exp(0.0159 * rh)


def strain(start, end, axis):
    """Reversible term only. Fractional length change relative to the start."""
    return BETA[axis] * (moisture(end) - moisture(start))


def screen(start=50, end=55, grain="long"):
    if grain not in ("long", "short"):
        raise ValueError("choose long or short grain")
    x, y = ("MD", "CD") if grain == "long" else ("CD", "MD")
    ex, ey = strain(start, end, x), strain(start, end, y)
    return {
        "rh_pct": [start, end],
        "grain": grain,
        "x_axis": x,
        "y_axis": y,
        "free_mm": {
            "frame_x_change": 250 * ex,
            "frame_y_change": 180 * ey,
            "grid_x_span": 268 * (1 + ex),
            "grid_y_span": 150 * (1 + ey),
            "witness_spacing_change": 270 * ex,
            "reference_strip_change": 48 * ey,
        },
        "witness_if_fixed_at_nip_mm": -144 * ey,
        "travel_change_if_strain_occurs_mm": {
            "before_motion_at_153": -153 * ey,
            "uniformly_while_moving": -63 * ey,
            "after_motion_at_minus27": 27 * ey,
        },
        "new_frame_stale_grid_mm": {"x": 250 / (1 + ex), "y": 180 / (1 + ey)},
    }


def restore(length, prior, now, length_bound, span_bound):
    """Estimate the earlier free-sheet length under a uniform affine change."""
    if not all(map(isfinite, [length, prior, now, length_bound, span_bound])) or not (
        length > length_bound >= 0 and min(prior, now) > span_bound >= 0
    ):
        raise ValueError("use positive measured lengths and smaller nonnegative bounds")
    return {
        "estimate_mm": length * prior / now,
        "low_mm": (length - length_bound) * (prior - span_bound) / (now + span_bound),
        "high_mm": (length + length_bound) * (prior + span_bound) / (now - span_bound),
    }


def split(near, far):
    """Return-only two-row diagnostic. Both changes positive towards operator."""
    if not all(map(isfinite, [near, far])):
        raise ValueError("missing movement")
    e = (near - far) / 100
    return {"strain": e, "intercept_mm": near + 44 * e}


def compare(error, bound):
    if bound is None:
        return "unverified"
    if not isfinite(bound) or bound <= 0:
        raise ValueError("point error must be positive")
    # Avoid classifications that depend on subtracting two near-180 floats.
    if abs(error) + 2 * bound <= LIMIT + 1e-10:
        return "within"
    if abs(error) - 2 * bound > LIMIT + 1e-10:
        return "outside"
    return "unresolved"


def travel(path, bound=None):
    with Path(path).open(newline="", encoding="utf-8-sig") as f:
        data = csv.DictReader(f)
        if data.fieldnames != FIELDS:
            raise ValueError("expected " + ",".join(FIELDS))
        rows = list(data)
    if not rows or len(rows) % 3:
        raise ValueError("need start, out and back for each run")
    result = {}
    for i in range(0, len(rows), 3):
        group = rows[i : i + 3]
        run = group[0]["run"].strip()
        if not run or run in result:
            raise ValueError("missing or duplicate run")
        points = []
        for row, step in zip(group, ("start", "out", "back"), strict=True):
            if (
                None in row
                or None in row.values()
                or row["run"] != run
                or row["station"] != step
            ):
                raise ValueError("unexpected run, station or field count")
            p = [float(row[k]) for k in FIELDS[2:]]
            if not all(map(isfinite, p)) or not 0 <= p[2] <= 100:
                raise ValueError("invalid observation")
            points.append(p)
        obs = {"rh_pct": [p[2] for p in points], "temp_c": [p[3] for p in points]}
        for j, side in enumerate(("left", "right")):
            a, b, c = (p[j] for p in points)
            if not (b > a and b > c):
                raise ValueError("use absolute coordinates increasing towards operator")
            values = {
                "out_error": b - a - 180,
                "back_error": b - c - 180,
                "closure": c - a,
            }
            obs[side] = {
                k: {"mm": round(v, 8), "comparison": compare(v, bound)}
                for k, v in values.items()
            }
        result[run] = obs
    return {"point_bound_mm": bound, "runs": result}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    s = sub.add_parser("screen")
    s.add_argument("start", type=float)
    s.add_argument("end", type=float)
    s.add_argument("grain", choices=["long", "short"])
    s = sub.add_parser("travel")
    s.add_argument("file")
    s.add_argument("--point-bound", type=float)
    s = sub.add_parser("restore")
    for n in ("length", "prior", "now", "length_bound", "span_bound"):
        s.add_argument(n, type=float)
    s = sub.add_parser("split")
    for n in ("near", "far"):
        s.add_argument(n, type=float)
    args = vars(p.parse_args())
    mode = args.pop("mode")
    try:
        if mode == "travel":
            result = travel(args["file"], args["point_bound"])
        else:
            result = {"screen": screen, "restore": restore, "split": split}[mode](
                **args
            )
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, OSError, csv.Error) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
