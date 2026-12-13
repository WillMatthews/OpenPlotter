"""200 returns, no motion output. Inputs are stress cases, never product specs."""

import argparse
import csv
import json
from dataclasses import asdict, dataclass
from math import floor, isfinite
from pathlib import Path

D = 180.0
V = 20.0
A = 200.0
RAMP = V / A
LEG = D / V + RAMP
GRIT = 143
MOUSE = 90
DOT = 135
BAR = 120
INDEX = (10, 26, 50, 70, 97, 115, 145, 170)
CYCLES = 200
PAUSE = 0.160


@dataclass(frozen=True)
class Scenario:
    name: str
    cpi: float = 800
    scale_ppm: float = 0
    mismatch_ppm: float = 0
    latency_ms: float = 0
    report_ms: float = 8
    lost: int = 0
    announced: bool = False
    slip: str = "none"

    def __post_init__(self):
        if (
            not all(
                isfinite(k)
                for k in [
                    self.cpi,
                    self.scale_ppm,
                    self.mismatch_ppm,
                    self.latency_ms,
                    self.report_ms,
                ]
            )
            or not 1 <= self.cpi <= 1e6
            or max(abs(self.scale_ppm), abs(self.mismatch_ppm)) > 1e5
            or self.latency_ms < 0
            or self.report_ms < 0.001
            or self.report_ms + self.latency_ms > 100
        ):
            raise ValueError("invalid scale or timing")
        if (
            self.slip not in ("none", "left", "shaft", "opposed")
            or type(self.lost) != int
            or not 0 <= self.lost <= 10
        ):
            raise ValueError("invalid motion or dropout")


CASES = [
    Scenario("reference"),
    Scenario("common_scale", scale_ppm=1000),
    Scenario("directional", mismatch_ppm=10),
    Scenario("latency", latency_ms=8),
    Scenario("silent_loss", lost=2),
    Scenario("reported_loss", lost=2, announced=True),
    Scenario("shaft", slip="shaft"),
    Scenario("left_slip", slip="left"),
    Scenario("opposed", slip="opposed"),
    Scenario("masked_slip", slip="left", lost=2),
    Scenario("directional_high_cpi", mismatch_ppm=10, cpi=3200),
]


def distance(t):
    if t <= 0:
        return 0.0
    if t < RAMP:
        return 0.5 * A * t * t
    if t <= LEG - RAMP:
        return V * (t - RAMP * 0.5)
    if t < LEG:
        return D - 0.5 * A * (LEG - t) ** 2
    return D


def at(pair, x, base=GRIT):
    return (pair[0] + pair[1]) / 2 + (pair[1] - pair[0]) * x / (2 * base)


def truth(cycle, case):
    # Shaft position and deviations at X ±143 at the end of a return.
    if 43 <= cycle <= 46:
        if case.slip == "left":
            return 0, (0.32, 0)
        if case.slip == "opposed":
            return 0, (0.23, -0.23)
        if case.slip == "shaft":
            return -0.32, (-0.32, -0.32)
    return 0, (0, 0)


def simulate(case):
    step = 25.4 / case.cpi
    # Unknown initial sub-count phase, retained at each direction change.
    sub = [0.21, -0.37]
    counts = [0, 0]
    missing = [0, 0]
    rows = []
    peak_cruise = peak_turn = peak_out = 0.0
    last_anchor = (0.0, 0.0)
    prev_optic = (0.0, 0.0)
    anchor_innovation = 0.0
    phases = (0.8, 0.2)
    for cycle in range(CYCLES + 1):
        shaft, edges = truth(cycle, case)
        if cycle:
            previous = truth(cycle - 1, case)[1]
            for i, x in enumerate((-MOUSE, MOUSE)):
                old = at(previous, x)
                end = at(edges, x)
                for outward in (True, False):
                    # Outbound starts at previous offset. The change to this
                    # cycle's offset occurs proportionally along the return.
                    start = old if outward else old + D
                    move = D if outward else end - start
                    gain = (
                        1
                        + (case.scale_ppm + (case.mismatch_ppm if outward else 0))
                        * 1e-6
                    )
                    raw = sub[i]

                    def counter(t, raw=raw, move=move, gain=gain):
                        return round(raw + gain * move * distance(t) / (D * step))

                    epoch = (cycle - 1) * (2 * LEG + PAUSE) + (0 if outward else LEG)

                    def last(cue, epoch=epoch, i=i):
                        period = case.report_ms / 1000
                        t = epoch + cue - case.latency_ms / 1000
                        return (
                            floor(t / period - phases[i]) + phases[i]
                        ) * period - epoch

                    if outward and i == 0 and cycle == 43 and case.lost:
                        # Whole reports lost permanently during cruise, before mid-stroke.
                        t = last(2.0)
                        missing[i] += counter(
                            t + case.lost * case.report_ms / 1000
                        ) - counter(t)
                    # Last sample available at a host timestamp. One continuous report clock for each channel.
                    cruise = (counter(last(LEG / 2)) - missing[i]) * step
                    peak_cruise = max(peak_cruise, abs(cruise - (start + 0.5 * move)))
                    turn = (counter(last(LEG)) - missing[i]) * step
                    peak_turn = max(peak_turn, abs(turn - (start + move)))
                    sub[i] += gain * move / step
                    counts[i] = round(sub[i]) - missing[i]
                    if outward:
                        peak_out = max(peak_out, abs(counts[i] * step - (old + D)))
        mouse = [c * step for c in counts]
        # An ideal independent observation at the two witness dots, converted
        # to the mouse positions. Retain raw counts across any loss.
        camera = [at(edges, x) for x in (-DOT, DOT)]
        anchors = [at(camera, x, DOT) for x in (-MOUSE, MOUSE)]
        diff = [
            (v - p) - (a - q)
            for v, p, a, q in zip(mouse, prev_optic, anchors, last_anchor)
        ]
        anchor_innovation = max(anchor_innovation, *map(abs, diff))
        prev_optic = mouse
        last_anchor = anchors
        rows.append(
            {
                "cycle": cycle,
                "shaft": shaft,
                "grit_L": edges[0],
                "grit_R": edges[1],
                "camera_L": camera[0],
                "camera_R": camera[1],
                "surface_L": anchors[0],
                "surface_R": anchors[1],
                "count_L": counts[0],
                "count_R": counts[1],
                "mouse_L": mouse[0],
                "mouse_R": mouse[1],
                "est_dot_L": at(mouse, -DOT, MOUSE),
                "est_dot_R": at(mouse, DOT, MOUSE),
                "gap_known": bool(case.announced and cycle >= 43 and case.lost),
            }
        )

    def extent(key, period=1):
        seq = [r[key] for r in rows[::period]]
        return max(seq) - min(seq)

    def wider(prefix, period=1):
        return max(extent(prefix + side, period) for side in ("_L", "_R"))

    metrics = {
        "count_mm": step,
        "shaft_range_mm": extent("shaft"),
        "grit_range_mm": wider("grit"),
        "dot_range_mm": wider("camera"),
        "coarse_dot_range_mm": wider("camera", 20),
        "surface_range_mm": wider("surface"),
        "mouse_range_mm": wider("mouse"),
        "projected_dot_range_mm": wider("est_dot"),
        "outbound_error_peak_mm": peak_out,
        "cruise_error_peak_mm": peak_cruise,
        "at_turn_error_peak_mm": peak_turn,
        "one_cycle_disagreement_peak_mm": anchor_innovation,
        "omitted_counts": missing[0],
        "discard_from_cycle": 43 if rows[-1]["gap_known"] else None,
    }
    return {
        k: round(v, 7) if isinstance(v, float) else v for k, v in metrics.items()
    }, rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case", choices=[case.name for case in CASES])
    p.add_argument("--out", type=Path, help="new directory for synthetic return CSVs")
    args = p.parse_args()
    if args.out:
        args.out.mkdir(parents=True)
    data = {}
    for case in CASES:
        if args.case and case.name != args.case:
            continue
        summary, rows = simulate(case)
        data[case.name] = {"assumptions": asdict(case), "synthetic": summary}
        if args.out:
            with (args.out / f"synthetic-{case.name}.csv").open("x", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
    print(json.dumps(data, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
