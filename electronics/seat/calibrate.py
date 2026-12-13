"""Screen three stationary USB CSV captures from the standalone scale."""

import argparse
import csv
import statistics
from pathlib import Path


def window(path):
    values = []
    previous = None
    with path.open(encoding="ascii", newline="") as file:
        for row in csv.reader(file):
            if len(row) != 8 or row[-1] != "-":
                raise ValueError(f"{path}: malformed record or fault")
            stamp, seq, raw, beams, fresh, phase, lost = map(int, row[:7])
            if not (
                stamp >= 500000
                and seq > 0
                and -8388608 < raw < 8388607
                and not beams
                and fresh == 1
                and phase == 0
                and not lost
            ):
                raise ValueError(f"{path}: use stationary, clean baseline records")
            if previous and (
                seq != previous[1] + 1 or not 9000 <= stamp - previous[0] <= 18000
            ):
                raise ValueError(f"{path}: duplicate, late or missing reading")
            previous = stamp, seq
            values.append(raw)
    if len(values) < 80 or max(values) == min(values):
        raise ValueError(f"{path}: insufficient or frozen data")
    return values


def calibrate(before, loaded, after, mass):
    if not 10 <= mass <= 100:
        raise ValueError("Use a 10–100 g reference after checking remaining capacity")
    a, b, c = map(window, (before, loaded, after))
    m1, m2, m3 = map(statistics.fmean, (a, b, c))
    gain = round((m2 - (m1 + m3) / 2) / mass)
    if not 1000 <= abs(gain) <= 2400:
        raise ValueError("Check reference mass, connections, cell and gain")
    if abs(m1 - m3) > 0.25 * abs(gain) or any(
        max(x) - min(x) > 0.5 * abs(gain) for x in (a, b, c)
    ):
        raise ValueError("Check hysteresis, creep, temperature and noise")
    return gain


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mass_g", type=float)
    for name in ("before", "loaded", "after"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    try:
        result = calibrate(args.before, args.loaded, args.after, args.mass_g)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    print(f"-DCOUNTS_PER_G={result}")
