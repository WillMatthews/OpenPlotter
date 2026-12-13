"""Two-edge return models and evidence plots, in mm. No motion or physical pass claims."""

from __future__ import annotations
from argparse import ArgumentParser
import csv
from html import escape
from io import StringIO
import json
from pathlib import Path

import numpy as np
from firmware.tracking import evaluate

L, R, MEAN, DIFF = "#137f86", "#cc4c21", "#425765", "#8b5685"


def returns(retained=1.0, bias=(0.0018, 0.0018), kicks=None):
    """Retain part of each prior registration error and add the new errors."""
    if not 0 <= retained <= 1:
        raise ValueError("retained fraction must be in [0,1]")
    events = np.zeros((201, 2)) if kicks is None else np.asarray(kicks, dtype=float)
    if events.shape != (201, 2) or events[0].any() or not np.isfinite(events).all():
        raise ValueError("need two finite innovations per cycle starting at zero")
    out = np.zeros_like(events)
    for i in range(1, len(out)):
        out[i] = retained * out[i - 1] + bias + events[i]
    if not np.isfinite(out).all():
        raise ValueError("invalid residual")
    return out


def examples():
    jump = np.zeros((201, 2))
    jump[43, 0] = 0.32
    jump[47, 0] = -0.32
    return [
        ("Cumulative bias", returns()),
        ("Partial re-engagement", returns(0.98)),
        ("Short left slip", returns(1, (0, 0), jump)),
        ("Opposed errors", returns(1, (-0.0008, 0.0008))),
    ]


def trials(seed=913, runs=10000):
    """Same random disturbances in each candidate. Illustrative, not probabilities of a build."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, 0.003, (runs, 200, 2))
    disturbance = rng.normal(0, 0.002, (runs, 200, 1))
    noise += disturbance
    readings = rng.uniform(-0.01, 0.01, (runs, 201, 2))
    jump = np.zeros((runs, 200, 2))
    i = rng.integers(0, 196, runs)
    jump[np.arange(runs), i, 0] = 0.32
    jump[np.arange(runs), i + 4, 0] = -0.32
    results = {}
    for name, rho, step in [
        ("free", 1, False),
        ("return", 0.98, False),
        ("slip", 1, True),
    ]:
        offsets = np.zeros_like(readings)
        for k in range(200):
            offsets[:, k + 1] = rho * offsets[:, k] + 0.0005 + noise[:, k]
            if step:
                offsets[:, k + 1] += jump[:, k]
        true = np.ptp(offsets, axis=1).max(axis=1)
        obs = offsets + readings
        result = {
            "traces": runs,
            "true_over": int(np.sum(true > 0.2)),
            "spread_mm_percentiles_05_50_95": np.round(
                np.percentile(true, [5, 50, 95]), 5
            ).tolist(),
        }
        for n in (1, 20):
            measured = np.ptp(obs[:, ::n], axis=1).max(axis=1)
            within = measured + 0.02 <= 0.2
            over = measured - 0.02 > 0.2
            result[str(n)] = {
                "within_on_sample": int(within.sum()),
                "over_on_sample": int(over.sum()),
                "unresolved": int((~(within | over)).sum()),
                "misses": int(np.sum(within & (true > 0.2))),
            }
        results[name] = result
    return results


def load(path):
    text = path.read_text(encoding="utf8")
    rows = list(csv.DictReader(StringIO(text)))
    evaluate(StringIO(text), interval=1 if len(rows) == 201 else 20)
    a = np.asarray([[float(r[k]) for k in ("left_mm", "right_mm")] for r in rows])
    if not np.isfinite(a).all() or np.abs(a).max() > 1000:
        raise ValueError("check coordinate units")
    return a - a[0]


def summary(data, span):
    if not 0 < span <= 297:
        raise ValueError("supply the measured horizontal separation in mm")
    cycles = np.linspace(0, 200, len(data))
    delta = data[:, 1] - data[:, 0]
    avg = data.mean(axis=1)
    out = {
        "samples": len(data),
        "mark_spacing_mm": span,
        "yaw_range_deg": float(np.ptp(np.degrees(np.arctan2(delta, span)))),
    }
    for name, col in zip(
        ("left", "right", "mean", "right_minus_left"), (*data.T, avg, delta)
    ):
        steps = np.diff(col)
        k = int(np.argmax(abs(steps)))
        out[name] = {
            "spread_mm": float(np.ptp(col)),
            "net_change_mm": float(col[-1] - col[0]),
            "largest_step_mm": float(steps[k]),
            "step_end_cycle": int(cycles[k + 1]),
            "slope_um_per_cycle": float(np.polyfit(cycles, col, 1)[0] * 1000),
        }
    return out


def plot(series, measured=False):
    """All rows share a scale. Hollow dots are the legacy sampled returns."""
    rows = len(series)
    h = 205 + rows * 213
    content = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{h}" viewBox="0 0 1080 {h}"><rect width="100%" height="100%" fill="#f6f4ed"/><g font-family="DejaVu Sans, sans-serif">'
    ]

    def label(x, y, s, sz=15, color="#17313b", bold=False, anchor="start"):
        content.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{sz}" fill="{color}" font-weight="{700 if bold else 400}">{escape(s)}</text>'
        )

    label(
        39,
        39,
        "OPENPLOTTER     /     "
        + ("OBSERVATIONS" if measured else "SIMULATED RETURNS"),
        15,
        bold=True,
    )
    label(39, 81, "How much does each mark move?", 28, bold=True)
    for i, (title, color) in enumerate(
        [("Left", L), ("Right", R), ("Mean", MEAN), ("Right − left", DIFF)]
    ):
        x = 605 + 96 * i
        content.append(f'<path stroke="{color}" stroke-width="4" d="M{x} 74h20"/>')
        label(x + 27, 79, title, 14)
    label(
        39,
        117,
        "Change from initial reading in mm. Rings mark every 20th return. The range is the largest reading minus the smallest.",
        15,
    )

    def traces(data):
        return (*data.T, data.mean(axis=1), data[:, 1] - data[:, 0])

    highest = max(float(np.abs(v).max()) for _, data in series for v in traces(data))
    ymax = max(0.025, np.ceil(highest * 40) / 40)
    for i, (name, data) in enumerate(series):
        y = 229 + i * 213
        vals = traces(data)
        label(38, y - 45, name, 17, bold=True)
        for j, desc in enumerate(("Left", "Right", "Mean", "Difference")):
            label(39, y - 14 + 23 * j, desc, 14)
            label(
                212,
                y - 14 + 23 * j,
                f"{np.ptp(vals[j]):.3f}",
                14,
                bold=True,
                anchor="end",
            )

        def cy(v):
            return y - 78 * v / ymax

        for v in (-ymax, 0, ymax):
            content.append(
                f'<path stroke="{("#8ba0a0" if not v else "#d6d8d1")}" d="M309 {cy(v)}H1030"/>'
            )
            label(299, cy(v) + 5, f"{v:.3f}", 13, anchor="end")
        for k in range(0, 201, 20):
            x = 309 + 721 * k / 200
            content.append(f'<path stroke="#dbdfd7" d="M{x} {y - 78}v156"/>')
            if i == rows - 1:
                label(x, y + 102, str(k), 13, anchor="middle")
        for j in (0, 1, 2, 3):
            points = " ".join(
                f"{309 + 721 * k / (len(data) - 1):.2f},{cy(v):.2f}"
                for k, v in enumerate(vals[j])
            )
            col = (L, R, MEAN, DIFF)[j]
            dash = (
                "",
                ' stroke-dasharray="9 5"',
                ' stroke-dasharray="3 5"',
                ' stroke-dasharray="12 4 2 4"',
            )[j]
            content.append(
                f'<polyline fill="none" stroke="{col}" stroke-width="{3.25 if j < 2 else 1.75}" points="{points}"{dash}/>'
            )
            if j < 2:
                for k, v in enumerate(vals[j][:: max(1, (len(data) - 1) // 10)]):
                    content.append(
                        f'<circle cx="{309 + 721 * k / 10}" cy="{cy(v)}" r="{5 if not j else 2.5}" stroke="{col}" fill="#f6f4ed" stroke-width="1.6"/>'
                    )
    label(671, h - 24, "Completed returns", 14, anchor="middle")
    return "\n".join(content + ["</g></svg>\n"])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path)
    parser.add_argument(
        "--spacing", type=float, help="measured distance between marks in mm"
    )
    parser.add_argument("--plot", type=Path)
    args = parser.parse_args()
    if args.csv:
        if args.spacing is None:
            parser.error("include --spacing")
        data = load(args.csv)
        info = summary(data, args.spacing)
        rows = [("Signed offsets", data)]
    else:
        rows = examples()
        info = trials()
    print(json.dumps(info, indent=2, allow_nan=False))
    if args.plot:
        with args.plot.open("x", encoding="utf8") as f:
            f.write(plot(rows, args.csv is not None))
