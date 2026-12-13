"""Optional hanging receiver study. Run from repo root with CAD + sim dependencies."""

import json
from math import hypot

import cadquery as cq
import numpy as np
from batch import covers
from case import cabinet_frame, on_bed
from feeder import LENGTH, REGISTER_Y, SHEETS, WIDTH, feeder
from motion import PEN_Y, gantry, moving
from rig import NIP, OUT, PAPER, block, check, round_x, tube
from scipy.integrate import cumulative_trapezoid, solve_bvp
from scipy.optimize import nnls
from transport import STROKE
from tray import EXIT_Y
from verify import check_stl

DEST = OUT / "basket"
A = -EXIT_Y
HOLD = 46
HOLD_GAP = 0.5
FLOOR = -390
RIM = -102
REAR, FRONT = 51, 202
FOLD_REAR, FOLD_FRONT = 71, 100
CHEEK = 165
CLEAR = 318
ACTIVE = LENGTH - REGISTER_Y + STROKE - A
RUNOUT = LENGTH - ACTIVE
STOP_SHORT = 0.5
Q = 80 * WIDTH * 9.81e-9  # N per mm
MID = NIP + PAPER / 2


def arm():
    """Flat side cheek, mounting tongue and links to two suspension rods."""
    arm = block(CHEEK, -57, 32, 8, 34, 96)
    arm = arm.union(block(CHEEK, -22, -14, 8, 36, 4))
    for y in (-12, -31):
        hole = cq.Workplane("XY", origin=(CHEEK, y, -17)).circle(1.65).extrude(7)
        sink = cq.Solid.makeCone(3.1, 1.65, 1.45, cq.Vector(CHEEK, y, -16))
        arm = arm.cut(hole).cut(sink)
    # Travel stop at the lower tangent. Keep slot open for shaft removal.
    z = NIP + PAPER + 8
    arm = arm.cut(round_x(CHEEK, EXIT_Y, z, 10, 8.4))
    arm = arm.cut(block(CHEEK, EXIT_Y, z + 11, 10, 8.4, 22))
    for y, z in [(-HOLD, NIP + PAPER + HOLD_GAP + 5), (EXIT_Y, NIP - 8)]:
        arm = arm.cut(round_x(CHEEK, y, z, 10, 4.25))
    for y, root in [(REAR, 51), (FRONT, 66)]:
        # A capsule around the link centreline.
        dy, dz = root - y, RIM + 7
        length = hypot(dy, dz)
        brace = block(CHEEK, 0, 0, 8, length, 16)
        brace = brace.rotate((0, 0, 0), (1, 0, 0), np.degrees(np.arctan2(dz, dy)))
        brace = brace.translate((0, -(root + y) / 2, (RIM - 7) / 2))
        arm = arm.union(brace).union(round_x(CHEEK, -y, RIM, 8, 16))
        arm = arm.cut(round_x(CHEEK, -y, RIM, 10, 4.3))
    return arm


def sling():
    # Stiff folded card envelope. Hem and the two narrow side closures omitted.
    return (
        cq.Workplane("YZ", origin=(-CLEAR / 2, 0, 0))
        .polyline(
            [
                (-REAR, RIM - 2),
                (-FOLD_REAR, FLOOR),
                (-FOLD_FRONT, FLOOR),
                (-FRONT, RIM - 2),
                (-FRONT - 1, RIM - 2),
                (-FOLD_FRONT - 1, FLOOR - 1),
                (-FOLD_REAR + 1, FLOOR - 1),
                (-REAR + 1, RIM - 2),
            ]
        )
        .close()
        .extrude(CLEAR)
    )


def basket(engaged=False):
    h = NIP + PAPER + (8 if engaged else 13)
    guide = NIP + PAPER + HOLD_GAP + 5
    parts = {
        "exit_shaft": (round_x(0, EXIT_Y, h, 390, 8), "grey", None),
        "pocket": (sling(), "slate", None),
    }
    for name, y, z in [
        ("back", -REAR, RIM),
        ("front", -FRONT, RIM),
        ("guide", -HOLD, guide),
        ("support", EXIT_Y, NIP - 8),
    ]:
        parts[name + "_bar"] = (round_x(0, y, z, 348, 4), "grey", None)
    cheek = arm()
    for side, sign in [("L", -1), ("R", 1)]:
        parts["link" + side] = (
            cheek if sign == 1 else cheek.mirror("YZ"),
            "bone",
            "side",
        )
        x = 140 * sign
        parts["drive" + side] = (tube(x, EXIT_Y, h, 10, 16, 8), "black", None)
        parts["idler" + side] = (tube(x, EXIT_Y, NIP - 8, 11, 16, 4), "black", None)
        parts["hold" + side] = (tube(x, -HOLD, guide, 10, 10, 4.25), "ink", "side")
        # Light, freely turning sleeves under the unprinted back. Two end lands.
        center = sign * 66
        barrel = tube(center, EXIT_Y, NIP - 8, 130, 15.8, 4.4)
        barrel = barrel.cut(round_x(center, EXIT_Y, NIP - 8, 116, 12.8))
        # Internal ramps avoid bridging the full shoulder on a standing print.
        for direction in (-1, 1):
            bevel = cq.Solid.makeCone(
                6.4,
                2.2,
                4.2,
                cq.Vector(center + direction * 58, EXIT_Y, NIP - 8),
                cq.Vector(direction, 0, 0),
            )
            barrel = barrel.cut(bevel)
        parts["sleeve" + side] = (barrel, "slate", "side")
    return parts


def machine():
    parts = cabinet_frame()
    del parts["insert"]
    for name in ("fasciaL", "fasciaR", "key0", "key1", "key2", "light"):
        shape, color, bed = parts[name]
        parts[name] = (shape.translate((0, -46, 0)), color, bed)
    parts.update(feeder())
    parts.update(covers())
    parts.update(gantry())
    parts.update(moving(-55, 4))
    parts["shelf"] = (block(0, 110, -29.5, 600, 300, 25), "wood", None)
    return parts


def fitted():
    parts = machine()
    stack = block(0, -85, FLOOR + LENGTH / 2, WIDTH, PAPER * SHEETS, LENGTH)
    for engaged in (False, True):
        items = basket(engaged)
        # Check the two independent grip states, the shelf and a seated stack.
        check(
            {
                **parts,
                **items,
                "ten": (stack, "paper", None),
                "bridge": (block(0, -A / 2, MID, WIDTH, A, PAPER), "paper", None),
            }
        )
    return basket()


def drape(length, rigidity, curl=0, tilt=0, samples=161):
    """Downward-positive rotation and drop of a gravity-loaded free strip."""
    s = np.linspace(0, length, samples)

    def ode(s, y):
        return np.array([y[1], -Q / rigidity * (length - s) * np.cos(y[0])])

    result = solve_bvp(
        ode,
        lambda a, b: np.array([a[0] - tilt, b[1] - curl]),
        s,
        np.array([s / length * 1.57, s * 0]),
        tol=1e-7,
    )
    if not result.success:
        raise ValueError(result.message)
    theta, curvature = result.sol(s)
    x = cumulative_trapezoid(np.cos(theta), s, initial=0)
    z = cumulative_trapezoid(np.sin(theta), s, initial=0)
    moment = rigidity * (curvature[0] - curl)
    return x, z, moment


def bridge(length, rigidity, hold=True):
    """Couple the hanging strip to a propped span from grit nip to exit."""

    # Unilateral constraints. Positive deflection down, final point is a
    # down-acting upper wheel, all other stops act from below.
    anchors = np.r_[np.arange(1.0, 40.0), A, HOLD]
    signs = np.ones_like(anchors)
    signs[-1] = -1
    limits = np.r_[np.full(39, 0.2), 0, HOLD_GAP if hold else 99.0]

    def compliance(x):
        a, b = np.minimum(x, anchors), np.maximum(x, anchors)
        return a**2 * (3 * b - a) / (6 * rigidity)

    c = compliance(anchors[:, None]) * np.outer(signs, signs)
    lower = np.linalg.cholesky(c)
    slope = 0.0
    for _ in range(30):
        x, z, moment = drape(length, rigidity, tilt=np.arctan(slope))

        def free(u, moment=moment):
            return (
                moment * u * u / 2 + Q * u * u * (6 * A * A - 4 * A * u + u * u) / 24
            ) / rigidity

        rhs = signs * free(anchors) - limits
        loads, _ = nnls(lower.T, np.linalg.solve(lower, rhs))
        gap = c @ loads - rhs
        if min(gap) < -1e-6 or abs(loads @ gap) > 1e-6 or gap[-2] > 1e-6:
            raise ValueError("unresolved stop or lost lower support")

        def deflection(u, loads=loads, free=free):
            return free(u) - compliance(u) @ (loads * signs)

        slope_new = (deflection(A) - deflection(A - 0.001)) / 0.001
        if abs(slope_new - slope) < 1.0e-6:
            break
        slope = slope_new
    else:
        raise ValueError("drape slope did not converge")
    return {
        "pen_down_mm": deflection(-PEN_Y),
        "hold_mN": loads[-1] * 1000,
        "normal_mN": 1000 * (loads[-1] + loads[-2] + Q * length),
        "deck_mN": 1000 * sum(loads[:-2]),
        "projection_mm": x[-1],
        "drop_mm": z[-1],
        "angle_deg": np.degrees(np.arctan(slope)),
    }


def tip(rigidity, curl=0, slope=0):
    """Free tip crossing from deck lip to lower idler, before first touch."""
    deck = 39
    u = np.linspace(0, A - deck, 1101)
    d = 0.2 + slope * u + curl * u * u / 2 + Q * u**4 / (8 * rigidity)
    radius = 8 + PAPER / 2
    contacts = np.flatnonzero(np.hypot(u + deck - A, d - radius) <= radius)
    end = int(contacts[0]) if contacts.size else len(u) - 1
    hold_gap = min(
        np.hypot(u[: end + 1] + deck - HOLD, d[: end + 1] + 5 + HOLD_GAP + PAPER / 2)
        - 5
        - PAPER / 2
    )
    angle = None
    if contacts.size:
        v = u[end]
        angle = np.degrees(
            np.arctan2(A - deck - v, radius - d[end])
            + np.arctan(slope + curl * v + Q * v**3 / (6 * rigidity))
        )
    return {"hold_mm": hold_gap, "attack_deg": angle}


def pivot(residual):
    """Clearance of raised exit wheel and free guide to a rotating tail."""
    theta = np.linspace(0, np.pi / 2, 901)
    c, s = np.cos(theta), np.sin(theta)
    radius = 8 + PAPER / 2

    # Tail tangent starts at the lower idler, then sweeps towards vertical.
    def gap(x, z, r):
        dx, dz = radius * s - x, radius * (1 - c) - z
        u = np.clip(dx * c + dz * s, 0, residual)
        return np.min(np.hypot(dx - u * c, dz - u * s) - r - PAPER / 2)

    return min(gap(HOLD - A, -5 - HOLD_GAP - PAPER / 2, 5), gap(0, -13 - PAPER / 2, 8))


def entry(rigidity, curl, tilt, length=LENGTH - STOP_SHORT):
    x, z, _ = drape(length, rigidity, curl, tilt)
    depth = MID - RIM
    if z[-1] < depth:
        return {"captured": False, "insertion_mm": z[-1] - depth, "clearance_mm": None}
    # Keep 4 mm clear on each side for the bar, its hem and fit errors.
    # Include the narrowest gap to either sloped panel below the mouth.
    i = np.searchsorted(z, depth)
    xx = A + np.r_[np.interp(depth, z[i - 1 : i + 1], x[i - 1 : i + 1]), x[i:]]
    ratio = np.r_[0, (z[i:] - depth) / (RIM - 2 - FLOOR)]
    margin = (
        min(
            np.min(xx - REAR - ratio * (FOLD_REAR - REAR)),
            np.min(FRONT - xx + ratio * (FOLD_FRONT - FRONT)),
        )
        - 4
    )
    return {
        "captured": bool(margin >= 0),
        "insertion_mm": z[-1] - depth,
        "clearance_mm": margin,
    }


def resistance(rigidity, mu):
    """Screen gravity-only release through the two-support part of runout."""
    margins = []
    for tail in np.linspace(RUNOUT, A - HOLD, 13):
        _, z, m = drape(LENGTH - tail, rigidity)
        hold = max(0, (m - Q * tail * tail / 2) / (A - HOLD))
        drag = mu * (Q * LENGTH + 2 * hold)
        margins.append((Q * z[-1] - drag) * 1e3)
    return min(margins)


def clearance(travel, hung=0):
    # Reserve 4 mm for path error, 8 mm for stack tilt and floor error.
    active_min = MID - travel - 4
    stack_max = FLOOR + LENGTH + 8 + hung
    return active_min - stack_max


def simulate():
    if ACTIVE != 146 or RUNOUT != 64:
        raise ValueError("recheck controlled travel against the current rig")
    report = {}
    for name, thick, modulus in [
        ("thin", 0.090, 1800),
        ("long_grain", 0.103, 1800),
        ("short_grain", 0.103, 4600),
    ]:
        b = modulus * WIDTH * thick**3 / 12
        tested = [bridge(l, b) for l in np.linspace(1, ACTIVE, 15)]
        # A constant rolling loss changes sign on reversal. The elastic shape
        # is quasi-static and independent of direction in this idealisation.
        reverse = list(reversed(tested))

        def force(case, direction):
            return (
                0.1 * case["normal_mN"]
                + 0.15 * case["deck_mN"]
                - direction * Q * case["drop_mm"] * 1e3
            )

        forward_mN = [force(case, 1) for case in tested]
        backward_mN = [force(case, -1) for case in reverse]
        if min(backward_mN) < 0 or max(backward_mN) < max(forward_mN):
            raise ValueError("check travel and traction signs")
        _, z, _ = drape(ACTIVE, b)
        nominal = entry(b, 0, 0)
        modes = [
            entry(b, curve, tilt)
            for curve in (-0.002, 0, 0.002)
            for tilt in (-0.09, 0, 0.09)
        ]
        report[name] = {
            "EI_Nmm2": b,
            "approach": tip(b),
            "downcurl_approach": tip(b, 0.002),
            "kink_approach": tip(b, -0.004, -0.2),
            "peak_reverse_mN": max(backward_mN),
            "peak_forward_mN": max(forward_mN),
            "peak_braking_mN": max(0, -min(forward_mN)),
            "peak_deck_mN": max(case["deck_mN"] for case in tested),
            "high_curl": entry(b, -0.004, -0.09),
            "full_stroke": tested[-1],
            "max_abs_pen_mm": max(abs(case["pen_down_mm"]) for case in tested),
            "no_hold_pen_down_mm": bridge(ACTIVE, b, False)["pen_down_mm"],
            "gravity_pull_mN": Q * z[-1] * 1e3,
            "gravity_min_margin_mN": {
                str(mu): resistance(b, mu) for mu in (0.02, 0.10, 0.20)
            },
            "nominal": nominal,
            "capture_cases_of_nine": sum(c["captured"] for c in modes),
            "worst_insertion_mm": min(c["insertion_mm"] for c in modes),
            "worst_wall_clearance_mm": min(
                c["clearance_mm"] for c in modes if c["captured"]
            ),
        }
    report["bounds"] = {
        "active_to_stack_mm": clearance(ACTIVE),
        "active_to_hem_mm": MID - ACTIVE - 4 - RIM - 4,
        "release_to_stack_mm": clearance(LENGTH),
        "hung_80_active_to_stack_mm": clearance(ACTIVE, 80),
        "raised_pivot_gap_mm": pivot(STOP_SHORT),
        "early_pivot_gap_mm": pivot(12),
    }
    if not (
        clearance(ACTIVE) > 0
        and clearance(LENGTH) > 0
        and clearance(ACTIVE, 80) < 0
        and pivot(STOP_SHORT) > 0
        and pivot(12) < 0
        and report["long_grain"]["nominal"]["captured"]
        and report["long_grain"]["approach"]["hold_mm"] > 0
        and report["long_grain"]["kink_approach"]["hold_mm"] < 0
        and report["bounds"]["active_to_hem_mm"] > 0
        and report["short_grain"]["capture_cases_of_nine"] == 9
        and not report["short_grain"]["high_curl"]["captured"]
    ):
        raise ValueError("positive or fault case changed")
    return report


def drawings(result):
    depth = RIM - 2 - FLOOR
    rear = hypot(depth, FOLD_REAR - REAR)
    front = hypot(depth, FRONT - FOLD_FRONT)
    base = FOLD_FRONT - FOLD_REAR
    second = rear + base
    total = second + front
    # Inside dimensions, zero bend allowance. Close with exterior tape.
    side = (
        f"0,0 {FRONT - REAR},0 {FOLD_FRONT - REAR},{depth} {FOLD_REAR - REAR},{depth}"
    )
    (
        DEST / "pattern.svg"
    ).write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" width="500mm" height="650mm" viewBox="0 0 500 650">
<rect width="500" height="650" fill="white"/>
<g fill="none" stroke="#162f3c" stroke-width=".35" transform="translate(10 10)">
<rect width="{CLEAR}" height="{total:.2f}"/>
<path d="M0 {rear:.2f}h{CLEAR} M0 {second:.2f}h{CLEAR}" stroke="#ab4840" stroke-dasharray="3 2"/>
<polygon transform="translate(330 0)" points="{side}"/>
<polygon transform="translate(330 320)" points="{side}"/>
<path d="M340 628h100 m0 -3v6 m-100 0v-6"/>
</g>
<g font-family="sans-serif" font-size="7" fill="#162f3c" transform="translate(15 25)">
<text>REAR  /  {CLEAR} × {rear:.1f} mm</text>
<text y="{rear:.2f}">BASE  /  {base} mm</text>
<text y="{second:.2f}">FRONT  /  {front:.1f} mm</text>
<text x="330">SIDE 1</text><text x="330" y="320">SIDE 2</text>
<text y="615">OPENPLOTTER    •    receiver trial    /    fold on dashes</text>
<text x="357" y="607">100 mm</text>
</g></svg>""")
    b = result["long_grain"]["EI_Nmm2"]
    slope = np.radians(result["long_grain"]["full_stroke"]["angle_deg"])

    def path(span, tilt):
        x, z = drape(span, b, tilt=tilt)[:2]
        return " ".join(
            f"{250 - A - u:.2f},{125 - MID + v:.2f}" for u, v in zip(x, z, strict=True)
        )

    rim = 125 - RIM
    floor = 125 - FLOOR
    (
        DEST / "side.svg"
    ).write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="825" viewBox="0 0 600 550">
<rect width="600" height="550" fill="#faf8f3"/>
<g fill="#d9e1de">
<rect x="210" y="13" width="250" height="124" rx="5"/>
<rect x="166" y="30" width="52" height="35" rx="4"/>
<rect x="210" y="142" width="300" height="25" fill="#988673"/>
</g>
<path fill="#e4ebe6" stroke="#203949" stroke-width="2" d="M{250 - FRONT} {rim} L{250 - FOLD_FRONT} {floor} H{250 - FOLD_REAR} L{250 - REAR} {rim}"/>
<g fill="#203949">
<circle cx="189" cy="78.7" r="8"/><circle cx="189" cy="57.6" r="8"/>
<circle cx="204" cy="65.1" r="5"/>
<circle cx="250" cy="79" r="8.3"/><circle cx="250" cy="62.6" r="8"/>
<circle cx="{250 - FRONT}" cy="{rim}" r="3"/><circle cx="{250 - REAR}" cy="{rim}" r="3"/>
</g>
<path d="M189 70.65H253" stroke="#027b73" stroke-width="2"/>
<polyline points="{path(ACTIVE, slope)}" fill="none" stroke="#027b73" stroke-width="2.7"/>
<polyline points="{path(LENGTH - STOP_SHORT, 0)}" fill="none" stroke="#c7583f" stroke-width="2.3" stroke-dasharray="5 3"/>
<path d="M165 {floor}v-210" stroke="#647d8f" stroke-width="6"/>
<path d="M20 142v{floor - 142} M15 142h10 M15 {floor}h10" fill="none" stroke="#203949"/>
<g font-family="sans-serif" fill="#203949" font-size="13">
<text x="278" y="45" font-size="17" font-weight="bold">OpenPlotter</text>
<text x="278" y="64">Hanging pocket trial</text>
<text x="278" y="94">A4  /  long grain  /  80 g/m²</text>
<text x="224" y="159" fill="white">Shelf</text>
<text x="236" y="210" font-size="16" font-weight="bold">Side view</text>
<text x="236" y="241" fill="#027b73">━━   Maximum reach during plotting</text>
<text x="236" y="265" fill="#c7583f">- - -   Before raising the exit rollers</text>
<text x="236" y="312" fill="#647d8f">┃     Ten seated sheets, thickness exaggerated</text>
<text x="236" y="363">The pen is up and ink is dry before the</text>
<text x="236" y="382">exit drive advances the last 64 mm.</text>
<text x="236" y="427">Early release can trap the tail.</text>
<text x="236" y="446">A curled sheet can miss the opening.</text>
<text x="236" y="465">Check every drop on a bench.</text>
<text transform="translate(15 430) rotate(-90)">373 mm to inside floor</text>
</g></svg>""")


def export():
    result = simulate()
    items = fitted()
    DEST.mkdir(parents=True, exist_ok=True)
    drawings(result)
    model = cq.Assembly(name="HangingPocket")
    for name, (part, _, bed) in items.items():
        model.add(part, name=name)
        if bed:
            path = DEST / f"{name}.stl"
            cq.exporters.export(on_bed(part, bed), str(path), tolerance=0.025)
            check_stl(path)
    target = DEST / "basket.step"
    model.export(str(target))
    shapes = cq.importers.importStep(str(target)).solids().vals()
    if len(shapes) != len(items) or not all(p.isValid() for p in shapes):
        raise ValueError("STEP readback")
    (DEST / "screen.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    export()
