"""Static exit loads, shaft compliance and fixture timing in mm, N and seconds."""

import json
import sys
from functools import cache
from math import isfinite, pi
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]
import exit_lift
import exit_load
import pocket_lift
import pocket_stops
import tray

from cad.exit_trial import fit
from sim.servo_trial import motion

G = exit_load.G
OPTIONS = ("aluminium", "empty brass", "trimmed")
CASES = {
    "free": {},
    "binding": {"slider_loss": 0.22, "mu": 0.25, "drag": 0.15, "cam_mu": 0.4},
    "unequal": {"slider_loss": 0.10, "mu": 0.25, "drag": 0.12},
}
CASES["combined"] = CASES["binding"].copy()
CASES["tight idlers"] = dict(CASES["binding"], idler_drag=0.06)


@cache
def hardware():
    return pocket_stops.install(pocket_lift.install(exit_lift.install(tray.tray())))


@cache
def base():
    groups = exit_load.masses()
    for side in "LR":
        p = hardware()["exit_slide" + side][0].val()
        groups["slide" + side] = (p.Volume() * 0.85 / 1000, p.Center().x)
    return groups


def masses(option, unequal=False, density=8.5):
    if option not in OPTIONS or not isfinite(density) or density <= 0:
        raise ValueError("material")
    groups = base().copy()
    if unequal:
        groups.update(sensor_kit=(4, -183), motor=(15, 195))
    if option != "aluminium":
        groups["shaft"] = (pi * 7 * 358 * density / 1000, 0)
    if option == "trimmed":
        for name, part in fit.trim(0).items():
            obj = part.val()
            groups[name] = (
                obj.Volume() * (density if name == "weight" else 1.15) / 1000,
                obj.Center().x,
            )
    return groups


def deflection(loads, support, ei):
    """Macaulay integration. Positive loads act downwards, x zero at midspan."""
    left = sum(p * (support - x) for x, p in loads) / (2 * support)
    forces = loads + [(-support, -left), (support, left - sum(p for x, p in loads))]

    def raw(x):
        return sum(p * max(0, x - a) ** 3 for a, p in forces) / (6 * ei)

    u, v = raw(-support), raw(support)
    return lambda x: raw(x) - u - (v - u) * (x + support) / (2 * support)


def weights(x, length, grams, n=80):
    return [
        (x + length * ((k + 0.5) / n - 0.5), grams * G / (n * 1000)) for k in range(n)
    ]


def flex(groups, option):
    # Zero slider friction maximises contact. Overhanging motor and bracket
    # masses transfer to the upper shaft through the two bushes.
    free = exit_load.evaluate(groups, slider_loss=0)
    low = weights(0, 330, pi * 4 * 330 * 7.85e-3)
    parts = hardware()
    for side in "LR":
        idler = parts["idler" + side][0].val()
        sleeve = parts["sleeve" + side][0].val()
        force = free["sides"][side]["normal_n"] + idler.Volume() * 7.85e-6 * G
        low.append((idler.Center().x, force))
        for dx in (-61.5, 61.5):
            low.append((sleeve.Center().x + dx, sleeve.Volume() * 0.85e-6 * G / 2))
    for n, (part, *_) in parts.items():
        if n.startswith(("stop_centre", "stop_out", "stop_in")):
            low.append((part.val().Center().x, part.val().Volume() * 1.15e-6 * G))
    lower = deflection(low, 165, 200000 * pi * 4**4 / 64)
    upper = []
    for key, (g, x) in groups.items():
        if key == "shaft":
            upper.extend(weights(0, 358, g))
        elif key == "weight":
            # The core is carried on the two centring cups, not bonded for stiffness.
            upper.extend([(x + d, g * G / 2000) for d in (-123, 123)])
        else:
            upper.append((max(-170.5, min(x, 170.5)), g * G / 1000))
    modulus = 69000 if option == "aluminium" else 100000
    bend = deflection(upper, 140, modulus * pi * (8**4 - 6**4) / 64)

    def drop(x):
        return bend(x) + lower(-140) * (140 - x) / 280 + lower(140) * (140 + x) / 280

    return {
        "lower_centre": lower(0),
        "lower_left": lower(-140),
        "lower_right": lower(140),
        "upper_centre_bend": bend(0),
        "upper_left": drop(-170.5),
        "upper_right": drop(170.5),
        "sensor_gap": 0.95 - max(drop(x) for x in range(28, 43)),
    }


def evaluate(option, case, density=8.5):
    groups = masses(option, case in ("unequal", "combined", "tight idlers"), density)
    result = exit_load.evaluate(groups, **CASES[case])
    # Tube, core and printed spacers in kg mm². Conservatively treat the
    # plastic as thin rings on the bore. Radius of the paper drive is 8.
    inertia = groups["shaft"][0] * (4**2 + 3**2) / 2000
    for name, (grams, x) in groups.items():
        if name.startswith(("weight", "seat", "spacer")):
            inertia += grams * (2.5**2 / 2 if name == "weight" else 3**2) / 1000
    result["shaft_accel_n_mm"] = inertia * 25 / 1000
    return result


def report():
    out = {}
    for option in OPTIONS:
        out[option] = {k: evaluate(option, k) for k in CASES}
        out[option]["flex_mm"] = flex(masses(option), option)
    out["light_stock_combined"] = evaluate("trimmed", "combined", 8.3)
    peak = max(out["trimmed"][case]["peak_cam_n_mm"] for case in CASES)
    out["fixture"] = {
        str(f): motion("raise_exit", 180, peak, speed_factor=f, torque_factor=f)
        for f in (1, 0.55)
    }
    return out


if __name__ == "__main__":
    results = report()
    (fit.HERE / "loads.json").write_text(json.dumps(results, indent=2) + "\n")
    for option in OPTIONS:
        print(option, results[option]["flex_mm"])
        for case in CASES:
            r = results[option][case]
            print(
                option,
                case,
                *(
                    round(r[k], 4)
                    for k in (
                        "mass_g",
                        "centre_x_mm",
                        "peak_cam_n_mm",
                        "shaft_accel_n_mm",
                    )
                ),
                *(round(n, 4) for side in r["sides"].values() for n in side.values()),
            )
    print(results["fixture"])
