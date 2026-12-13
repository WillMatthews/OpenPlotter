"""Travel, service and hardware audit of the A4 rail. No measured tolerances."""

from math import cos, hypot, radians, sin

from case import ANGLE, HINGE, cabinet_frame
from motion import (
    AZ,
    LIMIT,
    PEN_Y,
    PULLEY_Y,
    arm,
    belt_face,
    gantry,
    moving,
    vertical,
    y_hole,
)
from rig import AXLE, PIVOT, block, check

LEFT, RIGHT = -LIMIT - 2, LIMIT
EPS = 1e-5


def installed():
    """Allow for bolt heads, flange and mounting bosses in the motion volume.

    Include shanks only where both mating parts have modelled holes. Keep
    tapped holes thread-free, with the fastener represented by its core.
    """
    fixed = {}
    slide = {}
    for sign in (-1, 1):
        fixed[f"stand_head_{sign}"] = vertical(sign * 157.5, 58, 53, 5, 9.5)
        fixed[f"shelf_head_{sign}"] = vertical(sign * 169, 58, 64, 5, 9.5)
        for z in (AZ - 10, AZ + 10):
            x = sign * 10
            # Cap head and 7 mm engagement envelope, including carriage plate.
            slide[f"block_screw_{x}_{z}"] = y_hole(x, 29.5, z, 3, 5.5).union(
                y_hole(x, 34.5, z, 7, 2.4)
            )
        slide[f"link_screw_{sign}"] = y_hole(sign * 3, 27.25, 91, 2.5, 4.5).union(
            y_hole(sign * 3, 31.5, 91, 6, 1.9)
        )
    for z in (82, 92):
        y = belt_face() + 4.4
        slide[f"clamp_screw_{z}"] = y_hole(0, y + 1.25, z, 2.5, 4.5).union(
            y_hole(0, y - 4, z, 8, 1.9)
        )
    fixed["motor_pilot"] = vertical(-181, PULLEY_Y, 69, 2, 22, 5.2)
    for i in (-15.5, 15.5):
        for j in (-15.5, 15.5):
            fixed[f"motor_head_{i}_{j}"] = vertical(-181 + i, PULLEY_Y + j, 72, 3, 5.5)
    fixed["idler_nut"] = vertical(181, PULLEY_Y, 92, 4, 9.5, 5.1)
    return fixed, slide


def pack(parts):
    return {k: (v, "grey", False) for k, v in parts.items()}


def solids(parts):
    return {name: part[0].val() for name, part in parts.items()}


def separating_bound(a, b):
    return max(
        max(
            getattr(a, d + "min") - getattr(b, d + "max"),
            getattr(b, d + "min") - getattr(a, d + "max"),
        )
        for d in "xyz"
    )


def clear(name, distance, minimum):
    if distance < minimum - EPS:
        raise ValueError(f"{name} gap {distance:.5f} below {minimum:.5f} mm")


def prove(motion, obstacle, radius, low, high, name, depth=0):
    """Bound the entire interval with a midpoint distance and a travel bound.

    Translation uses radius=1 mm per mm. A rotation uses the furthest
    possible point's arc length per degree. Subdivide any uncertain interval.
    """
    mid = (low + high) / 2
    margin = (high - low) * radius / 2 + EPS
    shape = motion(mid)
    if separating_bound(shape.BoundingBox(), obstacle.BoundingBox()) > margin:
        return 1
    gap = shape.distance(obstacle)
    if gap > margin:
        return 1
    if gap < EPS or depth >= 18:
        raise ValueError(f"{name} unproven at {mid:.6f}, gap {gap:.6f} mm")
    return (
        1
        + prove(motion, obstacle, radius, low, mid, name, depth + 1)
        + prove(motion, obstacle, radius, mid, high, name, depth + 1)
    )


def carriage_sweep(fixed, slide):
    # Replace every vertically moving part by a superset covering its whole
    # lift. The horn stays within the box bounded by its round tip and hub.
    mobile = solids(moving(0, 0, 12))
    mobile.update(solids(pack(slide)))
    mobile["nib"] = vertical(0, PEN_Y, 54.4, 4.5, 1).val()
    mobile["barrel"] = (
        vertical(0, PEN_Y, 54.9, 19.5, 8).union(vertical(0, PEN_Y, 70.4, 131.6, 12)).val()
    )
    mobile["adapter"] = (
        vertical(0, PEN_Y, 71, 20, 14)
        .union(vertical(0, PEN_Y, 87, 6, 19))
        .union(vertical(0, PEN_Y, 89, 11, 15))
        .val()
    )
    mobile["horn"] = block(13, -8.625, 87.8, 13, 2.25, 7).val()
    checked = 0
    contacts = {
        ("block", "guide"),
        ("belt_link", "belt_front"),
        ("belt_clamp", "belt_front"),
    }
    for m, a in mobile.items():
        bounds = a.BoundingBox()
        for n, b in fixed.items():
            box = b.BoundingBox()
            if (
                bounds.xmax + RIGHT < box.xmin
                or bounds.xmin + LEFT > box.xmax
                or bounds.ymax < box.ymin
                or bounds.ymin > box.ymax
                or bounds.zmax < box.zmin
                or bounds.zmin > box.zmax
            ):
                continue
            if (m, n) in contacts:
                # The guide and belt are straight extrusions in X between
                # these limits. Their end fittings lie outside the stroke.
                half_span = 175 if n == "guide" else 181
                clear(
                    m + " end",
                    min(
                        bounds.xmin + LEFT + half_span, half_span - bounds.xmax - RIGHT
                    ),
                    1,
                )
                clear(m + " contact volume", -a.intersect(b).Volume(), 0)
                clear(m + " contact", -a.distance(b), 0)
                continue
            if n == "window":
                # Plane bound independent of X. The removable strip is off.
                slope = radians(ANGLE)
                normal_gap = (
                    (HINGE[2] - bounds.zmax) * cos(slope)
                    + (bounds.ymin - HINGE[1]) * sin(slope)
                    - 3
                )
                if normal_gap > EPS:
                    continue
            # Clip to the X range in which the parts' boxes can meet.
            start = max(LEFT, box.xmin - bounds.xmax)
            stop = min(RIGHT, box.xmax - bounds.xmin)
            checked += prove(
                lambda x, a=a: a.translate((x, 0, 0)), b, 1, start, stop, m + "/" + n
            )
    print(f"X {LEFT} to {RIGHT} with full lift envelopes, {checked} interval checks")


def lift_sweep():
    # The horn follows the circular path, with exact contact at the top of the
    # round end. Check the complete tip including the changing lever slope.
    parts = solids(moving(0, 0, 12))
    minima = {}
    for i in range(41):
        lift = i / 10
        horn = arm(lift).val()
        shoulder = parts["adapter"].translate((0, 0, lift))
        for name, other in {
            "shoulder": shoulder,
            "sleeve": parts["carriage"],
            "barrel": parts["barrel"].translate((0, 0, lift)),
        }.items():
            gap = horn.distance(other)
            if name == "shoulder":
                if gap > EPS or horn.intersect(other).Volume() > EPS:
                    raise ValueError(f"horn contact lost or penetrating at lift {lift}")
            else:
                clear("horn/" + name, gap, 0.3)
            minima[name] = min(minima.get(name, float("inf")), gap)
    print(
        "41 lift samples, minimum horn gap (mm)",
        {k: round(v, 3) for k, v in minima.items()},
    )


def service(fixed):
    # Only open the arms with the carriage parked at the centre. Each side
    # moves independently. Axle, spacer and pinch pivot as one rigid set.
    mobile = solids(moving(0, 4, 12))
    env = {**fixed, **mobile}
    checks = 0
    for side in ("left", "right"):
        moving_names = {
            side + "_" + key for key in ("arm", "pinch", "axle", "head", "spacer")
        }
        for name in sorted(moving_names):
            part = fixed[name]
            bounds = part.BoundingBox()
            radius = max(
                hypot(y - PIVOT, z - AXLE)
                for y in (bounds.ymin, bounds.ymax)
                for z in (bounds.zmin, bounds.zmax)
            )
            for key, other in env.items():
                if key in moving_names or key in (
                    side + "_pivot_spacer",
                    side + "_pivot",
                ):
                    continue
                if separating_bound(bounds, other.BoundingBox()) > radius * radians(8):
                    continue
                checks += prove(
                    lambda angle, part=part: part.rotate(
                        (0, PIVOT, AXLE), (1, PIVOT, AXLE), -angle
                    ),
                    other,
                    radians(radius),
                    0,
                    8,
                    name + "/" + key,
                )
    print(f"Independent arm lifts 0 to 8 degrees, {checks} interval checks")

    lid = fixed["window"]
    checks = 0
    for name, other in env.items():
        if name == "window":
            continue
        b = other.BoundingBox()
        if b.xmin > 179.5 or b.xmax < -179.5 or b.zmax < 96 or b.ymax < 7:
            continue
        checks += prove(
            lambda angle: lid.rotate(HINGE, (1, 110, 112), -angle),
            other,
            radians(103),
            0,
            85,
            "lid/" + name,
        )
    print(f"Hinged window 0 to 85 degrees, {checks} interval checks")


def main():
    parts = cabinet_frame()
    del parts["insert"]
    parts.update(gantry())
    mounts, slide = installed()
    parts.update(pack(mounts))
    check({**parts, **moving(0, 0, 12), **pack(slide)})
    fixed = solids(parts)
    carriage_sweep(fixed, slide)
    lift_sweep()
    service(fixed)
    for x in (LEFT, RIGHT):
        side = "left" if x < 0 else "right"
        movable = solids(moving(x, 0, 12))
        for a, b, minimum in [
            ("belt_link", "window", 0.9),
            ("block", side + "_stand", 1.4),
            ("barrel", side + "_pinch", 1.5),
            ("carriage", side + "_arm", 1.9),
        ]:
            gap = movable[a].distance(fixed[b])
            clear(a + "/" + b, gap, minimum)
            print(f"X{x:+} {a} to {b}: {gap:.3f} mm")


if __name__ == "__main__":
    main()
