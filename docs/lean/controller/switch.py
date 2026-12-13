"""Worst corners for the NC home switch. No GPIO access."""

import math
from itertools import product


def home(upper=4700, lower=330, cap=100e-9):
    rows = []
    for supply, a, b, c, wire, leak, offset in product(
        (3.0, 3.6),
        (0.99, 1.01),
        (0.99, 1.01),
        (0.7, 1.2),
        (0.0, 50.0),
        (-5e-6, 5e-6),
        (-0.1, 0.1),
    ):
        r = upper * a
        s = lower * b + wire
        capacitance = cap * c
        opened = supply + leak * r
        shut = (s * opened + r * offset) / (s + r)
        low = 0.25 * supply
        high = 0.75 * supply
        if not -0.3 < shut < low < high < opened < supply + 0.3:
            raise ValueError("GPIO outside guaranteed states")

        # Crossing times for a rail step starting at the opposite steady state.
        rise_delay = capacitance * r
        fall_delay = rise_delay * s / (r + s)

        rows.append(
            (
                low - shut,
                opened - high,
                rise_delay * math.log((opened - shut) / (opened - low)) * 1e6,
                rise_delay * math.log((opened - shut) / (opened - high)) * 1e6,
                fall_delay * math.log((opened - shut) / (low - shut)) * 1e6,
            )
        )
    return tuple(
        f(t) for f, t in zip((min, min, min, max, max), zip(*rows), strict=True)
    )


if __name__ == "__main__":
    print(
        "Low and high margins (V), earliest VIL crossing on release, latest VIH crossing on release and latest VIL on closure (µs)"
    )
    for lower in (1000, 330):
        print(lower, *[round(x, 4) for x in home(lower=lower)])
    low, high, glitch, up, down = home()
    if low < 0.4 or high < 0.7 or glitch < 30 or up > 1000 or down > 180:
        raise ValueError("review switch margin")
