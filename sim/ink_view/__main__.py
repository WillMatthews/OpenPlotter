"""Replay multiple pens on the same sheet, including retained motion history."""

import argparse
import json
import re
from base64 import b64encode
from dataclasses import asdict
from math import isfinite
from pathlib import Path

import numpy as np
from openplotter.calibration import circle
from openplotter.job import Layer, prepare, program
from openplotter.virtual import PARK, run

from sim.mechanics import CASES, sample, trace

HERE = Path(__file__).resolve().parent
MODES = ("reference", "trial", "mismatch", "loose", "slow_lift", "weak_grip")


def demo():
    """Second pen retraces the same marks after a complete park cycle."""
    dots = [(32, 24), (228, 171), (32, 171), (228, 24), (130, 97.5)]
    paths = []
    for x, y in dots:
        paths.extend(
            [circle(x, y, 18), [(x - 13, y), (x + 13, y)], [(x, y - 13), (x, y + 13)]]
        )
    paths.append([(32, 24), (32, 171), (228, 171), (228, 24), (32, 24)])
    return [Layer(1, "#106a82", paths), Layer(2, "#db5526", paths)]


def plan(layers, dt):
    if not 0 < dt <= 0.05 or not isfinite(dt):
        raise ValueError("choose a sample interval in (0,0.05] seconds")
    ends = []
    moves = []
    for layer in layers:
        if not re.fullmatch("#[a-f0-9]{6}", layer.color, re.IGNORECASE):
            raise ValueError("expected an RGB pen colour")
        link = run(program(layer)[0])
        if not link.moves or link.position != PARK:
            raise ValueError("pen did not park")
        moves.extend(link.moves)
        ends.append(len(moves))
    if not ends:
        raise ValueError("no layers")
    samples = sample(moves, dt)
    indices = np.searchsorted(ends, samples[-1], side="right")
    stops = np.searchsorted(samples[-1], ends) - 1
    if any(i < 1 for i in stops):
        raise ValueError("empty layer")
    return samples, indices, stops


def pack(a):
    return b64encode(np.ascontiguousarray(a, dtype="<f4").tobytes()).decode("ascii")


def analyse(layers, dt=0.01):
    samples, indices, stops = plan(layers, dt)
    t, x, y, _, _, _, _, _, draw, _ = samples
    if not draw.any():
        raise ValueError("no ink requested")
    wanted = draw.astype(bool)
    cases = {}
    for key in MODES:
        spec = CASES[key]
        summary, (tx, ty, skew, centre, _, down) = trace(samples, spec)
        dx, dy = tx - x, ty - y
        error = np.hypot(dx, dy)
        worst = int(np.argmax(np.where(wanted, error, -1)))
        missed = np.flatnonzero(wanted & ~down)
        # Only equivalent machine poses can be compared. Match the complete
        # two-pass demonstration by sample number after the initial sample.
        repeat = None
        if len(stops) == 2 and stops[-1] == 2 * stops[0]:
            n = stops[0]
            if np.array_equal(
                samples[1:4, 1 : n + 1], samples[1:4, n + 1 :]
            ) and np.array_equal(wanted[1 : n + 1], wanted[n + 1 :]):
                valid = wanted[n + 1 :] & down[1 : n + 1] & down[n + 1 :]
                if np.any(valid):
                    repeat = float(
                        np.hypot(
                            tx[n + 1 :] - tx[1 : n + 1], ty[n + 1 :] - ty[1 : n + 1]
                        )[valid].max()
                    )
        cases[key] = {
            "metrics": summary,
            "settings": asdict(spec),
            "peak": worst,
            "firstMiss": int(missed[0]) if missed.size else None,
            "park": centre[stops].tolist(),
            "repeat": repeat,
            "data": pack(np.vstack((dx, dy, skew, down))),
        }
    return {
        "n": len(t),
        "dt": dt,
        "colors": [l.color for l in layers],
        "ends": stops.tolist(),
        "base": pack(np.vstack((t, x - 2, y, draw, indices))),
        "cases": cases,
    }


def render(result):
    contents = json.dumps(result, allow_nan=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    return (HERE / "view.html").read_text().replace("__DATA__", contents)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--svg", type=Path)
    p.add_argument("--actual-size", action="store_true")
    p.add_argument("--dt", type=float, default=0.01)
    args = p.parse_args()
    if args.out.exists():
        p.error("choose a new output file")
    layers = prepare(args.svg, fit=not args.actual_size) if args.svg else demo()
    result = analyse(layers, args.dt)
    html = render(result)
    args.out.parent.mkdir(exist_ok=True, parents=True)
    with args.out.open("x") as f:
        f.write(html)
    for name, d in result["cases"].items():
        print(
            name,
            "grip",
            d["metrics"]["valid_grip"],
            "peak",
            round(d["metrics"]["max_error_mm"], 4),
            "repeat",
            d["repeat"],
        )


if __name__ == "__main__":
    main()
