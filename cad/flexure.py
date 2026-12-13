"""Optional parallel leaf lift. Spring model in N and mm, with unbonded zero-shim CAD."""

import json
from functools import lru_cache
from math import pi

import cadquery as cq
import numpy as np
from case import cabinet_frame
from motion import carriage, collar, gantry, moving
from rig import OUT, block, check
from scipy.integrate import solve_bvp
from verify import check_stl

WIDTH = 12.7
THICK = 0.05
FIX = 26.0
FREE = 4.0
SPAN = FIX - FREE
LOW = 71.0
HIGH = 83.5
BOND = 5.0
DEST = OUT / "flexure"


@lru_cache(maxsize=256)
def solve(lift, thickness=THICK, span=SPAN, E=193000.0):
    """Clamped-guided inextensible elastica, zero imposed horizontal force."""
    if not (abs(lift) < 0.4 * span and thickness > 0 and E > 0):
        raise ValueError("outside trial range")
    EI = E * WIDTH * thickness**3 / 12

    def ode(s, y, p):
        angle, curve, _, _ = y
        return np.array(
            [curve, -p[0] * np.cos(angle) / EI, np.cos(angle), np.sin(angle)]
        )

    def bc(a, b, p):
        return np.array([a[0], a[2], a[3], b[0], b[3] - lift])

    s = np.linspace(0, span, 29)
    u = s / span
    starts = np.array(
        [
            6 * lift / span * u * (1 - u),
            6 * lift / span**2 * (1 - 2 * u),
            s,
            lift * u * u * (3 - 2 * u),
        ]
    )
    r = solve_bvp(ode, bc, s, starts, p=[12 * EI * lift / span**3], tol=1e-7)
    if not r.success:
        raise ValueError(r.message)
    return r


def analysis(lift, thickness=THICK, span=SPAN, E=193000.0):
    r = solve(lift, thickness, span, E)
    k = abs(r.y[1]).max()
    EI = E * WIDTH * thickness**3 / 12
    return {
        "rise_mm": float(lift),
        "shift_mm": float(span - r.y[2, -1]),
        "pair_force_n": float(2 * r.p[0]),
        "root_stress_mpa": float(k * E * thickness / 2),
        "end_moment_nmm": float(k * EI),
        "clamped_euler_n": 4 * pi**2 * EI / span**2,
        "pinned_euler_n": pi**2 * EI / span**2,
    }


def spring(z, lift):
    r = solve(lift)
    _, _, run, up = r.sol(np.linspace(0, SPAN, 23))
    # Use a polygonal midline for the CAD illustration. Exact curvature and
    # reaction are evaluated on the independent adaptive mesh.
    path = [(FIX + BOND, z), *zip(FIX - run, z + up), (FIX - run[-1] - BOND, z + lift)]
    pts = [(float(y), float(h - THICK / 2)) for y, h in path]
    pts += [(float(y), float(h + THICK / 2)) for y, h in reversed(path)]
    return (
        cq.Workplane("YZ", origin=(-WIDTH / 2, 0, 0))
        .polyline(pts)
        .close()
        .extrude(WIDTH)
    )


def bracket():
    fixed = carriage().cut(block(0, 2, 78, 20.5, 58, 18))
    return fixed.union(block(0, 28.5, (HIGH + LOW) / 2, 13.5, 5, HIGH - LOW))


def grip(d):
    tab = block(0, 0.75, (HIGH + LOW) / 2, 13.5, 6.5, HIGH - LOW)
    return collar(d).union(tab)


def module(x=0, lift=0, d=10):
    parts = moving(x, lift, d)
    shift = analysis(lift)["shift_mm"]
    for name in ["barrel", "nib"]:
        parts[name] = (parts[name][0].translate((0, shift, 0)), "gold", False)
    parts["adapter"] = (grip(d).translate((x, shift, lift)), "blue", True)
    parts["carriage"] = (bracket().translate((x, 0, 0)), "blue", True)
    for name, z in [("top", HIGH + THICK / 2), ("bottom", LOW - THICK / 2)]:
        parts[name] = (spring(z, lift).translate((x, 0, 0)), "grey", False)
    return parts


def export():
    DEST.mkdir(parents=True, exist_ok=True)
    fixed = cabinet_frame()
    del fixed["insert"]
    fixed.update(gantry())
    for lift in (0.0, 1.0, 2.0, 3.0, 4.0):
        parts = module(-132, lift, 12)
        check({**fixed, **parts})
        print(analysis(lift), flush=True)
    for x in (0, 130):
        for z in (0.0, 4.0):
            check({**fixed, **module(x, z, 12)})
    for lift in (0.0, 4.0):
        model = cq.Assembly(name="Flexure")
        parts = module(0, lift, 10)
        for name, (p, _, _) in parts.items():
            model.add(p, name=name)
        path = DEST / f"lift_{int(lift)}.step"
        model.export(str(path))
        read = cq.importers.importStep(str(path)).solids().vals()
        if len(read) != len(parts) or not all(s.isValid() for s in read):
            raise ValueError(path)
    for name, p in [("bracket", bracket()), ("grip_10", grip(10))]:
        b = p.val().BoundingBox()
        path = DEST / f"{name}.stl"
        cq.exporters.export(
            p.translate((-b.xmin, -b.ymin, -b.zmin)), str(path), tolerance=0.02
        )
        check_stl(path)
    result = {
        str(t): [analysis(z, t) for z in (0, 0.1, 0.5, 1, 2, 3, 4)]
        for t in (0.04, 0.05, 0.06)
    }
    (DEST / "spring.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    export()
