"""Lévy series for self-weight of a thin, side-supported rectangular pane."""

from math import cos, exp, pi, radians, sin

import numpy as np

from cad.glazing.sag import ANGLE, DENSITY, NORMAL, ORIGINAL, RAISED, G


def basis(t, length, derivative=0):
    """1 and four homogeneous modes in dimensionless depth t = alpha*y."""
    d = derivative
    left = exp(-t) * (-1) ** d
    right = exp(t - length)
    return np.array(
        [int(d == 0), left, (t - d) * left, right, (length - t - d) * right]
    )


def row(t, length, order, nu):
    return basis(t, length, order) - (nu if order == 2 else 2 - nu) * basis(
        t, length, order - 2
    )


def amplitudes(length, nu, hinge):
    bc = np.array(
        [
            row(0, length, 2, nu),
            basis(0, length) if hinge else row(0, length, 3, nu),
            row(length, length, 2, nu),
            row(length, length, 3, nu),
        ]
    )
    return np.r_[1, np.linalg.solve(bc[:, 1:], -bc[:, 0])]


def profile(
    seat, steps, hinge=False, thickness=3, modulus=3210, nu=0.35, terms=16, x=0
):
    # Side rests at x = ±span/2. Depth starts at rear. Deflection positive inward.
    D = modulus * thickness**3 / (12 * (1 - nu**2))
    load = DENSITY * G * thickness * NORMAL
    out = np.zeros(len(steps))
    for n in range(1, 2 * terms, 2):
        alpha = n * pi / seat.span
        length = alpha * seat.depth
        mode = amplitudes(length, nu, hinge)
        c = 4 * load * sin(alpha * (x + seat.span / 2)) / (n * pi * D * alpha**4)
        out += c * np.array([basis(alpha * t, length) @ mode for t in steps])
    return out


def report():
    theta = radians(ANGLE)
    link = (110 - 28.5) * cos(theta) + (112 - 98) * sin(theta)
    for seat, hinge, rear in (
        (ORIGINAL, False, 0),
        (ORIGINAL, True, 0),
        (RAISED, False, 1.5),
    ):
        pts = [0, seat.depth / 2, link - rear, seat.depth]
        sag = profile(seat, pts, hinge)
        print(
            seat.name,
            "rear supported" if hinge else "rear free",
            "depth",
            np.round(pts, 3),
            "sag",
            sag.round(4),
            "gap",
            round(0.963 + seat.rise - sag[2], 4),
        )


if __name__ == "__main__":
    report()
