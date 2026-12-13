"""Gravity sag screens for the output wings. SI internally, external mm."""

import json
from dataclasses import asdict, dataclass
from functools import lru_cache

import numpy as np
from scipy import sparse
from scipy.integrate import solve_bvp
from scipy.optimize import brentq, minimize_scalar
from scipy.sparse.linalg import spsolve


@dataclass(frozen=True)
class Stock:
    gsm: float = 80
    thickness: float = 0.103
    ex: float = 4.6  # GPa
    ey: float = 1.8
    shear: float = 1.0  # assumed GPa
    nu: float = 0.25  # major Poisson ratio for MD along x

    def rigidity(self):
        c = 1e9 * (self.thickness / 1000) ** 3 / 12
        d = c / (1 - self.nu**2 * self.ey / self.ex)
        return self.ex * d, self.ey * d, self.nu * self.ey * d, self.shear * c

    @property
    def weight(self):
        return self.gsm * 0.00980665


def plate(span=192, extension=167, stock=Stock(), nx=48, ny=32, root=True):
    """Linear orthotropic Kirchhoff grillage on a uniform grid."""
    dx, dy = span / 1000 / nx, extension / 1000 / ny

    def operators(n, h):
        W = np.ones(n + 1) * h
        W[[0, -1]] *= 0.5
        curvature = (
            sparse.diags([1.0, -2.0, 1.0], [0, 1, 2], shape=(n - 1, n + 1)) / h**2
        )
        # Pad unsupported edge curvatures with zeros.
        pad = sparse.eye(n + 1, n - 1, k=-1)
        gradient = sparse.diags([-1.0, 1.0], [0, 1], shape=(n, n + 1)) / h
        return W, pad @ curvature, gradient

    wx, xx, x = operators(nx, dx)
    wy, yy, y = operators(ny, dy)
    weights = np.kron(wy, wx)
    w = sparse.diags(weights)
    a = sparse.kron(sparse.eye(ny + 1), xx, format="csr")
    b = sparse.kron(yy, sparse.eye(nx + 1), format="csr")
    g = sparse.kron(y, x, format="csr")
    d1, d2, d12, d66 = stock.rigidity()
    k = (
        a.T @ w @ (d1 * a + d12 * b)
        + b.T @ w @ (d2 * b + d12 * a)
        + 4 * d66 * dx * dy * (g.T @ g)
    )
    free = np.ones((ny + 1, nx + 1), bool)
    free[:, [0, -1]] = False
    if root:
        free[:2, :] = False
    mask = free.ravel()
    z = np.zeros_like(weights)
    z[mask] = spsolve(k.tocsr()[mask][:, mask], stock.weight * weights[mask])
    field = z.reshape(free.shape)
    slopes = np.gradient(field, dy, dx)
    return {
        "sag_mm": float(field.max() * 1000),
        "max_slope": float(np.hypot(*slopes).max()),
    }


@lru_cache(maxsize=512)
def arc(length, stock):
    """Symmetric strip: solve one half, centre to a moment-free support."""
    q = stock.weight
    d = stock.ex * 1e9 * (stock.thickness / 1000) ** 3 / 12

    def rhs(u, v):
        angle, curvature, _, _ = v
        return length * np.array(
            [
                curvature,
                -q * u * length * np.cos(angle) / d,
                np.cos(angle),
                np.sin(angle),
            ]
        )

    def boundary(a, b):
        return np.array([a[0], a[2], a[3], b[1]])

    u = np.linspace(0, 1, 40)
    initial = np.array([u, 1 - u, length * u, 0.03 * u**2])
    r = solve_bvp(rhs, boundary, u, initial, tol=1e-6)
    if not r.success:
        raise ValueError(r.message)
    return tuple(map(float, r.y[:, -1]))


@lru_cache(maxsize=32)
def limit(stock):
    # Continuation in arc length distinguishes loss of equilibrium from
    # failure of a boundary-value solver at the turning point.
    peak = minimize_scalar(
        lambda L: -arc(L, stock)[2],
        bounds=(0, 0.1485),
        method="bounded",
        options={"xatol": 1e-9},
    )
    if not peak.success:
        raise RuntimeError(peak.message)
    return float(peak.x), float(-2000 * peak.fun)


def strip(span=192, stock=Stock()):
    """First branch only. Ignore outboard weight, tension and friction."""
    length, maximum = limit(stock)
    out = {"max_span_mm": maximum, "sag_mm": None, "overlap_mm": None, "edge_deg": None}
    if span > maximum:
        return out
    half = span / 2000
    L = brentq(lambda t: arc(t, stock)[2] - half, half, length)
    angle, _, _, sag = arc(L, stock)
    return dict(
        out,
        sag_mm=sag * 1000,
        overlap_mm=148.5 - L * 1000,
        edge_deg=float(np.degrees(angle)),
    )


def study():
    results = []
    for name, s in [
        ("long", Stock()),
        ("short", Stock(ex=1.8, ey=4.6, nu=0.25 * 1.8 / 4.6)),
        ("soft", Stock(thickness=0.09, ex=1.8, ey=1.8)),
    ]:
        for span in (244, 192, 168, 144):
            results.append(
                {
                    "grain": name,
                    "stock": asdict(s),
                    "span": span,
                    "plot": plate(span, 167, s),
                    "release": strip(span, s),
                }
            )
    return results


if __name__ == "__main__":
    print(json.dumps(study(), indent=2))
