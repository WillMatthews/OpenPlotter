"""Static shaft bending, overhung belt side load and torsional lag. N and mm."""

import json
from math import hypot, pi

BEARINGS = 345.0
CONTACT = 29.5
PULLEY = 358.5


def beam(x, forces, span, ei, uniform=0.0):
    """Positive deflection toward loads. Supports at 0 and span. x within supports."""
    if span <= 0 or ei <= 0 or not 0 <= x <= span:
        raise ValueError("check beam geometry")
    left = sum(force * (span - arm) / span for arm, force in forces)
    ramp = (
        left * span**2
        - sum(force * max(0, span - arm) ** 3 for arm, force in forces) / span
    )
    deflection = (
        ramp * x
        - left * x**3
        + sum(force * max(0, x - arm) ** 3 for arm, force in forces)
    )
    return deflection / (6 * ei) + uniform * x * (span**3 - 2 * span * x**2 + x**3) / (
        24 * ei
    )


def shaft(d=8.0, clamp=10.0, belt=10.0, feed_force=1.0, E=200000.0, G=77000.0):
    """Uniform solid steel. Belt resultant acts along the line of centres."""
    if min(d, E, G) <= 0 or min(clamp, belt, feed_force) < 0:
        raise ValueError("invalid shaft or load")
    moment = pi * d**4 / 64
    weight = pi * d * d / 4 * 7.85e-6 * 9.80665
    across = 65.85
    rise = 20.0
    b = hypot(across, rise)
    right = BEARINGS - CONTACT

    def displacement(x):
        z = beam(
            x,
            [(CONTACT, clamp), (right, clamp), (PULLEY, belt * rise / b)],
            BEARINGS,
            E * moment,
            weight,
        )
        y = beam(x, [(PULLEY, belt * across / b)], BEARINGS, E * moment)
        return {"down_mm": z, "rear_mm": y}

    # Each nip takes half the tangential load, far roller sees the full
    # intervening shaft length. J = 2I for a circular shaft.
    twist = (feed_force / 2) * 8.3 * 286 / (G * 2 * moment)
    return {
        "diameter_mm": d,
        "preload_n": clamp,
        "belt_resultant_n": belt,
        "left": displacement(CONTACT),
        "middle": displacement(BEARINGS / 2),
        "right": displacement(right),
        "twist_delta_mm": 8.3 * twist,
    }


def study():
    return [shaft(d, n) for d in (8.0, 10.0) for n in (5.0, 10.0, 20.0)]


if __name__ == "__main__":
    print(json.dumps(study(), indent=2))
