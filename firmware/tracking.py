"""Check a completed 200-cycle log, without inferring unobserved bench results."""

import argparse
import csv
from decimal import Decimal, InvalidOperation


def evaluate(stream):
    rows = list(csv.DictReader(stream))
    if [row.get("cycle") for row in rows] != [str(i) for i in range(0, 201, 20)]:
        raise ValueError("expected cycles 0 to 200 at intervals of 20")

    def readings(column):
        try:
            values = [Decimal(row[column]) for row in rows]
        except (InvalidOperation, KeyError, TypeError) as exc:
            raise ValueError(f"missing or invalid {column}") from exc
        if not all(v.is_finite() for v in values):
            raise ValueError(f"non-finite {column}")
        return values

    def spread(values):
        return max(values) - min(values)

    left, right = readings("left_mm"), readings("right_mm")
    delta = [a - b for a, b in zip(left, right)]
    return spread(left), spread(right), spread(delta)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=argparse.FileType("r"))
    args = parser.parse_args()
    try:
        with args.log as stream:
            left, right, skew = evaluate(stream)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Peak-to-peak mm: left {left}, right {right}, difference {skew}")
    if max(left, right) > Decimal("0.2"):
        parser.exit(1, "Tracking spread exceeds 0.2 mm\n")
    print("Within edge spread limit. Check skew, damage, stock and speed manually.")


if __name__ == "__main__":
    main()
