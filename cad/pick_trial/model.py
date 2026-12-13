"""Small-deflection station, end-loaded flexible strip, SI-derived N and mm."""

from dataclasses import dataclass
from math import hypot, isfinite

ROOT_Y = 245.6
ROOT_Z = 215
HEIGHT = 78
TIP = 7
WIDTH = 12.7
THICK = 0.3
R = 12
PAD = 3.35
SLOPE = 0.2 / 17.5
LEAN = 0.1016
G = 0.00980665  # N/g


@dataclass(frozen=True)
class Leaf:
    e: float = 200000
    t: float = THICK
    b: float = WIDTH
    lean: float = LEAN
    length: float = HEIGHT

    def __post_init__(self):
        if (
            not all(isfinite(v) and v > 0 for v in vars(self).values())
            or self.length <= TIP
        ):
            raise ValueError("leaf")

    @property
    def ei(self):
        return self.e * self.b * self.t**3 / 12

    def bend(self, u, force):
        # Rigid final 7 mm including the bonded shoe.
        m = min(u, self.length - TIP)
        p = force * m * (self.length - m / 2) / self.ei
        y = force * m * m * (3 * self.length - m) / (6 * self.ei) + (u - m) * p
        return ROOT_Y - self.lean * u + y, p - self.lean

    def at(self, face, slope=0):
        if not isfinite(face + slope):
            raise ValueError("pose")
        rate = 3 * self.ei / (self.length**3 - TIP**3)
        force = 0
        for _ in range(10):
            y, p = self.bend(self.length, force)
            # Normal distance of the curved shoe centre from the sheet.
            dist = (y - face + (R - PAD) * (1 + p * slope) / hypot(1, p)) / hypot(
                1, slope
            )
            force += rate * (R - dist)
        if force <= 0 or abs(dist - R) > 1e-7:
            raise ValueError("unloaded or invalid contact")
        return {
            "force": force,
            "rate": rate,
            "root_mpa": 6 * force * self.length / (self.b * self.t**2),
            "slope": p,
            "y": y,
        }


def station(n=10, t=0.10, park=False, card=0, leaf=Leaf()):
    if type(n) is not int or not 0 <= n <= 10 or t <= 0 or card < 0:
        raise ValueError("pack")
    slope = SLOPE if park else 0
    return leaf.at(240 - 17.5 * slope + (n * t + card) * hypot(1, slope), slope)


def check_pack(
    gap=0.14,
    thin=0.10,
    thick=0.10,
    error=0.01,
    relief=0.20,
    loss=0.08,
    runout=0.04,
    mu_roll=1,
    mu_page=0.25,
    mu_rest=0.20,
    drag=0.06,
    n=10,
    leaf=Leaf(),
):
    """Necessary screens only. Active stock vertical. Ignore gravity as assistance."""
    if (
        not all(isfinite(v) and v >= 0 for k, v in locals().items() if k != "leaf")
        or thin <= 0
        or thin > thick
        or not 1 <= n <= 10
    ):
        raise ValueError("input")
    active = 2 * station(n, thin, False, leaf=leaf)["force"]
    hold = 2 * station(n, thin, True, leaf=leaf)["force"]
    # Parked sheet rests on two fixed materials once only the final page remains.
    margins = {
        "one_mm": gap - error - thick,
        "two_mm": 2 * thin - gap - error - 0.5 * SLOPE,
        "takeover_mm": relief - loss - runout,
        "hold_n": 2 * mu_rest * hold - G * 4.9896,
        "pull_n": active * (mu_roll - mu_page) - drag,
    }
    return margins, [k for k, v in margins.items() if v <= 0]


def corrected_force(read_g, pad_g, blade_g):
    """Spring faces down. blade_g is only active length to end of shoe."""
    if not all(isfinite(v) and v > 0 for v in (read_g, pad_g, blade_g)):
        raise ValueError("weights")
    # Virtual work of uniform strip weight under a unit tip force.
    span = HEIGHT + TIP
    test = Leaf()

    def disp(s):
        return test.bend(s, 1)[0] - test.bend(s, 0)[0]

    ratio = sum(disp((i + 0.5) * span / 256) for i in range(256)) / (256 * disp(HEIGHT))
    net = read_g - pad_g - blade_g * ratio
    if net <= 0:
        raise ValueError("no measured preload")
    return net * G


if __name__ == "__main__":
    for n in (1, 5, 10):
        for phase in ("park", "feed", "loading"):
            print(
                n,
                phase,
                station(n, park=phase == "park", card=1 if phase == "loading" else 0),
            )
    for inputs in (
        {},
        {"error": 0.05},
        {"relief": 0},
        {"mu_rest": 0.05},
        {"mu_roll": 0.40, "mu_page": 0.33},
    ):
        print(inputs, *check_pack(**inputs))


def screen_pair(left, right):
    """Input is 3 repeats of (single, full, single) corrected N, per station."""
    faults = set()
    for name, trials in (("left", left), ("right", right)):
        if len(trials) != 3:
            raise ValueError("missing cycles")
        for cycle in trials:
            if len(cycle) != 3 or not all(isfinite(f) and f > 0 for f in cycle):
                raise ValueError("invalid cycle")
            start, full, end = cycle
            if min(cycle) < 0.18 or max(cycle) > 0.27:
                faults.add(name + " load")
            if not 0.02 <= full - (start + end) / 2 <= 0.05:
                faults.add(name + " rate")
            if abs(start - end) > 0.015:
                faults.add(name + " hysteresis")
        for seq in zip(*trials):
            if max(seq) - min(seq) > 0.015:
                faults.add(name + " drift")
    for a, b in zip(left, right):
        if any(abs(x - y) > 0.02 for x, y in zip(a, b)):
            faults.add("imbalance")
    return sorted(faults)


def rail_sag(load, span=301, depth=20, height=5, modulus=69000):
    """Midspan, simple supports, all force at centre. Unnotched comparison only."""
    return load * span**3 / (48 * modulus * (height * depth**3 / 12))
