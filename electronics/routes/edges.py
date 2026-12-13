"""Screen the estimated branch capacitance and switch isolation sensitivity.

Values are in pF, ns, mm and ohms. The piecewise switch is a sensitivity
experiment, not a fitted TCA9548A component model.
"""

from math import isfinite, log

from .drawing import LENGTHS, NAMES, wiring

R = 2222.0
TRUNK = 150


def rise(root, leaf, split):
    """Ideal equalisation up to split, then independent charging to 70%."""
    if not all(isfinite(v) and v > 0 for v in (root, leaf)) or not 0.3 <= split <= 0.7:
        raise ValueError("invalid capacitances or split")
    joint = 0.5 * R * (root + leaf) * log(0.7 / (1 - split)) / 1000
    return tuple(joint + R * c * log((1 - split) / 0.3) / 1000 for c in (root, leaf))


def screen(length, pf_m, extra=0):
    if (
        not all(isfinite(v) and v > 0 for v in (length, pf_m))
        or not isfinite(extra)
        or extra < 0
    ):
        raise ValueError("invalid length or capacitance")
    root = 55 + TRUNK * pf_m / 1000
    leaf = 25 + length * pf_m / 1000 + extra
    result = wiring(TRUNK / 1000, length / 1000, pf_m=pf_m, leaf_pf=25 + extra)
    paired = result["selected_high_1pct_ns"]
    # 30% and 70% also bound every intermediate split for this model.
    cases = [rise(root, leaf, fraction) for fraction in (0.3, 0.5, 0.6, 0.7)]
    return paired, max(t[0] for t in cases), max(t[1] for t in cases)


def allowance(length, extra=0):
    """Largest common pF/m meeting paired and separated-branch screens."""
    lo, hi = 0.0, 1000.0
    for _ in range(50):
        mid = (lo + hi) / 2
        paired, trunk, branch = screen(length, mid, extra)
        if max(paired, branch) <= 120 and trunk <= 300:
            lo = mid
        else:
            hi = mid
    return lo


if __name__ == "__main__":
    for name, length in zip(NAMES, LENGTHS, strict=True):
        print(name, length, "mm")
        for density in (100, 55, 50):
            print(
                f"  {density:3d} pF/m    paired %5.1f   root %5.1f   branch %5.1f ns"
                % screen(length, density)
            )
        print(
            f"  pF/m ceiling {allowance(length):.2f}    with +5 pF on leaf {allowance(length, 5):.2f}"
        )
