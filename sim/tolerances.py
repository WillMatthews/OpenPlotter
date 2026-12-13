"""Paired assembly sensitivity using the actual calibration job. Offline only."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from math import pi
from random import Random

import numpy as np
from openplotter.calibration import pattern
from openplotter.job import program
from openplotter.virtual import run

from sim.mechanics import Rig, calibration, shuttles


def endpoints():
    r = run(program(pattern())[0])
    rows = [(0.0, *r.moves[0].start, 0, 0, 0, 0, False, -1)]
    t = 0.0
    for i, m in enumerate(r.moves):
        t += m.seconds
        rows.append((t, *m.end, 0, 0, 0, 0, m.drawing, i))
    return np.array(rows).T


RANGES = {
    "pitch_error_ppm": (-900, 900),
    "diameter_error": (-0.04, 0.04),
    "mismatch": (-0.04, 0.04),
    "radial_runout": (0, 0.04),
    "phase": (0, 2 * pi),
    "rail_error_300": (-0.2, 0.2),
    "x_play": (0, 0.12),
    "y_play": (0, 0.15),
    "loss_ppm": (-35, 35),
}


def variants(seed):
    rng = Random(seed)
    raw = Rig(**{name: rng.uniform(*v) for name, v in RANGES.items()})
    scaled = replace(
        raw,
        pitch_error_ppm=raw.pitch_error_ppm / 6,
        diameter_error=raw.diameter_error / 8,
    )
    paired = replace(
        scaled, mismatch=raw.mismatch / 5, radial_runout=raw.radial_runout / 3
    )
    tuned = replace(
        paired,
        x_play=raw.x_play / 4,
        y_play=raw.y_play / 4,
        rail_error_300=raw.rail_error_300 / 3,
        loss_ppm=raw.loss_ppm / 5,
    )
    return {
        "raw": raw,
        "scale": scaled,
        "paired": paired,
        "tuned": tuned,
        "direct_tuned": replace(tuned, ratio=1),
    }


def score(samples, config):
    r = calibration(samples, config)
    return [
        max(abs(m - v) for m, v in zip(r["sides_mm"], (250, 250, 180, 180))),
        r["diagonal_delta_mm"],
        r["max_skew_mm"],
        r["ring_spread_mm"],
        abs(r["park_y_mm"]),
        float(shuttles(config)["tracking_ok"]),
    ]


def chunk(seeds):
    job = endpoints()
    return [[score(job, c) for c in variants(seed).values()] for seed in seeds]


def study(count=128, workers=1, seed=413):
    if count < 1 or workers < 1:
        raise ValueError("positive counts required")
    trials = range(seed, seed + count)
    if workers == 1:
        data = chunk(trials)
    else:
        group = [trials[i::workers] for i in range(min(workers, count))]
        with ProcessPoolExecutor(max_workers=workers) as pool:
            data = [row for part in pool.map(chunk, group) for row in part]
    matrix = np.array(data)
    out = {}
    for name, a in zip(variants(seed), matrix.transpose(1, 0, 2)):
        frame = (a[:, 0] <= 0.20) & (a[:, 1] <= 0.30)
        ring = a[:, 3] <= 0.10
        out[name] = {
            "frame_pass": int(frame.sum()),
            "ring_pass": int(ring.sum()),
            "both": int((frame & ring).sum()),
            "including_tracking": int((frame & ring & (a[:, 5] > 0)).sum()),
            "p95_mm": dict(
                zip(
                    ("side", "diagonal", "roller_delta", "repeat", "return_y"),
                    map(float, np.percentile(a[:, :5], 95, axis=0)),
                )
            ),
        }
    return {"seed": seed, "count": count, "baseline_ranges": RANGES, "cases": out}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--count", type=int, default=128)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--seed", type=int, default=413)
    args = p.parse_args()
    print(json.dumps(study(args.count, args.workers, args.seed), indent=2))
