"""Read-only contact model using the CAD travels and existing controller bench."""

import json
import math
from functools import lru_cache

from sim.feeder_trial import Bench

from . import fit as f

ON = 7.75
ALLOW = ON - f.DEPRESSED
LOAD = json.loads((f.HERE.parents[1] / "cad/exit_trial/loads.json").read_text())
STROKES = {"grit": 1000, "relay": 500, "exit": 600}


def picker(angle, extra=0):
    return f.OFFSET * (1 - math.cos(math.radians(angle - f.PEAK))) <= ALLOW + extra


def heights(t):
    a = math.radians(t)
    edge = 0.635 * math.tan(a)
    up = f.DEPRESSED + f.face(f.UP_Y, f.H, True) - f.face(f.UP_Y, t, True) - edge
    down = f.DEPRESSED + f.face(f.DOWN_Y, t, False) - f.face(f.DOWN_Y, 0, False) - edge
    return up, down


@lru_cache(maxsize=4096)
def switches(axis, progress):
    if axis == "grit":
        h = heights(f.release.lift_for(30 * progress))
        return tuple(z <= ON for z in h)
    if axis == "exit":
        height = f.exit_lift.height(180 * progress)
        total = f.LIFT_E
    elif axis == "relay":
        height = f.relay_lift.rise(127 * progress)
        total = f.LIFT_R
    else:
        raise ValueError(axis)
    return (total - height <= ALLOW, height <= ALLOW)


def simulate(inject=None, drop=230, durations=None):
    """Synthetic one-sheet controller run, uniform cam speed, no inertia."""
    bench = Bench(4096, receiver="pocket")
    bench.start()
    # Override every bench limit on every tick. Paper and seat events remain
    # synthetic, with adjustable drop timing relative to exit lift request.
    limits = {"relay": 1, "exit": 1, "grit": 0}
    spans = STROKES | (durations or {})
    moved = set()

    def sample(rig, beat, reply):
        for axis, start in limits.items():
            frac = start
            if axis in rig.actuators:
                target, since = rig.actuators[axis]
                frac = min(1, (rig.now - since) / spans[axis])
                if target == "down":
                    frac = 1 - frac
                if int(target == "up") != start:
                    moved.add(axis)
                if axis not in moved:
                    frac = start
            up, down = switches(axis, frac)
            for name in ("grit_left", "grit_right") if axis == "grit" else (axis,):
                rig.frame[name + "_up"] = up
                rig.frame[name + "_down"] = down
                if axis == "grit":
                    # Simulate a separate contact on each keyed cam.
                    rig.frame[name.replace("grit_", "cam_") + "_locked"] = (
                        30 * frac >= 28.5
                    )
        rig.frame["index"] = picker(rig.frame["picker_count"] * 360 / 4096)
        if rig.unit.state == "raise_exit" or rig.unit.state in (
            "fall",
            "land",
            "settle",
        ):
            age = rig.now - rig.actuators["exit"][1]
            rig.frame["drop"] = drop <= age < drop + 110
            rig.frame["seat"] = drop + 390 <= age < drop + 410
        if inject:
            inject(rig)
        return beat, reply

    while bench.unit.active:
        bench.scan(sample)
    return bench


def preload(rise=0):
    length = f.SPRING_TOP - (f.exit_lift.PRESS + 5 + rise + 2)
    return (15.88 - length) * 0.18


def normal(option, case, button=0.35, assist=True):
    """Additional vertical forces at the motor. Negative raw reactions mean lift-off."""
    base = LOAD[option][case]
    mu = 0.4 if case == "free" else 0.25
    result = {}
    for side, k in [("L", -1), ("R", 1)]:
        std = base["sides"][side]
        delta = -button * (140 + k * 194) / 280
        if assist:
            delta += preload() * (140 + k * f.SX) / 280
        n = std["normal_n"] + delta
        result[side] = (
            n,
            std["traction_margin_n"] + mu * (max(0, n) - std["normal_n"]),
        )
    return result


def torque_bound(option, case):
    """Conservative upper envelope using the existing exit torque arm."""
    lever = (
        f.exit_lift.ECC
        + (0.20 if case == "free" else 0.4) * (f.exit_lift.R + f.exit_lift.ECC)
        + 0.3
    )
    return LOAD[option][case]["peak_cam_n_mm"] + (preload(5) + 0.35) * lever


def report():
    for axis, span in STROKES.items():
        states = [switches(axis, i / span) for i in range(span + 1)]
        print(
            axis,
            "down last / up first, ms",
            max(i for i, v in enumerate(states) if v[1]),
            states.index((True, False)),
        )
    print("spring N", preload(), preload(5))
    for key in ("aluminium", "trimmed"):
        for case in ("free", "binding", "combined", "tight idlers"):
            for a in (False, True):
                print(
                    key,
                    case,
                    "helper" if a else "switch only",
                    *(
                        round(v, 4)
                        for pair in normal(key, case, assist=a).values()
                        for v in pair
                    ),
                )
        print(
            "peak lift upper bound free / binding N mm",
            torque_bound(key, "free"),
            torque_bound(key, "binding"),
        )
    for t in (120, 230):
        trial = simulate(drop=t)
        print(t, trial.unit.completed, trial.unit.fault)
        print(trial.transitions)


if __name__ == "__main__":
    report()
