"""First-order photometry for the registration slots. No physical calibration."""

from dataclasses import dataclass
from math import ceil, pi

import numpy as np

from firmware.transport_control import REGISTER, SKEW_WINDOW

# Units are mm, microamps and milliseconds.
SPEED = 0.020
THRESHOLD = 110 + 2.2e3 / 480
SOURCE = 0.84
SENSITIVITY = 450


@dataclass(frozen=True)
class Spot:
    travel: np.ndarray
    current: np.ndarray

    def trip(self, reflectance=0.7, gain=1.0, threshold=THRESHOLD, leak=0):
        if not all(
            np.isfinite(x) for x in (reflectance, gain, threshold, leak)
        ) or not (0 < reflectance <= 1 and gain > 0 and 0 <= leak < threshold):
            raise ValueError("invalid optical trial or already active with no paper")
        level = (threshold - leak) / (reflectance * gain)
        if level >= self.current[-1]:
            return None
        return float(np.interp(level, self.current, self.travel))


def spot(width=4.0, gap=2.95, separation=3.6, n=400):
    """Integrate over an 8 mm wide ideal aperture at paper level.

    y is distance of travel from the optical centre. A symmetric spot lets
    the integral grow as the paper edge moves towards the operator.
    """
    if not (0 < width <= 4 and gap > 0 and 0 < separation < 8 and n >= 10):
        raise ValueError("invalid aperture or geometry")
    edges = np.linspace(-width / 2, width / 2, n + 1)
    x = (np.arange(n) + 0.5) * 8 / n - 4
    y = (edges[1:] + edges[:-1])[:, None] / 2

    def leg(offset):
        return gap**2 / ((x - offset) ** 2 + y**2 + gap**2) ** 2

    received = leg(separation / 2) * leg(-separation / 2)
    # The source-to-patch term includes source and incident cosines.
    # The return includes projected patch area and detector angular response.
    factor = 100 * SOURCE * SENSITIVITY / pi * 8 * width / (n * n)
    return Spot(edges, np.r_[0.0, np.cumsum(received.sum(axis=1)) * factor])


def edge_pair(
    left, right, skew=0, scan=2, phase=0, coast=0.05, cpr=4096, encoder_phase=0
):
    """Positive skew means right edge reaches centre later. Input offset in mm."""
    if (
        cpr not in (256, 4096)
        or scan not in (1, 2)
        or not 0 <= phase < scan
        or not 0 <= encoder_phase < 1
        or coast < 0
    ):
        raise ValueError("invalid timing or coast")
    if left is None or right is None:
        return {"result": "missing"}
    if not all(np.isfinite(v) for v in (left, right, skew, coast)):
        raise ValueError("invalid edge")

    def when(x):
        return ceil((x / SPEED - phase) / scan) * scan + phase

    first, second = when(left - skew / 2), when(right + skew / 2)
    if abs(first - second) > SKEW_WINDOW:
        return {"result": "skew", "difference_ms": second - first}
    distance = 20 * pi * (REGISTER * cpr / 256 - encoder_phase) / cpr
    stopped = (
        min(first, second) + 4 + ceil(distance / SPEED / scan) * scan
    ) * SPEED + coast
    return {
        "result": "accepted",
        "difference_ms": second - first,
        "error_mm": stopped - 22,
    }


def sensitivity(width, reflectance=0.7):
    field = spot(width)
    results = []
    for a in (0.8, 0.9, 1.0, 1.1, 1.2):
        for b in (0.8, 0.9, 1.0, 1.1, 1.2):
            left, right = (field.trip(reflectance, g) for g in (a, b))
            for phase in (0, 0.5, 1.0, 1.5):
                for skew in (0, 0.32):
                    sample = edge_pair(left, right, skew, phase=phase)
                    results.append((skew, sample["result"], sample.get("error_mm")))
    accepted = [err for skew, state, err in results if not skew and state == "accepted"]
    return {
        "straight_pass": len(accepted),
        "skew_pass": sum(
            skew != 0 and state == "accepted" for skew, state, _ in results
        ),
        "straight_error_range": (min(accepted), max(accepted)) if accepted else None,
    }


def main():
    for width in (4, 2, 1.2, 0.8):
        field = spot(width)
        print(width, "mm", round(field.current[-1] * 0.7, 2), "uA")
        for g in (0.25, 0.8, 1, 1.2, 3):
            print(g, field.trip(gain=g))
        print(sensitivity(width))
    print("convergence", spot().trip(), spot(n=800).trip())


if __name__ == "__main__":
    main()
