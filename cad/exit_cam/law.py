"""Support function and torque screen for a constant-width exit cam."""

import json
from math import cos, radians, sin, sqrt
from pathlib import Path

from sim.servo_trial import motion

WIDTH = 11.4
MID = WIDTH / 2
LIFT = 5.0
LOW = 2.9
HIGH = 8.5
ECC = (HIGH - LOW) / 2
RAMP = 120
START = 10
FINISH = START + RAMP
STROKE = 140
K = 180 / RAMP
TOUCH = HIGH - LIFT
SET = 160
SERVICE = SET + 90
DATA = json.loads(
    (Path(__file__).resolve().parents[1] / "exit_trial" / "loads.json").read_text()
)


def support(angle):
    """Normal distance, tangent offset and curvature radius, all in mm."""
    a = angle % 360
    if a >= 180:
        h, d, r = support(a - 180)
        return WIDTH - h, -d, WIDTH - r
    if a < START:
        return LOW, 0, LOW
    if a > FINISH:
        return HIGH, 0, HIGH
    phi = radians((a - START) * K)
    h = MID - ECC * cos(phi)
    return h, ECC * K * sin(phi), h + ECC * K * K * cos(phi)


def point(angle):
    h, d, _ = support(angle)
    s, c = sin(radians(angle)), cos(radians(angle))
    return h * s + d * c, h * c - d * s


def rise(angle):
    return max(0, support(angle)[0] - TOUCH)


def lever(mu):
    # max(h' + mu h) on the rising cosine, plus shaft journal allowance
    return ECC * sqrt(K * K + mu * mu) + mu * MID + 0.3


def size(option, case, factor, *, series=False):
    row = DATA[option][case]
    loss, mu = (0.04, 0.20) if case == "free" else (0.22, 0.40)
    # Both slide losses applied to full mass. Include switch and assist spring
    # at their maximum assumed load, even when not acting simultaneously.
    spring = (15.88 - (83.3 - (62.4 + LIFT + 7))) * 0.18
    load = row["mass_g"] * 0.00980665 + 2 * loss + spring + (0.70 if series else 0.35)
    peak = load * lever(mu)

    def run(deg):
        return motion(
            "raise_exit", deg, peak, torque_factor=factor, speed_factor=factor
        )

    return peak, run(STROKE)


def report():
    for op in ("aluminium", "trimmed"):
        for case in ("free", "binding", "combined"):
            for factor in (1, 0.55, 0.45):
                peak, result = size(op, case, factor, series=True)
                print(
                    f"{op:10s} {case:9s} {factor:.2f}   {peak:.2f} N mm   {result['settled_ms']:4} ms   {result['margin_ms']:+4} ms"
                )
    print("service angle", SERVICE, "lift", rise(SERVICE))


if __name__ == "__main__":
    report()
