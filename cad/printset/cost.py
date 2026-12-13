"""Read the trial slices and compare filament and machine time against a sheet quote."""

import argparse
import csv
from math import isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(kind):
    with (HERE / (kind + ".csv")).open() as f:
        counts = {}
        for row in csv.DictReader(f):
            key = row["bed"]
            counts[key] = counts.get(key, 0) + 1
    with (
        HERE / ("usage-cut.csv" if kind.endswith("-cut") else "usage.csv")
    ).open() as f:
        rows = [r for r in csv.DictReader(f) if r["bed"].startswith(kind + "-")]
    if len(rows) != len(counts) or {r["bed"]: int(r["parts"]) for r in rows} != counts:
        raise ValueError("slice inventory mismatch")
    for r in rows:
        values = [float(r[k]) for k in ("grams", "seconds", "edge_mm")]
        if any(not isfinite(v) or v <= 0 for v in values) or values[-1] < 0.5:
            raise ValueError(r)
    hours = sum(int(r["seconds"]) for r in rows) / 3600
    mass = sum(round(100 * float(r["grams"])) for r in rows) / 100
    return hours, mass


def estimate(kg, rate, watt, quote):
    if not all(isfinite(v) and v >= 0 for v in (kg, rate, watt, quote)):
        raise ValueError("use non-negative finite costs")
    for label in ("hand", "pocket"):
        values = []
        for name in (label, label + "-cut"):
            hours, grams = read(name)
            plastic = grams * kg / 1000
            energy = hours * rate * watt / 1000
            values.append(plastic + energy)
            print(
                f"{name:12} {grams:7.2f} g   {hours:6.2f} h   £{plastic:.2f} filament   £{energy:.2f} electricity"
            )
        limit = values[0] - values[1]
        print(
            f"Break-even panel quote £{limit:.2f}. With panels at £{quote:.2f}, change is £{quote - limit:+.2f}."
        )
        print()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kg", type=float, default=20, help="£ per kilogram of filament")
    p.add_argument("--rate", type=float, default=0, help="£ per kWh")
    p.add_argument(
        "--watt", type=float, default=0, help="measured average printer power in W"
    )
    p.add_argument(
        "--quote",
        type=float,
        required=True,
        help="complete panel cost including delivery (£)",
    )
    a = p.parse_args()
    estimate(a.kg, a.rate, a.watt, a.quote)
