"""Bench only. Evaluate one pair of measured cam sweeps, no control output."""

import argparse
import csv
import math
from pathlib import Path

FIELDS = ("elapsed_ms", "left_deg", "left_closed", "right_deg", "right_closed")


def angle(dy, dz):
    """Toe centre minus pivot centre in rectified machine Y,Z millimetres."""
    if not 21 <= math.hypot(dy, dz) <= 21.4:
        raise ValueError("check scale or toe centre")
    return 44 - math.degrees(math.atan2(-dy, dz))


def read(source):
    rows = csv.reader(source)
    if tuple(next(rows, ())) != FIELDS:
        raise ValueError("CSV header")
    for n, row in enumerate(rows, start=2):
        if len(row) != len(FIELDS) or any(row[i] not in ("0", "1") for i in (2, 4)):
            raise ValueError(f"line {n} needs two raw closed flags")
        t, l, cl, r, cr = map(float, row)
        if not all(math.isfinite(v) for v in (t, l, r)):
            raise ValueError(f"nonfinite reading on line {n}")
        yield (t, l, bool(cl), r, bool(cr))


def check(records, uncertainty=0.1):
    if not 0 < uncertainty <= 0.25:
        raise ValueError("angle uncertainty")
    rows = list(records)
    if not rows:
        raise ValueError("no sweep")
    previous = -1
    for row in rows:
        stamp = row[0]
        if stamp < 0 or stamp <= previous or previous >= 0 and stamp - previous > 50:
            raise ValueError("missing or reversed time")
        previous = stamp
    result = {}
    for name, k in [("left", 1), ("right", 3)]:
        a = [r[k] for r in rows]
        c = [r[k + 1] for r in rows]
        if min(a) < -0.5 or max(a) > 30.5 or a[0] > 0.5 or a[-1] > 0.5 or c[0] or c[-1]:
            raise ValueError(name + " stroke endpoints")
        peak = a.index(max(a))
        if max(a) < 29.5 or not c[peak]:
            raise ValueError(name + " short stroke or open switch")
        transitions = []
        for i in range(1, len(a)):
            diff = a[i] - a[i - 1]
            if (diff if i <= peak else -diff) < -2 * uncertainty:
                raise ValueError(name + " reversal")
            if abs(diff) > 0.5:
                raise ValueError(name + " skipped angle")
            if c[i] != c[i - 1]:
                low, high = sorted(a[i - 1 : i + 1])
                transitions.append((low - uncertainty, high + uncertainty))
        if len(transitions) != 2:
            raise ValueError(name + " bounce, stuck or missing")
        make, release = transitions
        if not 28.1 <= make[0] <= make[1] <= 28.9:
            raise ValueError(name + " adjust closing point")
        if not 26.5 <= release[0] <= release[1] <= 28.9 or release[0] > make[1]:
            raise ValueError(name + " release outside band")
        result[name] = (make, release)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--uncertainty", type=float, required=True)
    args = parser.parse_args()
    try:
        with args.file.open(newline="") as source:
            for side, (on, off) in check(read(source), args.uncertainty).items():
                print(
                    f"{side}  make {on[0]:.3f}..{on[1]:.3f}°, release {off[0]:.3f}..{off[1]:.3f}°"
                )
    except (ValueError, OSError) as e:
        parser.error(str(e))
