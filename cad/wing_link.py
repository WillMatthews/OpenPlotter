"""One sliding bar drives both catcher leaves. Dimensions in machine coordinates."""

import json
from functools import cache
from math import asin, atan, cos, degrees, hypot, pi, radians, sin

import cadquery as cq
import exit_lift
import exit_load
import tray
from case import on_bed
from jig import vertical
from rig import OUT, block, check
from sweep import prove, solids
from tray import AXIS_X, AXIS_Z, along_y
from verify import check_stl

DEST = OUT / "wing_link"
FOLLOW_X, FOLLOW_Z = 140, 47.1
ARM, DROP = AXIS_X - FOLLOW_X, AXIS_Z - FOLLOW_Z
STROKE = 28
SLOPE = (STROKE - ARM + DROP) / (ARM + DROP)
GUIDE = 170
DRIVER_OD = 6
POST_OD = 5
PLAY = 0.25
LOCK = 44
PLATE = -291
FASTEN = (-263, -175, -95)


def motion(angle):
    if not 0 <= angle <= 90:
        raise ValueError("wing travel is 0 to 90 degrees")
    a = radians(angle)
    x = -ARM * cos(a) + DROP * sin(a)
    z = -ARM * sin(a) - DROP * cos(a)
    travel = (x + ARM) * SLOPE - (z + DROP)
    return x + AXIS_X, z + AXIS_Z, travel


def turned(p, angle):
    return p.rotate((AXIS_X, 0, AXIS_Z), (AXIS_X, 1, AXIS_Z), -angle)


def sleeve(x, y, z, width, od, id_):
    return along_y(x, y, z, width, od).cut(along_y(x, y, z, width + 1, id_))


@cache
def floor():
    body = exit_lift.floor()
    # Open the inboard end of the front pillar for the rotating drive sleeve.
    body = body.cut(block(156, -281, 34, 19, 8, 12))
    for x, z in ((GUIDE, 14), (GUIDE, 52), (AXIS_X, LOCK)):
        body = body.cut(along_y(x, -281, z, 8, 2.5))
    # One retaining screw in the stationary rear journal keeps the rod captive.
    return body.cut(vertical(AXIS_X, -49, 51, 6, 2.5))


@cache
def wing():
    w = tray.leaf()
    for y in FASTEN:
        w = w.cut(vertical(FOLLOW_X, y, 50, 6, 3.4))
        w = w.cut(cq.Solid.makeCone(1.7, 3.1, 1.4, cq.Vector(FOLLOW_X, y, 52.5)))
    return w


@cache
def spar():
    p = block(FOLLOW_X, -177, FOLLOW_Z, 8, 200, 8)
    p = p.cut(block(FOLLOW_X, -177, FOLLOW_Z, 6, 202, 6))
    for y in FASTEN:
        p = p.cut(vertical(FOLLOW_X, y, 42, 11, 3.4))
    return p


@cache
def plug():
    p = block(FOLLOW_X, -267.5, FOLLOW_Z, 5.8, 19, 5.8)
    p = p.cut(vertical(FOLLOW_X, FASTEN[0], 42, 11, 3.4))
    return p.cut(along_y(FOLLOW_X, -272.5, FOLLOW_Z, 11, 2.5))


def bolt(x, y, z, length, head=5.5):
    return along_y(x, y + length / 2, z, length, 2.45).union(
        along_y(x, y - 1.5, z, 3, head)
    )


def slot(x1, z1, x2, z2, d):
    length = hypot(x2 - x1, z2 - z1)
    a = 90 if x2 == x1 else degrees(atan((z2 - z1) / (x2 - x1)))
    return (
        cq.Workplane("XZ", origin=((x1 + x2) / 2, PLATE + 5, (z1 + z2) / 2))
        .slot2D(length + d, d, a)
        .extrude(10)
    )


@cache
def slide():
    p = (
        cq.Workplane("XZ", origin=(0, PLATE + 3, 0))
        .polyline(
            [(105, 9), (177, 9), (177, 85), (148, 85), (130, 63), (130, 36), (105, 36)]
        )
        .close()
        .extrude(6)
        .edges("|Y")
        .fillet(2.5)
    )
    end, z, _ = motion(90)
    p = p.cut(slot(FOLLOW_X, FOLLOW_Z, end, z + STROKE, DRIVER_OD + PLAY))
    for h in (14, 52):
        p = p.cut(slot(GUIDE, h, GUIDE, h + STROKE, POST_OD + PLAY))
    for h in (LOCK, LOCK + STROKE):
        p = p.cut(along_y(AXIS_X, PLATE, h, 10, 3.25))
    for x in (113, 125):
        p = p.cut(along_y(x, PLATE, 23, 10, 2.5))
    return p


@cache
def bar():
    p = block(0, -299, 23, 260, 10, 18)
    for x in (-125, -113, 113, 125):
        p = p.cut(along_y(x, -299, 23, 12, 3.4))
    # Optional automation. A 16 radius crank travels 28 vertically.
    return p.cut(
        cq.Workplane("XZ", origin=(12, -293, 23)).slot2D(13.5, 4.4).extrude(12)
    )


@cache
def hardware(locked):
    fixed = {
        "tray_floor": (floor(), "bone", "flat"),
        "hinge_keeper": (vertical(AXIS_X, -49, 52, 4, 2.45), "grey", None),
        "wing_lock_spacer": (sleeve(AXIS_X, -286, LOCK, 4, 7, 3.3), "slate", "front"),
    }
    link = {"wing_slide": (slide(), "ink", "front")}
    moving = {
        "tray_wing": (wing(), "slate", "flat"),
        "wing_spar": (spar(), "grey", None),
        "wing_plug": (plug(), "slate", "front"),
        "wing_stud": (bolt(FOLLOW_X, -295, FOLLOW_Z, 25), "grey", None),
        "wing_driver": (
            sleeve(FOLLOW_X, -285.75, FOLLOW_Z, 17.5, DRIVER_OD, 3.2),
            "sun",
            "front",
        ),
        "wing_washer": (sleeve(FOLLOW_X, -294.75, FOLLOW_Z, 0.5, 9, 3.2), "grey", None),
    }
    for i, y in enumerate(FASTEN):
        screw = vertical(FOLLOW_X, y, 37.9, 14.5, 3)
        head = cq.Solid.makeCone(1.5, 3, 1.5, cq.Vector(FOLLOW_X, y, 52.4))
        moving[f"wing_fix{i}"] = (screw.union(head), "grey", None)
        lock = (
            cq.Workplane("XY", origin=(FOLLOW_X, y, 39.3)).polygon(6, 6.35).extrude(3.8)
        )
        moving[f"wing_nut{i}"] = (
            lock.cut(vertical(FOLLOW_X, y, 39, 5, 3)),
            "grey",
            None,
        )
    if locked:
        fixed["wing_lock"] = (bolt(AXIS_X, -294.5, LOCK, 16, 10), "sun", None)
        fixed["wing_lock_ring"] = (
            sleeve(AXIS_X, -294.25, LOCK, 0.5, 8, 3.25),
            "grey",
            None,
        )
    for i, h in enumerate((14, 52)):
        fixed[f"guide_screw{i}"] = (bolt(GUIDE, -295, h, 16), "grey", None)
        fixed[f"guide_post{i}"] = (
            sleeve(GUIDE, -289.25, h, 10.5, POST_OD, 3.2),
            "slate",
            "front",
        )
        fixed[f"guide_ring{i}"] = (
            sleeve(GUIDE, -294.75, h, 0.5, 9, 3.25),
            "grey",
            None,
        )
        fixed[f"guide_collar{i}"] = (
            sleeve(GUIDE, -285.75, h, 3.5, 9, 5.2),
            "slate",
            "front",
        )
    for x in (113, 125):
        link[f"bar_screw{x}"] = (bolt(x, -304, 23, 16), "grey", None)
    return fixed, link, moving


def install(items, angle=0, locked=True):
    """After exit_lift.install(). Set the wing, idler and pin to absolute angles."""
    if locked and angle not in (0, 90):
        raise ValueError("remove both locks first")
    if (angle > 0 or not locked) and items["exit_shaft"][
        0
    ].val().BoundingBox().center.z < 67.399:
        raise ValueError("raise exit drive before moving supports")
    result = items.copy()
    _, _, stroke = motion(angle)
    for name in list(result):
        if name.startswith(("wing_lockL", "wing_lockR", "wing_lock_ring")):
            del result[name]
    fixed, link, mover = hardware(locked)
    mover = dict(
        mover,
        tray_idler=(tray_pair()["tray_idlerR"][0], "black", None),
        tray_pin=(tray_pair()["tray_pinR"][0], "grey", None),
    )
    result["wing_bar"] = (bar().translate((0, 0, -stroke)), "wood", None)
    for group in (fixed, link, mover):
        for name, (shape, color, bed) in group.items():
            if group is link:
                shape = shape.translate((0, 0, -stroke))
            if group is mover:
                shape = turned(shape, angle)
            result[name + "R"] = (shape, color, bed)
            result[name + "L"] = (shape.mirror("YZ"), color, bed)
    return result


@cache
def tray_pair():
    return tray.tray()


def sweep(items):
    """Sweep the two arc followers and leaves relative to the fixed exit hardware."""
    base = install(items, 0, False)
    base["stack"] = (block(0, -165, tray.FLOOR_Z + 0.5, 297, 210, 1), "paper", None)
    _, link, mover = hardware(False)
    leaves = {name + s for name in (*mover, "tray_pin", "tray_idler") for s in "LR"}
    slides = {name + s for name in link for s in "LR"} | {"wing_bar"}
    shapes = solids(base)
    fixed = {n: p for n, p in shapes.items() if n not in leaves | slides}
    count = 0
    for name in sorted(leaves):
        p = shapes[name]
        box = p.BoundingBox()
        axis = AXIS_X if name.endswith("R") else -AXIS_X
        radius = max(
            hypot(x - axis, z - AXIS_Z)
            for x in (box.xmin, box.xmax)
            for z in (box.zmin, box.zmax)
        )

        @cache
        def turn(angle, p=p, axis=axis):
            return p.rotate(
                (axis, 0, AXIS_Z), (axis, 1, AXIS_Z), -angle if axis > 0 else angle
            )

        for other, obj in fixed.items():
            b = obj.BoundingBox()
            if (
                other.startswith("tray_hinge")
                or box.ymin >= b.ymax - 1e-6
                or box.ymax <= b.ymin + 1e-6
                or b.zmax < AXIS_Z - radius
                or b.zmin > AXIS_Z + radius
                or b.xmax < axis - radius
                or b.xmin > axis + radius
            ):
                continue
            count += prove(turn, obj, radians(radius), 0, 90, name + "/" + other)
        # In the yoke frame the only coaxial follower passing through the
        # sloping slot is checked analytically below. All other paths clear.
        for other in slides:
            b = shapes[other].BoundingBox()
            if (
                box.ymin >= b.ymax - 1e-6
                or box.ymax <= b.ymin + 1e-6
                or b.xmax < axis - radius
                or b.xmin > axis + radius
            ):
                continue
            if other.startswith("wing_slide") and name.startswith(
                ("wing_driver", "wing_stud")
            ):
                continue
            rate = radius + hypot(ARM, DROP) * hypot(1, SLOPE)
            count += prove(
                lambda a, turn=turn: turn(a).translate((0, 0, motion(a)[2])),
                shapes[other],
                radians(rate),
                0,
                90,
                name + "/" + other,
            )
    for name in sorted(slides):
        p = shapes[name]
        box = p.BoundingBox()
        for other, q in fixed.items():
            b = q.BoundingBox()
            if (
                box.xmin >= b.xmax
                or box.xmax <= b.xmin
                or box.ymin >= b.ymax - 1e-6
                or box.ymax <= b.ymin + 1e-6
                or box.zmax <= b.zmin
                or box.zmin - STROKE >= b.zmax
            ):
                continue
            if name.startswith("wing_slide") and other.startswith(
                ("guide_post", "guide_screw")
            ):
                continue
            count += prove(
                lambda d, p=p: p.translate((0, 0, -d)),
                q,
                1,
                0,
                STROKE,
                name + "/" + other,
            )
    # x' = ARM sin(a)+DROP cos(a) > 0 and the stroke derivative is
    # (ARM+SLOPE DROP) cos(a)+(SLOPE ARM-DROP) sin(a). Both are positive.
    if not (
        min(ARM, DROP, SLOPE * ARM - DROP) > 0
        and PLAY > 0
        and abs(motion(90)[2] - STROKE) < 1e-6
    ):
        raise ValueError("lost follower or non-monotonic slot")
    return count


def masses():
    """Use the moving CAD solids. g, mm. Effective densities are estimates."""
    _, link, mover = hardware(False)
    parts = mover | {
        "tray_idler": (tray_pair()["tray_idlerR"][0], None, None),
        "tray_pin": (tray_pair()["tray_pinR"][0], None, None),
    }
    motion_masses = {}
    for name, (p, _, _) in parts.items():
        density = 0.95
        if name == "wing_spar":
            density = 2.7
        if name in ("wing_stud", "wing_washer", "tray_pin") or name.startswith(
            ("wing_fix", "wing_nut")
        ):
            density = 7.8
        mass = p.val().Volume() * density / 1000
        if name == "tray_idler":
            mass = 5
        c = p.val().Center()
        motion_masses[name] = (mass, c.x - AXIS_X, c.z - AXIS_Z)
    bar_mass = bar().val().Volume() * 0.60 / 1000
    for name, (p, _, _) in link.items():
        bar_mass += (
            2
            * p.val().Volume()
            * (7.8 if name.startswith("bar_screw") else 0.95)
            / 1000
        )
    return motion_masses, bar_mass


def effort(
    angle, bodies, bar_mass, direction, friction=0.2, guide=0.15, drag=1, hinge=1.5
):
    """Positive vertical force up, positive rotation opens. No sheet in motion."""
    x, z, stroke = motion(angle)
    x -= AXIS_X
    z -= AXIS_Z
    a = radians(angle)
    rate = -SLOPE * z - x
    slide = -z + SLOPE * x
    gravity = sum(
        -m * 0.00981 * (u * cos(a) - v * sin(a)) for m, u, v in bodies.values()
    )
    demand = gravity - direction * hinge
    f = direction * friction * (1 if demand >= 0 else -1)
    divisor = rate + f * slide
    if divisor <= 0:
        raise ValueError("slot wedges")
    scale = demand / divisor
    vertical = scale * (1 - f * SLOPE)
    horizontal = scale * (SLOPE + f)
    force = (
        2 * vertical
        + bar_mass * 0.00981
        - direction * (drag + 2 * guide * abs(horizontal))
    )
    # Worst moment of a pin in the horizontal slot, including rubbing.
    height = STROKE / 2 - stroke
    lever = (16**2 - height**2) ** 0.5 + friction * abs(height)
    return {
        "rim_N": force,
        "normal_N": abs(scale) * hypot(1, SLOPE),
        "arm_mm": divisor,
        "wing_Nmm": gravity,
        "servo_Nmm": abs(force) * lever,
    }


def simulate():
    bodies, mass = masses()
    result = {
        "half_moving_g": sum(m for m, _, _ in bodies.values()),
        "bar_and_slides_g": mass,
    }
    for case, kw in [
        ("nominal", {}),
        ("sticky", {"friction": 0.35, "guide": 0.3, "drag": 2, "hinge": 3}),
    ]:
        data = [
            effort(i / 10, bodies, mass, d, **kw) for i in range(901) for d in (1, -1)
        ]
        result[case] = {
            "close_N": max(v["rim_N"] for v in data),
            "push_down_N": max(0, -min(v["rim_N"] for v in data)),
            "peak_contact_N": max(v["normal_N"] for v in data),
            "min_lever_mm": min(v["arm_mm"] for v in data),
            "peak_servo_Nmm": max(v["servo_Nmm"] for v in data),
        }
    closure = effort(0, bodies, mass, 1)["wing_Nmm"]
    load = exit_load.evaluate(exit_load.masses())
    wheel = max(v["normal_n"] for v in load["sides"].values())
    # Pressed position. Add a half page conservatively at the inboard edge.
    torque = closure + wheel * 16 + 0.005 * 0.5 * 9.81 * (AXIS_X - tray.INNER)
    # Bound the whole length by maximum transmitted torque, even where the
    # loading is distributed. Add only half the ideal closed-tube stiffness.
    gj = 650 * pi * (8**4 - 4.3**4) / 32
    brace = 26000 * 7**3 * 1 * 0.5
    bare = torque * 216 / gj
    stiff = torque * (16 / gj + 200 / (gj + brace))
    slope = ARM + SLOPE * DROP
    result["loaded"] = {
        "peak_roller_N": wheel,
        "gravity_Nmm": closure,
        "torque_per_leaf_Nmm": torque,
        "bare_roller_drop_mm": 16 * bare,
        "braced_roller_drop_mm": 16 * stiff,
        "slot_and_lock_play_mm": 16 * (0.125 * hypot(1, SLOPE) + 0.125) / slope,
        "wedge_mu": (SLOPE * ARM - DROP) / slope,
        "centre_flex_mm": result["nominal"]["close_N"]
        * 236**3
        / (48 * 8000 * 10 * 18**3 / 12),
    }
    if result["loaded"]["wedge_mu"] >= 0.6:
        raise ValueError("recheck jam case")
    try:
        effort(90, bodies, mass, -1, friction=0.60)
    except ValueError:
        result["high_friction_jam_detected"] = True
    else:
        raise ValueError("jam case missed")
    return result


def crank(angle):
    """Optional single motor on an independent stand in front of the tray."""
    z = 23 - motion(angle)[2]
    theta = degrees(asin((z - 9) / 16))
    x = 16 * cos(radians(theta))
    arm = (
        cq.Workplane("XZ", origin=(8, -310, 9))
        .slot2D(23, 7)
        .extrude(3)
        .union(along_y(0, -311.5, 9, 3, 10))
        .cut(along_y(16, -311.5, 9, 5, 3.3))
    )
    arm = arm.rotate((0, 0, 9), (0, 1, 9), -theta)
    motor = block(-10, -341, 9, 40, 40, 20).union(along_y(0, -317, 9, 8, 6))
    return {
        "servo_space": (motor, "ink", None),
        "crank_arm": (arm, "slate", None),
        "runner": (sleeve(x, -301.75, z, 16.5, 4, 3.2), "sun", None),
        "runner_washer": (sleeve(x, -293.25, z, 0.5, 8, 3.2), "grey", None),
        "runner_lock": (sleeve(x, -315, z, 4, 6.35, 3), "grey", None),
        "runner_bolt": (
            along_y(x, -305.5, z, 25, 3).union(along_y(x, -291.5, z, 3, 5.5)),
            "grey",
            None,
        ),
    }


def fixtures():
    # Full-size drilling guide. Hole centres from the assembled parts.
    lines = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">
    <rect width="297" height="210" fill="#fff"/>
    <g fill="#203745" font-family="sans-serif" font-size="4">
    <text x="18" y="16" font-size="6" font-weight="bold">OpenPlotter    /    Sliding wing linkage    /    A4 at 100%</text>
    <text x="18" y="30">Front bar   •   260 × 18 × 10    /    four Ø3.4 through    /    central 13.5 × 4.4 slot optional</text>
    <text x="18" y="73">Two square tubes   •   200 × 8 × 8    /    three Ø3.4 through both walls    /    front end at left</text>
    <text x="18" y="120">Left and right wings   •   centres from the front end, 14, 102 and 182 mm</text>
    <text x="18" y="128">Align at X ±140. Countersink only the top paper face. Confirm heads are flush before fitting paper.</text>
    <text x="18" y="146">Bar   •   centres from left end, 5, 17, 243 and 255 mm. Slot centre 142 mm from left, 9 from top.</text>
    <text x="18" y="154">Fit both lock screws with both wings level before transfer-marking the beam. File holes to fit if required.</text>
    <text x="18" y="188">100 mm check line</text>
    </g>
    <g fill="none" stroke="#203745" stroke-width=".22">
    <path d="M18 182h100m0 2v-4m-100 0v4"/>
    <rect x="18" y="35" width="260" height="18"/>
    <rect x="153.25" y="41.8" width="13.5" height="4.4" rx="2.2" stroke-dasharray="1 1"/>
    """
    ]

    def centre(x, y):
        lines.append(
            f'<circle cx="{x}" cy="{y}" r="1.7"/><path d="M{x - 3} {y}h6m-3 -3v6"/>'
        )

    for u in (-125, -113, 113, 125):
        centre(148 + u, 44)
    for y in (82, 98):
        lines.append(f'<rect x="18" y="{y - 4}" width="200" height="8"/>')
        for s in FASTEN:
            centre(18 + 277 + s, y)
    (DEST / "template.svg").write_text("".join(lines) + "</g></svg>")


def front_view():
    out = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="1032" height="806" viewBox="0 0 430 336">
    <rect width="430" height="336" fill="#fbfaf5"/>
    <g font-family="sans-serif" fill="#1c3746">
    <text x="23" y="22" font-size="12" font-weight="bold">OpenPlotter   /   One bar for both tray wings</text>
    <text x="23" y="37" font-size="7">Front view. The orange followers travel in the sloping slots. Yellow marks the locks.</text>"""
    ]
    for y, angle in [(136, 0), (278, 90)]:
        x, z, stroke = motion(angle)
        out.append(f'<g transform="translate(215 {y}) scale(1 -1)">')
        out.append(
            '<path stroke="#516a77" stroke-width="4" d="M-178 39V-20H178V39" fill="none"/>'
        )
        out.append('<path stroke="#a59f8a" stroke-width="1.6" d="M-148 -17H148"/>')
        for s in (-1, 1):
            out.append(f'''<g transform="scale({s} 1)">
            <path d="M151 55V-17H173V55Z" fill="#c1cdd0"/>
            <g transform="rotate({angle} 156 50)">
            <rect x="96" y="51" width="60" height="3" fill="#0a847b"/>
            <circle cx="156" cy="50" r="4" fill="#203745"/>
            <rect x="136" y="43.1" width="8" height="8" fill="#516a77"/>
            </g>
            <g transform="translate(0 {-stroke})">
            <path d="M105 9H177V85H148L130 63V36H105Z" fill="#335365" opacity=".52"/>
            <path d="M140 47.1L158.9 62M170 14V42M170 52V80" fill="none" stroke="#fbfaf5" stroke-width="5.5" stroke-linecap="round"/>
            <circle cx="156" cy="44" r="2" fill="#fbfaf5"/>
            <circle cx="156" cy="72" r="2" fill="#fbfaf5"/>
            </g>
            <circle cx="170" cy="14" r="3.8"/>
            <circle cx="170" cy="52" r="3.8"/>
            <circle cx="156" cy="44" r="4.8" fill="#f4b949"/>
            <circle cx="{x}" cy="{z}" r="4.3" fill="#db6543"/>
            </g>''')
        out.append(
            f'<rect x="-130" y="{14 - stroke}" width="260" height="18" rx="1" fill="#b8906e"/>'
        )
        for axis in (-125, -113, 113, 125):
            out.append(f'<circle cx="{axis}" cy="{23 - stroke}" r="2.5"/>')
        out.append("</g>")
    out.append("""<g text-anchor="middle" font-size="9" font-weight="bold">
    <text x="215" y="71">CLOSED   /   plot and eject</text>
    <text x="215" y="208">OPEN   /   catch the page</text>
    </g>
    <text x="215" text-anchor="middle" y="176" font-size="8">Raise the exit shaft. Remove both locks. Lower the bar 28 mm.</text>
    <text x="215" text-anchor="middle" y="318" font-size="8">Refit both locks. Confirm the page is flat before returning the wings.</text>
    </g></svg>""")
    (DEST / "positions.svg").write_text("".join(out))


def save(parts, stem):
    model = cq.Assembly(name=stem)
    for k, (p, _, _) in parts.items():
        model.add(p, name=k)
    path = DEST / f"{stem}.step"
    model.export(str(path))
    shapes = cq.importers.importStep(str(path)).solids().vals()
    if len(shapes) != len(parts) or not all(p.isValid() for p in shapes):
        raise ValueError("wing STEP readback")
    print(stem, len(shapes), "solids checked", flush=True)


def export():
    DEST.mkdir(parents=True, exist_ok=True)
    fixtures()
    front_view()
    report = simulate()
    down = exit_lift.install(tray.tray(), 0)
    try:
        install(down, 20, False)
    except ValueError:
        pass
    else:
        raise ValueError("lowered drive should have blocked opening")
    try:
        install(down, 30, True)
    except ValueError:
        pass
    else:
        raise ValueError("locked stroke should have been refused")
    check(
        install(down)
        | {"sheet": (block(0, -165.5, 54.35, 297, 210, 0.1), "paper", None)}
    )
    up = exit_lift.install(tray_pair())
    home = install(up)
    check(home)
    check(
        install(up, 90)
        | {"falling": (block(0, -165.5, 32, 297, 210, 0.1), "paper", None)}
    )
    for a in (0, 25, 45, 70, 90):
        parts = install(up, a, False) | crank(a)
        parts["stack"] = (
            block(0, -165, tray.FLOOR_Z + 0.5, 297, 210, 1),
            "paper",
            None,
        )
        check(parts)
        print("Checked angle", a, flush=True)
    save(home, "wing_link")
    save(crank(45) | {"bar": install(up, 45, False)["wing_bar"]}, "crank")
    for name in (
        "tray_floorR",
        "tray_floorL",
        "tray_wingR",
        "tray_wingL",
        "wing_slideR",
        "wing_plugR",
        "wing_lock_spacerR",
        "wing_driverR",
        "guide_post0R",
        "guide_collar0R",
    ):
        obj, _, bed = home[name]
        path = DEST / f"{name}.stl"
        cq.exporters.export(on_bed(obj, bed), str(path), tolerance=0.02)
        check_stl(path)
    report["intervals"] = sweep(up)
    (DEST / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)


if __name__ == "__main__":
    export()
