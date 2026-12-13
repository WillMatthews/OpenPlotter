"""Bound sensor trip points using an independent reference and maximum feed speed."""

import argparse
import csv
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from pathlib import Path

from firmware.transport_control import SKEW_WINDOW, EdgeBounds

FIELDS = ("trial", "left_mm", "right_mm", "uncertainty_mm", "speed_mm_s")


def value(field):
    try:
        number = Decimal(field)
        if number.is_finite() and abs(number) <= 1000:
            return number
    except ArithmeticError:
        pass
    raise ValueError("invalid reading")


def load(path, speed):
    seen = set()
    values = [[], []]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        if tuple(next(reader, ())) != FIELDS:
            raise ValueError("expected " + ",".join(FIELDS))
        for row in reader:
            if len(row) != len(FIELDS) or not row[0].strip() or row[0].strip() in seen:
                raise ValueError(f"missing or repeated trial at line {reader.line_num}")
            seen.add(row[0].strip())
            left, right, error, actual = map(value, row[1:])
            if not error > 0 or not 0 < actual <= speed:
                raise ValueError(
                    f"invalid uncertainty or speed at line {reader.line_num}"
                )
            for side, x in zip(values, (left, right), strict=True):
                side.append((x - error, x + error))
    if not seen:
        raise ValueError("no observations")

    def envelope(side):
        return int(
            (1000 * min(a for a, _ in side)).to_integral_value(ROUND_FLOOR)
        ), int((1000 * max(b for _, b in side)).to_integral_value(ROUND_CEILING))

    return EdgeBounds(*map(envelope, values), max_mm_s=speed), len(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument(
        "--speed-ceiling",
        type=int,
        required=True,
        help="independently verified upper speed in mm/s",
    )
    args = parser.parse_args()
    try:
        bounds, n = load(args.path, args.speed_ceiling)
    except (OSError, ValueError, csv.Error) as e:
        parser.error(str(e))
    print(f"{n} paired readings, inclusive envelopes in um")
    print(f"EdgeBounds({bounds.left}, {bounds.right}, max_mm_s={bounds.speed})")
    for dt in range(-SKEW_WINDOW, SKEW_WINDOW + 1):
        status = "within screen" if bounds.accepts(dt) else "hold"
        print(f"{dt:+3d} ms   {bounds.skew_um(dt)!s:>16} um   {status}")
    print(
        "Optical screen only. Verify final stop, page alignment, sample coverage and physical uncertainty separately."
    )
    if not bounds.accepts(0):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
