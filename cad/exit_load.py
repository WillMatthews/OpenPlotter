"""Gravity closure, exit cam torque and paper traction in N, mm and seconds."""

import json
from math import cos, pi, radians, sin

import exit_lift as exit
import tray

G = 9.80665


def masses():
    parts = exit.install(tray.tray(), 0)
    # Measured weights should replace effective densities and fixed estimates.
    groups = {}
    for name, (piece, _, _) in parts.items():
        if not name.startswith("exit_") or name.startswith(
            (
                "exit_cover",
                "exit_rod",
                "exit_cam",
                "exit_knob",
                "exit_lock",
                "exit_stop",
            )
        ):
            continue
        key = name[5:]
        solid = piece.val()
        volume = solid.Volume()
        density = 0.85  # effective printed density in g/cm3
        for prefix, value in {
            "shaft": 2.70,
            "bush": 8.5,
            "ring": 1.2,
            "collar": 2.7,
            "stud": 7.8,
        }.items():
            if key.startswith(prefix):
                density = value
        g = volume * density / 1000
        if key == "motor":
            g = 10
        if key.startswith("sense_"):
            # Entire small board assembly is handled as one lump.
            continue
        groups[key] = (g, solid.Center().x)
    groups["sensor_kit"] = (10, -183)
    return groups


def evaluate(
    parts,
    *,
    slider_loss=0.04,
    mu=0.40,
    idler_drag=0.02,
    drag=0.06,
    accel=200,
    cam_mu=0.20,
    weight=80,
):
    grams = sum(g for g, x in parts.values())
    moment = sum(g * x for g, x in parts.values())
    normal = grams * G / 1000
    couple = moment * G / 1000
    mass = weight * 0.210 * 0.297 / 1000
    pull = drag + mass * accel / 1000
    peak = 0
    twist = 0
    sides = {}
    for sign, side in ((-1, "L"), (1, "R")):
        load = normal / 2 + sign * couple / (2 * 140) - slider_loss
        margin = mu * max(load, 0) - idler_drag - pull / 2
        sides[side] = {"normal_n": load, "traction_margin_n": margin}
    for i in range(1801):
        a = radians(i / 10)
        if exit.height(i / 10) == 0:
            continue
        arm = exit.ECC * sin(a) + cam_mu * (exit.R - exit.ECC * cos(a))
        # Sliding friction and rod journal loss. Quasi-static lifting only.
        lever = arm + 2 * 0.15
        peak = max(peak, (normal + 2 * slider_loss) * lever)
        right = (normal / 2 + couple / (2 * exit.CENTRE) + slider_loss) * lever
        twist = max(twist, right * (exit.CENTRE * 2) / (79000 * pi * 4**4 / 32))
    return {
        "mass_g": grams,
        "centre_x_mm": moment / grams,
        "sides": sides,
        "peak_cam_n_mm": peak,
        "differential_lift_bound_mm": exit.ECC * twist,
        "motor_n_mm": (pull + 2 * idler_drag) * 8,
        "closes_and_pulls": all(
            s["normal_n"] > 0 and s["traction_margin_n"] > 0 for s in sides.values()
        ),
    }


def study():
    groups = masses()
    return {
        "parts_g_x_mm": groups,
        "nominal": evaluate(groups),
        "binding": evaluate(groups, slider_loss=0.22, mu=0.25, drag=0.15, cam_mu=0.4),
        "unequal": evaluate(
            {**groups, "sensor_kit": (4, -183), "motor": (15, 195)},
            mu=0.25,
            slider_loss=0.1,
            drag=0.12,
        ),
    }


if __name__ == "__main__":
    report = study()
    print(
        json.dumps({k: v for k, v in report.items() if k != "parts_g_x_mm"}, indent=2)
    )
    exit.DEST.mkdir(parents=True, exist_ok=True)
    (exit.DEST / "load.json").write_text(json.dumps(report, indent=2) + "\n")
