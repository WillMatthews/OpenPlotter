"""Grid calibration and frame-only pen measurements in paper coordinates."""

from dataclasses import dataclass

import numpy as np
from scipy import ndimage, optimize

from sim import witness

# mm from nominal centre, right and down. Last asymmetric key checks orientation.
GRID = np.array(
    [
        (x, y)
        for y in range(-75, 76, 25)
        for x in (-134, -99, -66, -33, 0, 33, 66, 99, 134)
    ]
    + [(-134, -94), (134, -94), (134, 94), (-134, 94), (-82.5, -62.5)],
    float,
)
CHECK = np.array(
    [((j // 9 + j % 9) % 3 == 1) if j < 63 else j == 67 for j in range(len(GRID))]
)
CORNERS = np.array([(-125, 94.5), (125, 94.5), (125, -85.5), (-125, -85.5)])
NAMES = "ABCD"
RADIUS = 1.5


def field_scale(im, field):
    if (
        not np.isfinite(field)
        or not 315 <= field <= 450
        or im.width / field < 5
        or im.height / im.width * field < 212
    ):
        raise ValueError(
            "need a landscape grid view covering 315–450 mm wide and at least 212 mm high at ≥5 px/mm"
        )
    return im.width / field


def warp(points, h):
    return (points @ h[:2, :2].T + h[:2, 2]) / (points @ h[2, :2] + h[2, 2])[..., None]


def distort(q, k):
    r2 = np.sum(q * q, axis=-1, keepdims=True)
    return q * (1 + r2 * (k[0] + k[1] * r2))


def undistort(px, size, k):
    c = np.asarray(size) / 2
    q = (np.asarray(px) - c) / c[0]
    u = q.copy()
    for _ in range(18):
        u += q - distort(u, k)
    if not np.isfinite(u).all() or np.max(abs(distort(u, k) - q)) > 1e-8:
        raise ValueError("radial correction failed")
    return c + u * c[0]


@dataclass
class Map:
    size: tuple
    h: np.ndarray
    k: np.ndarray

    def forward(self, xy):
        c = np.array(self.size) / 2
        return c + c[0] * distort(warp(xy / 150, self.h), self.k)

    def inverse(self, uv):
        c = np.array(self.size) / 2
        q = (undistort(uv, self.size, self.k) - c) / c[0]
        return warp(q, np.linalg.inv(self.h)) * 150


def seed(im, scale):
    """Find outer four discs on a reduced copy, then refine on full pixels."""
    ratio = 3 / scale
    small = im.resize(tuple(round(i * ratio) for i in im.size))
    a = np.asarray(small)
    white = np.percentile(a, 75)
    mask = a < white * 0.58
    labels, _ = ndimage.label(mask)
    centres = []
    for j, (sy, sx) in enumerate(ndimage.find_objects(labels), 1):
        dx, dy = sx.stop - sx.start, sy.stop - sy.start
        if not 6 <= min(dx, dy) <= max(dx, dy) <= 13:
            continue
        if not 0.56 < np.mean(labels[sy, sx] == j) < 0.96:
            continue
        centres.append([(sx.start + sx.stop) / 2, (sy.start + sy.stop) / 2])
    if len(centres) < 4:
        raise ValueError("grid corners missing")
    pts = np.array(centres) * np.array(im.size) / small.size
    corners = GRID[63:67]
    rough = np.array(im.size) / 2 + scale * corners
    errs = np.linalg.norm(rough[:, None] - pts, axis=2)
    if errs.min(axis=1).max() > scale * 15:
        raise ValueError("centre the grid and check --field-mm")
    uv = pts[errs.argmin(axis=1)]
    # Bilinear initialization is sufficient for the small spot windows.
    w = np.prod((1 + GRID[:, None] / corners) * 0.5, axis=-1)
    return w @ uv


def grid(im, field=372, span=(268, 150)):
    scale = field_scale(im, field)
    centre = seed(im, scale)
    dots = np.array(
        [
            witness.spot(im, x, y, scale, RADIUS, f"grid {i}")
            for i, (x, y) in enumerate(centre)
        ]
    )
    ratio = np.array(span) / [268, 150]
    if not np.isfinite(ratio).all() or np.max(abs(ratio - 1)) > 0.015:
        raise ValueError("verify the printed 268 × 150 mm spans")
    known = GRID * ratio

    def camera(p):
        return Map(im.size, np.r_[p[:8], 1].reshape(3, 3), p[8:])

    def residual(p):
        return ((camera(p).forward(known[~CHECK]) - dots[~CHECK]) / scale).ravel()

    guess = 300 / field
    result = optimize.least_squares(
        residual, [guess, 0, 0, 0, guess, 0, 0, 0, 0, 0], max_nfev=100
    )
    optic = camera(result.x)
    if (
        not result.success
        or max(abs(optic.k)) > 0.095
        or np.linalg.norm(optic.h[2, :2]) > 0.14
    ):
        raise ValueError("grid fit too oblique or distorted")
    mapped = optic.inverse(dots)
    error = np.linalg.norm(mapped - known, axis=1)
    if error.max() > 0.12 or np.sqrt(np.mean(error[CHECK] ** 2)) > 0.055:
        raise ValueError(
            f"grid error {error.max():.3f} mm, check print, focus and flatness"
        )
    return optic, {
        "size_px": im.size,
        "k": optic.k.tolist(),
        "matrix": optic.h.tolist(),
        "span_mm": list(span),
        "centres_px": dots.tolist(),
        "residual_mm": (mapped - known).tolist(),
        "check_max_mm": float(error[CHECK].max()),
        "check_rms_mm": float(np.sqrt(np.mean(error[CHECK] ** 2))),
    }


def line(im, optic, a, b):
    axis = int(a[0] == b[0])
    along = np.arange(min(a[axis], b[axis]) + 6, max(a[axis], b[axis]) - 5)
    offsets = np.arange(-4.0, 4.001, 0.05)
    probe = np.empty((len(along), len(offsets), 2))
    probe[:, :, axis] = along[:, None]
    probe[:, :, 1 - axis] = a[1 - axis] + offsets
    pixels = optic.forward(probe)
    if (pixels < 2).any() or (pixels > np.array(im.size) - 2).any():
        raise ValueError("pen line outside image")
    vals = ndimage.map_coordinates(
        np.asarray(im),
        np.moveaxis(pixels[:, :, ::-1] - 0.5, 2, 0),
        order=1,
        output=float,
    )
    shade = np.percentile(vals, 85, axis=1)[:, None] - vals
    contrast = shade.max(axis=1)
    dark = shade > contrast[:, None] * 0.45
    runs = np.sum(np.diff(dark.astype(int), axis=1) > 0, axis=1)
    good = (
        (contrast > 80)
        & (runs == 1)
        & (dark.sum(axis=1) <= 24)
        & (dark.sum(axis=1) >= 3)
        & (~dark[:, :10].any(axis=1))
        & (~dark[:, -10:].any(axis=1))
    )
    if not good.all():
        raise ValueError(
            f"weak, split or missing pen stroke in {(~good).sum()} profiles"
        )
    peak = np.argmax(shade, axis=1)
    weights = np.maximum(shade - 6, 0) * (
        abs(np.arange(len(offsets)) - peak[:, None]) < 18
    )
    shift = weights @ offsets / weights.sum(axis=1)
    cross = a[1 - axis] + shift
    m, c = np.polyfit(along, cross, 1)
    residual = cross - (along * m + c)
    if np.max(abs(residual)) > 0.35:
        raise ValueError("excess line bow or stray ink")
    eq = [-m, 1] if axis == 0 else [1, -m]
    points = np.column_stack((along, cross))[:, :: 1 if axis == 0 else -1]
    return [*eq, c], {
        "profiles_mm": points.tolist(),
        "max_bow_mm": float(np.max(abs(residual))),
        "rms_mm": float(np.sqrt(np.mean(residual**2))),
    }


def frame(im, optic):
    # Intersect fitted pen centrelines. Never include them in the calibration.
    lines = {}
    eq = []
    for i, a in enumerate(CORNERS):
        key = NAMES[i] + NAMES[(i + 1) % 4]
        co, lines[key] = line(im, optic, a, CORNERS[(i + 1) % 4])
        eq.append(co)
    eq = np.array(eq)
    p = np.array(
        [np.linalg.solve(eq[[i - 1, i], :2], eq[[i - 1, i], 2]) for i in range(4)]
    )
    spans = {
        name: float(np.linalg.norm(p[NAMES.index(name[0])] - p[NAMES.index(name[1])]))
        for name in ("AB", "DC", "AD", "BC", "AC", "BD")
    }
    return {
        "corners_mm": p.tolist(),
        "shift_mm": (p - CORNERS).tolist(),
        "length_mm": spans,
        "diagonal_difference_mm": abs(spans["AC"] - spans["BD"]),
        "lines": lines,
    }


def limits(pen, bound=None):
    """Conditional bounds, assuming a radial error bound on every fitted corner."""
    if bound is not None and (not np.isfinite(bound) or bound <= 0):
        raise ValueError("corner bound must be positive")
    rows = {}
    for key, target in [
        ("AB", 250),
        ("DC", 250),
        ("AD", 180),
        ("BC", 180),
        ("diagonal_difference", 0),
    ]:
        diag = target == 0
        error = (
            pen["diagonal_difference_mm"]
            if diag
            else abs(pen["length_mm"][key] - target)
        )
        tolerance = 0.30 if diag else 0.20
        margin = None if bound is None else bound * (4 if diag else 2)
        verdict = "unverified"
        if margin is not None:
            verdict = (
                "within bound"
                if error + margin <= tolerance
                else "outside bound"
                if error - margin > tolerance
                else "unresolved"
            )
        rows[key] = {
            "error_mm": error,
            "allowance_mm": margin,
            "limit_mm": tolerance,
            "conditional": verdict,
        }
    return rows
