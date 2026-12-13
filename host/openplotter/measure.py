"""Make and evaluate offline measurement records for one physical sheet."""

import argparse
import csv
import hashlib
import io
import json
from decimal import DecimalException
from itertools import combinations
from math import atan2, degrees, dist, hypot, isfinite, remainder
from pathlib import Path

TRACK = "cycle,left_mm,right_mm,stock_gsm,speed_mm_s,accel_mm_s2,left_force_N,right_force_N,diameter_mm,steps_per_mm,notes"
RING = "pass,vertex,x,y"
MARKS = "pass,ox,oy,xx,xy,yx,yy,cx,cy"
LIMIT = {"tracking": 0.20, "rings": 0.10}
CHECKS = {
    "tracking": ("full_speed", "no_visible_skew", "undamaged"),
    "rings": ("resolved_per_pass", "single_visible_line"),
}
PASSES = range(1, 11)


def vertices(full):
    # Use the same polygon vertices as calibration.nc, including the return
    # to the starting point for full trace measurements.
    from .calibration import circle

    n = len(circle(194, 160, 10)) - 1
    if n != 72:
        raise ValueError("calibration ring changed, review measurement protocol")
    return range(n + 1) if full else range(0, n, 9)


def blank(folder, name, header, prefixes):
    with (folder / name).open("x", encoding="utf8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        keys = header.split(",")
        writer.writerow(keys)
        for first in prefixes:
            writer.writerow([*first, *([""] * (len(keys) - len(first)))])


def create(folder, kind, *, full=False, reference=None, every_return=False):
    if kind != "tracking" and every_return:
        raise ValueError("only tracking accepts --every-return")
    if kind == "tracking" and (full or reference is not None):
        raise ValueError("only rings accept image references or full trace mode")
    record = {
        "kind": kind,
        "stock_gsm": None,
        "conditions": "",
        "evidence": "",
        "point_error_mm": None,
        "inspection": dict.fromkeys(CHECKS[kind]),
    }
    if kind == "rings":
        record.update(full=full, reference_mm=reference)
    else:
        record["cycle_interval"] = 1 if every_return else 20
    validate(record)
    folder.mkdir(parents=True)
    if kind == "tracking":
        blank(
            folder,
            "tracking.csv",
            TRACK,
            ((i,) for i in range(0, 201, record["cycle_interval"])),
        )
    else:
        blank(
            folder, "rings.csv", RING, ((i, j) for i in PASSES for j in vertices(full))
        )
        if reference is not None:
            blank(folder, "references.csv", MARKS, ((i,) for i in PASSES))
    (folder / "record.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf8"
    )


def positive(n):
    return type(n) in (int, float) and isfinite(n) and n > 0


def validate(record):
    if not isinstance(record, dict) or record.get("kind") not in ("tracking", "rings"):
        raise ValueError("expected tracking or rings record")
    checks = record.get("inspection")
    if (
        not isinstance(checks, dict)
        or set(checks) != set(CHECKS[record["kind"]])
        or any(
            value is not None and type(value) is not bool for value in checks.values()
        )
    ):
        raise ValueError("inspection items must each be true, false or null")
    if not all(isinstance(record.get(k), str) for k in ("conditions", "evidence")):
        raise ValueError("include conditions and evidence fields")
    for k in ("point_error_mm", "stock_gsm"):
        if k not in record or record[k] is not None and not positive(record[k]):
            raise ValueError(f"{k} must be positive or null")
    if record["kind"] == "tracking":
        interval = record.get("cycle_interval", 20)
        if type(interval) is not int or interval not in (1, 20):
            raise ValueError("cycle_interval must be 1 or 20")
    if record["kind"] == "rings":
        size = record.get("reference_mm")
        if (
            type(record.get("full")) is not bool
            or "reference_mm" not in record
            or size is not None
            and not (
                isinstance(size, list)
                and len(size) == 2
                and all(positive(n) for n in size)
            )
        ):
            raise ValueError("check full and reference_mm")


def rows(text, header):
    reader = csv.DictReader(io.StringIO(text), strict=True)
    if reader.fieldnames != header.split(","):
        raise ValueError(f"expected header {header}")
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"wrong field count at line {reader.line_num}")
        yield row


def tracking(text, stock, interval=20):
    try:
        from firmware.tracking import evaluate
    except ModuleNotFoundError as exc:
        raise ValueError(
            "run tracking analysis from the OpenPlotter checkout root"
        ) from exc

    samples = list(rows(text, TRACK))
    try:
        left, right, delta = evaluate(io.StringIO(text), interval=interval)
    except DecimalException as exc:
        raise ValueError("invalid tracking range") from exc
    if not all(isfinite(v) for v in (left, right, delta)):
        raise ValueError("tracking spread outside numeric range")
    for sample in samples:
        if sample["stock_gsm"] and float(sample["stock_gsm"]) != stock:
            raise ValueError("stock differs from record.json")
    result = {
        "returns_observed": len(samples) - 1,
        "left_spread_mm": float(left),
        "right_spread_mm": float(right),
        "left_minus_right_spread_mm": float(delta),
    }
    for side in ("left", "right"):
        values = [float(r[side + "_mm"]) for r in samples]
        if not all(isfinite(n) for n in values):
            raise ValueError("tracking coordinate outside numeric range")
        result[side + "_extreme_cycles"] = [
            int(samples[values.index(f(values))]["cycle"]) for f in (min, max)
        ]
        result[side + "_end_minus_start_mm"] = values[-1] - values[0]
        jumps = [b - a for a, b in zip(values, values[1:])]
        largest = max(jumps, key=abs)
        result[side + "_largest_step_mm"] = largest
        result[side + "_step_end_cycle"] = int(
            samples[jumps.index(largest) + 1]["cycle"]
        )
    return float(max(left, right)), result


def numbers(row, names):
    values = tuple(float(row[k]) for k in names)
    if not all(isfinite(n) for n in values):
        raise ValueError("non-finite measurement")
    return values


def registration(row, size):
    ox, oy, x1, y1, x2, y2, cx, cy = numbers(row, MARKS.split(",")[1:])
    a, b, c, d = x1 - ox, y1 - oy, x2 - ox, y2 - oy
    determinant = a * d - b * c
    if not abs(determinant) > 0.1 * hypot(a, b) * hypot(c, d):
        raise ValueError("missing or nearly parallel reference axes")

    def transform(x, y):
        u, v = x - ox, y - oy
        return (
            size[0] * (u * d - v * c) / determinant,
            size[1] * (v * a - u * b) / determinant,
        )

    residual = dist(transform(cx, cy), size)
    if not isfinite(residual):
        raise ValueError("invalid reference geometry")
    return transform, residual


def rings(text, full, references=None, size=None):
    expected = vertices(full)
    points = {i: {} for i in PASSES}
    residuals = {}
    maps = {}
    if size is not None:
        for r in rows(references, MARKS):
            i = int(r["pass"])
            if i in maps or i not in PASSES:
                raise ValueError("unexpected reference pass")
            maps[i], residuals[i] = registration(r, size)
        if len(maps) != 10:
            raise ValueError("need one reference rectangle per pass")
    for r in rows(text, RING):
        i, j = int(r["pass"]), int(r["vertex"])
        if i not in PASSES or j not in expected or j in points[i]:
            raise ValueError("unexpected or duplicate ring sample")
        xy = numbers(r, ("x", "y"))
        points[i][j] = maps[i](*xy) if maps else xy

    diameters = []
    for i, ring in points.items():
        if len(ring) != len(expected):
            raise ValueError(f"incomplete pass {i}")
        # A coarse transcription check only. Never align the individual rings.
        centre = tuple((a + b) / 2 for a, b in zip(ring[0], ring[36], strict=True))
        for j, xy in ring.items():
            angle = degrees(atan2(xy[1] - centre[1], xy[0] - centre[0]))
            if not 4 <= dist(centre, xy) <= 6 or abs(remainder(angle - j * 5, 360)) > (
                2.5 if full else 20
            ):
                raise ValueError(f"check orientation, scale or point order at {i}/{j}")
            if j < 36:
                diameters.append(dist(xy, ring[j + 36]))
    peak, i, k, j = max(
        (dist(points[i][j], points[k][j]), i, k, j)
        for i, k in combinations(PASSES, 2)
        for j in expected
    )
    result = {
        "samples_per_pass": len(expected),
        "worst_passes": [i, k],
        "worst_vertex": j,
        "worst_angle_deg": j * 5,
        "diameter_range_mm": [min(diameters), max(diameters)],
    }
    if full:
        result["max_closure_mm"] = max(dist(p[0], p[72]) for p in points.values())
    if residuals:
        worst = max(residuals, key=residuals.get)
        result.update(
            reference_residual_mm=residuals[worst], worst_reference_pass=worst
        )
    return peak, result


def analyse(folder):
    hashes = {}

    def read(name):
        data = (folder / name).read_bytes()
        hashes[name] = hashlib.sha256(data).hexdigest()
        return data.decode("utf-8-sig")

    record = json.loads(read("record.json"))
    validate(record)
    kind = record["kind"]
    checks = record["inspection"]
    bound = record["point_error_mm"]
    limit = LIMIT[kind]
    missing = []
    failures = []
    if record["stock_gsm"] not in (80, 160):
        missing.append("target stock")
    for field in ("conditions", "evidence"):
        if not record[field].strip():
            missing.append(field)
    for key, value in checks.items():
        if value is not True:
            if value is False and key in (
                "no_visible_skew",
                "undamaged",
                "single_visible_line",
            ):
                failures.append(key)
            else:
                missing.append(key)
    if kind == "tracking":
        peak, metrics = tracking(
            read("tracking.csv"), record["stock_gsm"], record.get("cycle_interval", 20)
        )
    else:
        text = read("rings.csv")
        size = record["reference_mm"]
        refs = read("references.csv") if size else None
        if checks["resolved_per_pass"] is True:
            peak, metrics = rings(text, record["full"], refs, size)
        else:
            peak, metrics = None, {}
    if bound is None:
        missing.append("point_error_mm")
    if peak is not None:
        if bound is not None and metrics.get("reference_residual_mm", 0) > bound + 1e-9:
            missing.append("independent reference check")
        elif bound is not None:
            low, high = max(0, peak - 2 * bound), peak + 2 * bound
            metrics["spread_interval_mm"] = [low, high]
            if low > limit + 1e-9:
                failures.append("spread")
            elif high > limit + 1e-9:
                missing.append("uncertainty overlaps limit")
    return {
        "run": folder.name,
        "result": "fail" if failures else "unverified" if missing else "pass",
        "failures": failures,
        "unverified": missing,
        "spread_mm": peak,
        "limit_mm": limit,
        "metrics": metrics,
        "record": record,
        "sha256": hashes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--init", choices=LIMIT)
    action.add_argument("--save", action="store_true")
    parser.add_argument(
        "--every-return", action="store_true", help="require all 201 tracking readings"
    )
    parser.add_argument("--full", action="store_true")
    parser.add_argument(
        "--reference-mm", type=float, nargs=2, metavar=("WIDTH", "HEIGHT")
    )
    args = parser.parse_args()
    try:
        if args.init:
            create(
                args.folder,
                args.init,
                full=args.full,
                reference=args.reference_mm,
                every_return=args.every_return,
            )
            return
        if args.full or args.reference_mm or args.every_return:
            raise ValueError("use --init to choose sampling and references")
        report = analyse(args.folder)
        text = json.dumps(report, allow_nan=False, indent=2)
        if args.save:
            with (args.folder / "result.json").open("x", encoding="utf8") as output:
                output.write(text + "\n")
        print(text)
    except (OSError, ValueError, OverflowError, csv.Error) as exc:
        parser.error(str(exc))
    return int(report["result"] != "pass")


if __name__ == "__main__":
    raise SystemExit(main())
