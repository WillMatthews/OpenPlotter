"""Offline actuator sizing from assisted mechanism load studies. No PWM output."""

import json
from math import ceil, isfinite, pi
from pathlib import Path

from firmware.transport_control import DEADLINES, MINIMUM

BASE = Path(__file__).resolve().parents[1] / "cad" / "out"
STALL = 11.5 * 98.0665  # N mm, seller's 6 V *locking* figure
FREE = 60 / 0.18  # degrees per second at 6 V
PERIOD = 0.020


def motion(
    state, degrees, peak, *, ratio=1, efficiency=0.85, torque_factor=1, speed_factor=1
):
    if (
        not all(
            isfinite(v) and v > 0
            for v in (degrees, ratio, efficiency, torque_factor, speed_factor)
        )
        or not 0 <= peak
        or not isfinite(peak)
        or efficiency > 1
    ):
        raise ValueError("invalid mechanical inputs")
    motor = peak / (ratio * efficiency)
    load = motor / (STALL * torque_factor)
    speed = FREE * speed_factor * (1 - load)
    travel = ratio * degrees
    if speed <= 0 or travel > 270:
        return {"reason": "overload" if speed <= 0 else "travel", "fits": False}
    # Linear torque/speed surrogate at peak resisting load through the entire
    # stroke. Reserve 20% for motion shaping, then two samples to settle.
    moving = travel / speed
    frames = ceil(moving * 1.2 / PERIOD)
    settled_ms = (frames + 2) * 20
    window = max(MINIMUM[state], settled_ms)
    return {
        "servo_degrees": travel,
        "required_Nmm": motor,
        "stall_fraction": load,
        "linear_ms": moving * 1000,
        "settled_ms": settled_ms,
        "earliest_ms": window,
        "margin_ms": DEADLINES[state] - window,
        "fits": window < DEADLINES[state],
        "double_torque": load <= 0.5,
    }


def cases():
    def read(path):
        return json.loads((BASE / path).read_text())

    grip = read("release/screen.json")
    relay = read("relay_lift/screen.json")
    end = read("exit_lift/load.json")
    for mode, stress, derate in [
        ("nominal", False, False),
        ("high friction", True, False),
        ("derated", True, True),
    ]:
        for state, degrees, load, ratio in [
            ("release", 30, grip["heavy" if stress else "nominal"]["peak_rod_Nmm"], 4),
            (
                "raise_relay",
                127,
                relay["sticky" if stress else "nominal"]["peak_Nmm"],
                1,
            ),
            (
                "raise_exit",
                180,
                end["binding" if stress else "nominal"]["peak_cam_n_mm"],
                1,
            ),
        ]:
            yield (
                mode,
                state,
                motion(
                    state,
                    degrees,
                    load,
                    ratio=ratio,
                    efficiency=0.75 if ratio == 4 else 0.85,
                    torque_factor=0.55 if derate else 1,
                    speed_factor=0.55 if derate else 1,
                ),
            )


def mesh_load():
    load = json.loads((BASE / "release/screen.json").read_text())["heavy"][
        "peak_rod_Nmm"
    ]
    # Separately check ideal pitch force and a conservative motor-side envelope.
    tangential = load / (4 * 0.75 * 12.5)
    return {
        "pitch_N": load / 50,
        "motor_side_N": tangential,
        "bolt_N": load / (4 * 0.75 * 7),
        "specific_N_per_mm": tangential / 6.7,
        "first_order_MPa": tangential / (6.7 * 1.25 * 0.30),
        "limit_moment_Nmm": tangential * 20,
        "stall_pitch_N": STALL / 12.5,
        "ideal_mesh_work_J": load * 30 * pi / 180 / 1000,
    }


if __name__ == "__main__":
    for mode, state, data in cases():
        print(mode, state, data)
    print("mesh", mesh_load())
