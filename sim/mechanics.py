"""Propagate virtual machine motion to a rigid sheet. Every length is mm."""

import argparse
import json
from dataclasses import asdict, dataclass
from io import StringIO
from math import ceil, dist, pi
from pathlib import Path

import numpy as np
from openplotter.calibration import pattern
from openplotter.job import prepare, program
from openplotter.virtual import run

from firmware import shuttle, tracking

PITCH = 40.0
GRIT = 16.6
TRACK = 286.0
NIB = -9.0
RADIUS = GRIT / 2
X_RADIUS = PITCH / (2 * pi)


@dataclass(frozen=True)
class Rig:
    ratio: int = 3
    pitch_error_ppm: float = 150
    diameter_error: float = 0.004
    mismatch: float = 0.008
    radial_runout: float = 0.012
    phase: float = 1.0
    rail_error_300: float = 0.06
    x_play: float = 0.025
    y_play: float = 0.035
    loss_ppm: float = 5  # net bias per unit of total path
    clamp_n: float = 10
    mu: float = 0.30
    pen_drag_n: float = 0.14
    deck_drag_n: float = 0.32
    roll_coeff: float = 0.025
    guide_drag_n: float = 1.3
    mass_x_kg: float = 0.18
    paper_gsm: float = 80
    delay_s: float = 0.025
    lift_rate: float = 32
    overtravel: float = 0.12
    rotor_kgm2: float = 5.4e-6
    shaft_kgm2: float = 6e-6
    efficiency: float = 0.85

    def __post_init__(self):
        if self.ratio not in (1, 3):
            raise ValueError("choose a shaft ratio of 1 or 3")
        if not all(np.isfinite(x) for x in asdict(self).values()):
            raise ValueError("finite inputs required")
        if any(
            getattr(self, k) < 0
            for k in (
                "clamp_n",
                "mu",
                "x_play",
                "y_play",
                "pen_drag_n",
                "deck_drag_n",
                "roll_coeff",
                "guide_drag_n",
                "delay_s",
                "overtravel",
                "radial_runout",
                "rotor_kgm2",
                "shaft_kgm2",
            )
        ):
            raise ValueError("negative load, tolerance or delay")
        if (
            not 0 < self.efficiency <= 1
            or min(self.lift_rate, self.mass_x_kg, self.paper_gsm) <= 0
            or self.overtravel >= 4
            or GRIT + self.diameter_error - abs(self.mismatch) / 2 <= 0
        ):
            raise ValueError("nonphysical parameters")


CASES = {
    "reference": Rig(
        pitch_error_ppm=0,
        diameter_error=0,
        mismatch=0,
        radial_runout=0,
        rail_error_300=0,
        x_play=0,
        y_play=0,
        loss_ppm=0,
    ),
    "trial": Rig(),
    "direct": Rig(ratio=1),
    "mismatch": Rig(mismatch=0.04, radial_runout=0.04, phase=pi),
    "loose": Rig(x_play=0.15, y_play=0.25, loss_ppm=50),
    "slow_lift": Rig(delay_s=0.14, lift_rate=13),
    "weak_grip": Rig(mu=0.08, clamp_n=3, deck_drag_n=0.6),
}


def sample(moves, dt=0.01):
    """Include acceleration boundaries and exact block endpoints."""
    if not np.isfinite(dt) or dt <= 0:
        raise ValueError("positive time step required")
    rows = [(0.0, *moves[0].start, 0.0, 0.0, 0.0, 0.0, False, -1)]
    elapsed = 0.0
    for idx, m in enumerate(moves):
        if m.seconds == 0:
            continue
        length = dist(m.start, m.end)
        ux, uy = [(b - a) / (length or 1.0) for a, b in zip(m.start[:2], m.end[:2])]
        a = m.acceleration
        up = (m.peak - m.entry) / a if a else 0.0
        coast_end = m.seconds - ((m.peak - m.exit) / a if a else 0.0)
        last = 0.0
        for end in sorted(
            {max(0, min(up, m.seconds)), max(0, min(coast_end, m.seconds)), m.seconds}
        ):
            if end - last < 1e-10:
                continue
            count = ceil((end - last) / dt)
            for j in range(1, count + 1):
                t = last + (end - last) * j / count if j < count else end
                mid = t - (end - last) / (2 * count)
                speed = min(m.peak, m.entry + a * t, m.exit + a * (m.seconds - t))
                acc = a if mid < up else -a if mid > coast_end else 0.0
                rows.append(
                    (
                        elapsed + t,
                        *m.at(t),
                        speed * ux,
                        speed * uy,
                        acc * ux,
                        acc * uy,
                        m.drawing,
                        idx,
                    )
                )
            last = end
        elapsed += m.seconds
    return np.array(rows).T


def follow(x, t, rate):
    """Slew-limited actuator with no overshoot."""
    a = np.empty_like(x)
    a[0] = x[0]
    for i, d in enumerate(np.diff(t) * rate, 1):
        a[i] = max(a[i - 1] - d, min(a[i - 1] + d, x[i]))
    return a


def play(x, clearance):
    """Centred lost-motion band. Driver must take up slack after a reversal."""
    if clearance == 0:
        return x.copy()
    out = np.empty_like(x)
    last = x[0]
    half = clearance / 2
    for i, m in enumerate(x):
        last = min(max(last, m - half), m + half)
        out[i] = last
    return out


def diff(x):
    return np.diff(x, prepend=x[0])


def pose(x, y, cfg):
    """Tip in machine space and nip pose in the initially square sheet frame."""
    x_steps = np.rint((x - 2) * 80)
    y_steps = np.rint(y * 3200 * cfg.ratio / (pi * GRIT))
    tip = play(x_steps / 80 * (1 + cfg.pitch_error_ppm * 1e-6), cfg.x_play) - 130
    nominal = play(y_steps * pi * GRIT / (3200 * cfg.ratio), cfg.y_play)
    angle = nominal / RADIUS
    bias = np.cumsum(abs(diff(nominal))) * cfg.loss_ppm * 1e-6

    def surface(side, phase):
        r = (GRIT + cfg.diameter_error + side * cfg.mismatch / 2) / 2
        return (
            r * angle
            + cfg.radial_runout * (np.sin(angle + phase) - np.sin(phase))
            + bias
        )

    left = surface(-1, 0)
    right = surface(1, cfg.phase)
    turn = (right - left) / TRACK
    centre = (left + right) / 2
    avg = turn - diff(turn) / 2
    # The world nip advances in the rotating sheet frame.
    cx = -np.cumsum(np.sin(avg) * diff(centre))
    cy = np.cumsum(np.cos(avg) * diff(centre))
    dy = tip * cfg.rail_error_300 / 300
    return tip, NIB + dy, cx, cy, turn, right - left, centre


def sheet(x, y, cfg):
    """Rolling constraints at two contacts. Return tip coordinates on the sheet."""
    tip, pen_y, cx, cy, turn, skew, centre = pose(x, y, cfg)
    actual_x = cx + tip * np.cos(turn) - pen_y * np.sin(turn) + 132
    actual_y = cy + tip * np.sin(turn) + pen_y * np.cos(turn) - NIB
    return actual_x, actual_y, skew, centre


def loads(samples, cfg, down):
    _, x, _, _, vx, vy, ax, ay, _, _ = samples
    m = 0.297 * 0.210 * cfg.paper_gsm / 1000
    # Use direction of the acceleration at zero speed as a conservative bound.
    ux = np.where(abs(vx) > 1e-9, np.sign(vx), np.sign(ax))
    uy = np.where(abs(vy) > 1e-9, np.sign(vy), np.sign(ay))
    px = down * cfg.pen_drag_n * ux
    py = down * cfg.pen_drag_n * uy
    fx = abs(cfg.mass_x_kg * ax / 1000) + abs(px) + cfg.guide_drag_n * abs(ux)
    # Treat rolling losses as a demand on the available feed traction.
    fy = abs(m * ay / 1000) + (
        cfg.deck_drag_n + 2 * cfg.clamp_n * cfg.roll_coeff
    ) * abs(uy)
    lever = (x - 132) / TRACK
    moment = abs(py * lever) + abs(px * NIB / TRACK)
    grip = np.hypot(abs(px) / 2, fy / 2 + abs(py) / 2 + moment)
    rx = X_RADIUS / 1000
    ry = RADIUS / 1000
    x_t = fx * rx / cfg.efficiency + cfg.rotor_kgm2 * abs(ax) / (1000 * rx)
    shaft_t = (fy + abs(py)) * ry + cfg.shaft_kgm2 * abs(ay) / (1000 * ry)
    y_t = shaft_t / (cfg.ratio * cfg.efficiency) + cfg.rotor_kgm2 * cfg.ratio * abs(
        ay
    ) / (1000 * ry)
    return {
        "x_mNm": float(x_t.max() * 1000),
        "y_mNm": float(y_t.max() * 1000),
        "x_rpm": float(abs(vx).max() * 60 / PITCH),
        "y_rpm": float(abs(vy).max() * 60 * cfg.ratio / (pi * GRIT)),
        "traction_demand_n": float(grip.max()),
        "traction_reserve_n": float(cfg.mu * cfg.clamp_n - grip.max()),
    }


def trace(samples, cfg):
    t, x, y, z, _, _, _, _, draw, _idx = samples
    z_actual = follow(np.interp(t - cfg.delay_s, t, z), t, cfg.lift_rate)
    down = z_actual <= cfg.overtravel
    tx, ty, skew, centre = sheet(x, y, cfg)
    err = np.hypot(tx - x, ty - y)
    ds = np.hypot(diff(x), diff(y))
    wanted = draw.astype(bool)
    summary = dict(
        loads(samples, cfg, down),
        seconds=float(t[-1]),
        samples=len(t),
        max_error_mm=float(err[wanted].max(initial=0.0)),
        max_skew_mm=float(abs(skew).max()),
        missed_mm=float(ds[wanted & ~down].sum()),
        tail_mm=float(ds[~wanted & down].sum()),
        park_y_mm=float(centre[-1]),
        park_x_mm=float(tx[-1] - 2),
    )
    summary["valid_grip"] = summary["traction_reserve_n"] >= 0
    return summary, (tx, ty, skew, centre, z_actual, down)


def calibration(samples, cfg):
    summary, (tx, ty, _, _, _, down) = trace(samples, cfg)
    _t, x, y, _z, _, _, _, _, draw, idx = samples
    endpoints = np.flatnonzero(np.r_[np.diff(idx) != 0, True] & draw.astype(bool))
    pts = np.column_stack((tx, ty))[endpoints]
    xy = np.column_stack((x, y))[endpoints]
    if len(pts) < 5 or not np.allclose(
        xy[:5], np.array([[7, 7.5], [257, 7.5], [257, 187.5], [7, 187.5], [7, 7.5]])
    ):
        raise ValueError("expected calibration frame")
    a, b, c, d, e = pts[:5]
    sides = [dist(a, b), dist(d, c), dist(a, d), dist(b, c)]
    delta = abs(dist(a, c) - dist(b, d))
    summary.update(
        sides_mm=sides,
        diagonal_delta_mm=delta,
        closure_mm=dist(e, a),
        frame_ok=delta <= 0.30
        and all(abs(p - q) <= 0.2 for p, q in zip(sides, [250, 250, 180, 180])),
    )
    # Ten passes share identical programmed endpoints at each polygon vertex.
    repeat = (
        (xy[:, 0] >= 191) & (xy[:, 0] <= 201) & (xy[:, 1] >= 155) & (xy[:, 1] <= 165)
    )
    if repeat.any():
        rings = pts[repeat].reshape(10, -1, 2)
        delta = rings[:, None, :, :] - rings[None, :, :, :]
        summary["ring_spread_mm"] = float(np.linalg.norm(delta, axis=-1).max())
        dots = (
            (xy[:, 0] >= 182) & (xy[:, 0] <= 245) & (xy[:, 1] >= 94) & (xy[:, 1] <= 134)
        )
        summary["dots_at_dwell_end"] = int(down[endpoints[dots]].sum())
    return summary


def shuttles(cfg):
    """Run the bench program through the same analyser as measured CSVs."""
    y = [0.0]
    stops = [0]
    for line in shuttle.program(interval=1):
        if line.startswith("G1 Y"):
            y.append(y[-1] + float(line.split()[1][1:]))
        elif line in ("M0", "M2"):
            stops.append(len(y) - 1)
    _, _, skew, centre = sheet(np.full(len(y), 132.0), np.array(y), cfg)
    csv = StringIO(
        "cycle,left_mm,right_mm\n"
        + "".join(
            f"{i // 2},{centre[i] - skew[i] / 2:.10f},{centre[i] + skew[i] / 2:.10f}\n"
            for i in stops
        )
    )
    left, right, delta = map(float, tracking.evaluate(csv, interval=1))
    return {
        "left_spread_mm": left,
        "right_spread_mm": right,
        "difference_spread_mm": delta,
        "tracking_ok": max(left, right) <= 0.20,
    }


def study(dt=0.01):
    job = run(program(pattern())[0])
    samples = sample(job.moves, dt)
    return {k: {**calibration(samples, v), **shuttles(v)} for k, v in CASES.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dt", type=float, default=0.01)
    parser.add_argument("--svg", type=Path)
    parser.add_argument("--case", choices=CASES, default="trial")
    args = parser.parse_args()
    if args.svg:
        report = [
            trace(sample(run(program(layer)[0]).moves, args.dt), CASES[args.case])[0]
            for layer in prepare(args.svg)
        ]
    else:
        report = study(args.dt)
    print(json.dumps(report, indent=2))
