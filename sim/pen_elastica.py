"""Quasistatic inextensible elastic strip with gravity, fixed tangents and a floor."""

from dataclasses import dataclass
from math import pi

import numpy as np
from pen_lead import Loop
from scipy.optimize import minimize


@dataclass
class Shape:
    x: np.ndarray
    z: np.ndarray
    radius: float
    energy: float


def solve(loop, x, n=96):
    lower, _ = loop.legs(x)
    ds = loop.length / n
    s = (np.arange(n) + 0.5) * ds
    load = loop.kg_per_m * 9.81 * ds * (loop.length - s)
    scale = loop.rigidity / ds
    weight = load / scale

    def angles(q):
        return np.r_[0.0, q, pi]

    def energy(q):
        a = angles(q)
        return 0.5 * np.sum(np.diff(a) ** 2) + weight @ np.sin(a)

    def grad(q):
        return -np.diff(angles(q), 2) + weight[1:-1] * np.cos(q)

    def end(q):
        a = angles(q)
        return np.array(
            [
                -np.cos(a).sum() - (x + loop.moving - loop.fixed) / ds,
                np.sin(a).sum() - 2 * loop.radius / ds,
            ]
        )

    def end_grad(q):
        return np.stack((np.sin(q), np.cos(q)))

    def floor(q):
        return np.cumsum(np.sin(q)) + 0.0001 / ds

    triangle = np.tri(n - 2)

    def floor_grad(q):
        return triangle * np.cos(q)

    init = np.clip((s[1:-1] - lower) / loop.radius, 0, pi)
    opt = minimize(
        energy,
        init,
        method="SLSQP",
        jac=grad,
        constraints=[
            {"type": "eq", "fun": end, "jac": end_grad},
            {"type": "ineq", "fun": floor, "jac": floor_grad},
        ],
        options={"ftol": 1e-10, "maxiter": 500},
    )
    if not opt.success or max(abs(end(opt.x))) > 1e-6 or min(floor(opt.x)) < -1e-6:
        raise RuntimeError(opt.message)
    a = angles(opt.x)
    return Shape(
        loop.fixed - ds * np.r_[0, np.cumsum(np.cos(a))],
        ds * np.r_[0, np.cumsum(np.sin(a))],
        ds / max(abs(np.diff(a))),
        opt.fun * scale,
    )


def study():
    import json
    from pathlib import Path

    out = Path(__file__).resolve().parents[1] / "docs"
    result = []
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 490">',
        '<rect width="960" height="490" fill="#f8f6f0"/>',
        '<g font-family="sans-serif" fill="#243641"><text x="34" y="40" font-weight="bold" font-size="23">How the pen lead bends under its own weight</text>',
        '<text x="34" y="67" font-size="16">0.40 mm backing trial  ·  dashed line shows the moving clamp height</text>',
    ]
    for t in [0.3, 0.35, 0.4, 0.45, 0.5]:
        h = Loop(thickness=t / 1000)
        positions = np.linspace(-0.132, 0.130, 27)
        samples = [solve(h, x) for x in positions]
        energy = [p.energy for p in samples]
        index = int(np.argmax([p.z.max() for p in samples]))
        fine = [
            solve(h, x, 160) for x in [positions[0], positions[index], positions[-1]]
        ]
        subset = [samples[0], samples[index], samples[-1]]
        result.append(
            {
                "mm": t,
                "peak_rise": max(p.z.max() for p in samples) * 1000,
                "leftmost": min(p.x.min() for p in samples) * 1000,
                "min_radius": min(p.radius for p in samples) * 1000,
                "strain_percent": 50 * h.thickness / min(p.radius for p in samples),
                "force_mN": max(abs(np.diff(energy) / np.diff(positions))) * 1000,
                "refinement_peak_mm": 1000
                * max(abs(a.z.max() - b.z.max()) for a, b in zip(fine, subset)),
            }
        )
        if t == 0.4:
            for i, (p, x) in enumerate(
                zip(subset, [positions[0], positions[index], positions[-1]])
            ):
                y = 199 + 126 * i
                points = " ".join(
                    f"{550 + 1550 * u:.1f},{y - 1550 * v:.1f}" for u, v in zip(p.x, p.z)
                )
                svg.append(
                    f'<text x="34" y="{y - 38}" font-size="17" font-weight="bold">X {1000 * x:+.1f} mm</text><text x="34" y="{y - 15}" font-size="15">R min {p.radius * 1000:.1f} mm</text><path stroke="#adb5b5" stroke-dasharray="6 4" d="M292 {y - 59}h520"/><path stroke="#243641" stroke-width="4" d="M300 {y + 4}h500"/><polyline points="{points}" fill="none" stroke="#d65421" stroke-width="4"/><circle cx="581" cy="{y}" r="6" fill="#243641"/><circle cx="{550 + 1550 * p.x[-1]}" cy="{y - 59}" r="6" fill="#139387"/><text x="830" y="{y - 30}" font-size="16">{p.z.max() * 1000:.1f} mm</text><text x="830" y="{y - 10}" font-size="14">peak rise</text>'
                )
    svg.append("</g></svg>")
    (out / "pen-lead.svg").write_text("\n".join(svg) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    study()
