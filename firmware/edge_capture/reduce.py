"""Reduce one continuous bench run to conservative paired calibration readings."""

import argparse
import csv
import json
from pathlib import Path


def strict(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError("repeated JSON key")
    return d


def trial(data, sequence, minimum, maximum, error):
    """Integer speed bounds in mm/s. Independent spatial uncertainty in µm."""
    if (
        not all(type(v) is int for v in (minimum, maximum, error))
        or not 0 <= minimum <= maximum
        or not 1 <= maximum <= 1000
        or error <= 0
    ):
        raise ValueError(
            "require ordered nonnegative speeds, positive ceiling and reference uncertainty"
        )
    if not isinstance(data, dict) or data.get("format") != "edges1":
        raise ValueError("expected edges1 record")
    fields = ("trial", "samples", "end_us", "max_gap_us", "fault")
    if any(type(data.get(k)) is not int for k in fields):
        raise ValueError("invalid header")
    if data["trial"] != sequence or data["fault"]:
        raise ValueError(f"missing, repeated or faulted observation {sequence}")
    count, end, gap = (data[k] for k in fields[1:4])
    if not (
        20 <= gap <= 50
        and 3000000 <= end <= 3000050
        and (count - 1) * 20 <= end <= count * gap
    ):
        raise ValueError("unbounded sampling interval")
    windows = data.get("intervals_us")
    if not isinstance(windows, list) or len(windows) != 4:
        raise ValueError("need two detector and two reference windows")
    for pair in windows:
        if not (
            isinstance(pair, list)
            and len(pair) == 2
            and all(type(v) is int for v in pair)
            and 20000 <= pair[0] < pair[1] <= 2980000
            and pair[1] - pair[0] <= gap
        ):
            raise ValueError("invalid observation window")
    midpoint = []
    bound = 0
    for sensor, ref in zip(windows[:2], windows[2:], strict=True):
        delays = (sensor[0] - ref[1], sensor[1] - ref[0])
        # mm/s times µs gives nanometres. Round both ends out to µm.
        nm = [dt * v for dt in delays for v in (minimum, maximum)]
        low = min(nm) // 1000 - error
        high = -(-max(nm) // 1000) + error
        centre = (low + high) // 2
        midpoint.append(centre)
        bound = max(bound, high - centre)
    return [sequence, *(f"{v / 1000:.3f}" for v in (*midpoint, bound)), maximum]


def readings(lines, expected, minimum, maximum, error):
    rows = [
        trial(json.loads(line, object_pairs_hook=strict), i, minimum, maximum, error)
        for i, line in enumerate(lines, 1)
    ]
    if not rows or len(rows) != expected:
        raise ValueError("trial count does not match planned run")
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("capture", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--trials", type=int, required=True)
    p.add_argument("--min-speed", type=int, default=0)
    p.add_argument("--max-speed", type=int, required=True)
    p.add_argument("--error-um", type=int, required=True)
    a = p.parse_args()
    try:
        with a.capture.open() as f:
            rows = readings(f, a.trials, a.min_speed, a.max_speed, a.error_um)
        with a.output.open("x", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(
                ["trial", "left_mm", "right_mm", "uncertainty_mm", "speed_mm_s"]
            )
            writer.writerows(rows)
    except (ValueError, OSError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
