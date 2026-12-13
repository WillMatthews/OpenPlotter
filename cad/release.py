"""Optional common grip release using M6 studding and keyed toe cams."""

import json
from math import acos, asin, cos, degrees, hypot, pi, radians, sin

import cadquery as cq
from batch import assembled
from case import on_bed
from jig import PIN_HEIGHT, clevis, vertical
from motion import moving
from rig import AXLE, NIP, OUT, PAPER, PIVOT, SPRING, TRACK, block, check, round_x, tube
from sweep import carriage_sweep, installed, pack, prove, separating_bound, solids
from verify import check_stl

DEST = OUT / "release"
Y, Z = -15.5, 40.5
HOME = 44
END = 14
AF = 10.1
TRAVEL = HOME - END
TOE = 21.2
SHOE = 4
HEAD = 2.75
STOP = 26
GAP = 4
PIN = PIVOT - SPRING


def toe(angle):
    a = radians(HOME - angle)
    return Y - TOE * sin(a), Z + TOE * cos(a)


def follower(lift):
    a = radians(lift)
    return PIVOT - PIN * cos(a), AXLE + PIN * sin(a)


def gap(angle, lift):
    y, z = toe(angle)
    p, q = follower(lift)
    return hypot(p - y, q - z) - SHOE - HEAD


def lift_for(angle):
    if gap(angle, 0) >= 0:
        return 0.0
    low, high = 0.0, 8.0
    if gap(angle, high) < 0:
        raise ValueError("overtravel")
    for _ in range(46):
        mid = (low + high) / 2
        if gap(angle, mid) > 0:
            high = mid
        else:
            low = mid
    return (high + low) / 2


def twist(shape, angle, y=Y, z=Z):
    return shape.rotate((0, y, z), (1, y, z), -angle)


def hexagon(x, y, z, length, af):
    return (
        cq.Workplane("YZ", origin=(x - length / 2, y, z))
        .polygon(6, af / cos(pi / 6))
        .extrude(length)
    )


def nut(x, y, z, length=5, af=10, d=6):
    return hexagon(x, y, z, length, af).cut(round_x(x, y, z, length + 1, d))


def cam():
    x, w = 162.925, 5.35
    # Build at top dead centre, then move to the closed stop.
    p = round_x(x, Y, Z, w, 16)
    p = p.union(block(x, Y, Z + TOE / 2, w, SHOE * 2, TOE))
    p = p.union(round_x(x, Y, Z + TOE, w, SHOE * 2))
    return twist(p, -HOME).cut(hexagon(x, Y, Z, 8, AF))


def handle():
    x, w = -214.35, 8.7
    p = block(x, Y - 27, Z, w, 54, 16).union(round_x(x, Y - 54, Z, w, 16))
    p = twist(p, -24).union(round_x(x, Y, Z, w, 22))

    # An annular sector and two round ends form the stop slot.
    def sector(width, r):
        def loc(rad, f):
            return Y + rad * cos(radians(TRAVEL * f)), Z + rad * sin(
                radians(TRAVEL * f)
            )

        r0, r1 = STOP - r, STOP + r
        arc = (
            cq.Workplane("YZ", origin=(x - width / 2, 0, 0))
            .moveTo(*loc(r0, 0))
            .lineTo(*loc(r1, 0))
            .threePointArc(loc(r1, 0.5), loc(r1, 1))
            .lineTo(*loc(r0, 1))
            .threePointArc(loc(r0, 0.5), loc(r0, 0))
            .close()
            .extrude(width)
        )
        for f in (0, 1):
            arc = arc.union(round_x(x, *loc(STOP, f), width, r * 2))
        return arc

    p = p.union(block(x, Y + 12, Z + 1, w, 25, 15)).union(sector(w, 8))
    p = p.cut(sector(w + 2, 3.1))
    return p.cut(hexagon(x, Y, Z, w + 2, AF))


def frame():
    items = assembled()
    base = items["base"][0]
    for s in (-1, 1):
        base = base.cut(vertical(s * 156, SPRING, -13, 14, 4.5))
        base = base.cut(vertical(s * 156, SPRING, -13, 5, 8.4))
    items["base"] = (base, "wood", None)
    for hand in ("left", "right"):
        name = hand + "_cheek"
        items[name] = (items[name][0].cut(round_x(0, Y, Z, 380, 8.2)), "blue", "side")
    side = items["sideL"][0].cut(round_x(-206, Y, Z, 10, 9))
    items["sideL"] = (side.cut(round_x(-206, Y + STOP, Z, 10, 4.3)), "bone", "side")
    # The jig's axle and pivot layout is reproduced with actual fastener lengths.
    for hand in ("left", "right"):
        for key in ("axle", "head", "pivot", "pivot_spacer"):
            del items[hand + "_" + key]
    fixed, _ = installed()
    items.update(pack(fixed))
    items.update(moving(0, 4, 12))
    items["shelf"] = (block(0, 110, -29.5, 600, 300, 25), "wood", None)
    items["sheet"] = (block(0, -102, NIP + PAPER / 2, 297, 210, PAPER), "paper", None)
    return items


def release(angle=0, adjustment=GAP):
    if not 0 <= adjustment <= 4.5:
        raise ValueError("clevis setting outside 0–4.5")
    lift = lift_for(angle)
    parts = {}

    def add(n, p, color="grey", bed=None):
        parts[n] = (p, color, bed)

    add("crossrod", round_x(-24, Y, Z, 410, 6))
    add("lever", twist(handle(), angle), "sun", "side")
    add("drive_key", twist(nut(-216.5, Y, Z), angle))
    add("drive_washer", tube(-219.5, Y, Z, 1, 14, 6.4))
    add("drive_lock", twist(nut(-222.5, Y, Z), angle))
    sy = Y + STOP
    add("stop_bolt", round_x(-216.5, sy, Z, 25, 4).union(round_x(-202, sy, Z, 4, 7)))
    add("stop_in", tube(-209.5, sy, Z, 1, 12, 4.3))
    add("stop_out", tube(-219.5, sy, Z, 1, 12, 4.3))
    add("stop_sleeve", tube(-214.5, sy, Z, 9, 6, 4.25), "slate", "side")
    add("stop_lock", nut(-222.5, sy, Z, 5, 7, 4))
    for sign, label in [(-1, "L"), (1, "R")]:

        def pair(name, shape, color="grey", bed=None, *, sign=sign, label=label):
            add(name + label, shape if sign > 0 else shape.mirror("YZ"), color, bed)

        def rotate(name, shape, *, pair=pair):
            pair(name, twist(shape, angle))

        def arm(name, shape, color="grey", bed=None, *, pair=pair):
            pair(name, twist(shape, lift, PIVOT, AXLE), color, bed)

        pair("cam", twist(cam(), angle), "orange", "side")
        pair("journal", tube(171, Y, Z, 10, 8, 6.3), "slate", "side")
        rotate("key", nut(162.5, Y, Z))
        rotate("shim", tube(159.5, Y, Z, 1, 12, 6.4))
        rotate("jam", nut(156.5, Y, Z))
        pair(
            "pivot",
            round_x(169.5, PIVOT, AXLE, 35, 5).union(
                round_x(149.5, PIVOT, AXLE, 5, 8.5)
            ),
        )
        pair("pivot_lock", nut(178.5, PIVOT, AXLE, 5, 8, 5))
        pair("pivot_bush", tube(163, PIVOT, AXLE, 6, 10, 5.25), "slate", "side")
        arm("axle", round_x(145, 0, AXLE, 30, 4).union(round_x(162, 0, AXLE, 4, 7)))
        arm("axle_washer", tube(137, 0, AXLE, 1, 6, 4.2), "slate", "side")
        arm("axle_lock", nut(134, 0, AXLE, 5, 7, 4))
        arm(
            "top",
            round_x(153, SPRING, AXLE, 14, 3).union(
                round_x(161.5, SPRING, AXLE, 3, HEAD * 2)
            ),
        )
        arm("top_lock", nut(150.1, SPRING, AXLE, 3.8, 5.5, 3))
        pair("clevis", clevis().translate((TRACK, 0, adjustment)), "blue", "flat")
        pair(
            "screw",
            vertical(156, SPRING, -8, 25, 4).union(vertical(156, SPRING, -12, 4, 8)),
        )
        seat = (
            cq.Workplane("XY", origin=(156, SPRING, adjustment + 4))
            .polygon(6, 7 / cos(pi / 6))
            .extrude(3.2)
        )
        seat = seat.rotate((156, SPRING, 0), (156, SPRING, 1), 30)
        pair("seat", seat.cut(vertical(156, SPRING, adjustment + 3, 6, 4)))
        bottom = PIN_HEIGHT + adjustment
        pair(
            "lower_pin",
            round_x(156.25, SPRING, bottom, 10, 2.5).union(
                round_x(162.75, SPRING, bottom, 3, 5.5)
            ),
        )
        p, q = follower(lift)
        # Ø6 coil plus lateral drift. Reserve 9 mm for each end hook.
        pair(
            "spring",
            vertical(156, SPRING, bottom + 9, q - bottom - 18, 6 + 2 * (p - SPRING)),
            "black",
        )
    return parts


def combined(items, angle=0, adjustment=GAP):
    lift = lift_for(angle)
    merged = {**items, **release(angle, adjustment)}
    for hand in ("left", "right"):
        for key in ("pinch", "arm", "spacer"):
            name = hand + "_" + key
            part, color, bed = merged[name]
            merged[name] = (twist(part, lift, PIVOT, AXLE), color, bed)
    return merged


def force(angle, *, sense=1, preload=5.2, rate=0.35, mu=0.20, journal=0.12):
    """One side. Positive torque increases hand angle, including on return."""
    lift = lift_for(angle)
    y, z = toe(angle)
    q, h = follower(lift)
    sy, sz = SPRING - q, PIN_HEIGHT + GAP - h
    span = hypot(sy, sz)
    tension = preload + rate * (span - (AXLE - PIN_HEIGHT - GAP))
    if not lift:
        return tension, 0.0, 0.0
    # Normal from toe to screw. Both velocity fields refer to their common
    # contact point, accounting for the friction moment on the screw head.
    ny, nz = (q - y) / (HEAD + SHOE), (h - z) / (HEAD + SHOE)
    u, v = y + SHOE * ny, z + SHOE * nz

    def moment(cy, cz, fy, fz):
        return fy * (v - cz) - fz * (u - cy)

    ratio = moment(Y, Z, ny, nz) / moment(PIVOT, AXLE, ny, nz)
    slip = moment(Y, Z, nz, -ny) - ratio * moment(PIVOT, AXLE, nz, -ny)
    f = mu * sense * (1 if slip > 0 else -1)
    fy, fz = ny + f * nz, nz - f * ny
    demand = tension * (sz * (q - PIVOT) - sy * (h - AXLE)) / span
    arm = moment(PIVOT, AXLE, fy, fz)
    if arm <= 0:
        raise ValueError("frictional jam")
    normal = demand / arm
    torque = normal * (moment(Y, Z, fy, fz) + sense * journal * 3 * hypot(fy, fz))
    return tension, normal, torque


def release_state(left, right):
    """Bench diagnostic from two measured cam angles, independent of lever travel."""
    status = []
    for a in (left, right):
        t = lift_for(a)
        lift = PIVOT * sin(radians(t))
        reverse_load = force(a, mu=0, journal=0)[-1]
        status.append(
            {"cam_deg": a, "wheel_lift_mm": lift, "past_peak": reverse_load < 0}
        )
    allowed = all(
        s["past_peak"] and s["wheel_lift_mm"] >= 1.5 and s["cam_deg"] <= TRAVEL + 0.5
        for s in status
    )
    return {"cams": status, "clearance_screen": allowed}


def simulate():
    result = {}
    angles = [i / 20 for i in range(20 * TRAVEL + 1)]
    lifts = [lift_for(a) for a in angles]
    peak = max(lifts)
    lifts_mm = [PIVOT * sin(radians(t)) for t in lifts]
    if min(gap(a, t) for a, t in zip(angles, lifts, strict=True)) < -1.0e-7:
        raise ValueError("cam inside follower")
    if min(lifts_mm[-1], lifts_mm[-41]) < 2 or peak > 8:
        raise ValueError("check grip clearance")
    result["geometry"] = {
        "first_loaded_deg": min(a for a, t in zip(angles, lifts, strict=True) if t > 0),
        "peak_at_deg": angles[lifts.index(peak)],
        "peak_arm_deg": peak,
        "peak_lift_mm": max(lifts_mm),
        "open_lift_mm": lifts_mm[-1],
        "closed_toe_mm": gap(0, 0),
        "overcentre_deg": TRAVEL - angles[lifts.index(peak)],
        "spring_travel_mm": PIN * sin(radians(peak)),
        "stop_free_deg": degrees(2 * asin(0.1 / (2 * STOP))),
        "key_half_play_deg": 30 - degrees(acos(AF * cos(pi / 6) / 10)),
    }
    for name, case in [
        ("ideal", {"mu": 0, "journal": 0}),
        ("nominal", {}),
        ("heavy", {"preload": 7, "rate": 0.6, "mu": 0.35, "journal": 0.25}),
    ]:
        pulls = [force(a, **case) for a in angles]
        returns = [force(a, sense=-1, **case) for a in angles]
        torque = 2 * max(abs(row[2]) for row in pulls + returns)
        # Effective root diameter and elastic properties are assumptions.
        diameter = 4.7
        j = pi * diameter**4 / 32
        twist_deg = degrees((325 * torque / 2 + 54 * torque) / (79000 * j))
        load = max(n for _, n, _ in pulls + returns)
        a = 171 - 162.925
        span = 342
        bend = load * a * (3 * span**2 - 4 * a**2) / (24 * 2e5 * j / 2)
        sag = 5 * 0.0022 * span**4 / (384 * 2e5 * j / 2)
        result[name] = {
            "pinch_per_wheel_N": PIN * pulls[0][0] / PIVOT,
            "peak_spring_N": max(t for t, _, _ in pulls),
            "peak_contact_N": load,
            "peak_rod_Nmm": torque,
            "peak_open_Nmm": 2 * max(t[2] for t in pulls),
            "peak_close_Nmm": -2 * min(t[2] for t in returns),
            "end_open_Nmm": 2 * pulls[-1][2],
            "peak_hand_N": torque / 54,
            "twist_deg": twist_deg,
            "torsion_MPa": torque * diameter / (2 * j),
            "midshaft_bending_mm": bend,
            "midshaft_weight_mm": sag,
        }
    geo = result["geometry"]
    for name in ("nominal", "heavy"):
        case = result[name]
        case["angle_reserve_deg"] = (
            geo["overcentre_deg"]
            - 2 * geo["key_half_play_deg"]
            - case["twist_deg"]
            - geo["stop_free_deg"]
        )
    result["fault_tests"] = {
        "fully_open": release_state(TRAVEL, TRAVEL),
        "stuck": release_state(TRAVEL, 0),
        "late": release_state(TRAVEL, TRAVEL - 6),
        "stop_missing": release_state(TRAVEL + 5, TRAVEL + 5),
    }
    for name, case in result["fault_tests"].items():
        if case["clearance_screen"] != (name == "fully_open"):
            raise ValueError("cam position diagnostic failed")
    if result["ideal"]["end_open_Nmm"] >= 0:
        raise ValueError("open stop is not past peak lift")
    return result


def audit(items):
    """Closed carriage stroke and rotating parts near stationary hardware."""
    excluded = set(moving(0, 0)) | {"sheet"}
    static = {k: v for k, v in items.items() if k not in excluded}
    carriage_sweep(solids(static), installed()[1])
    home = solids(items)
    fingers = {
        f"{side}_{key}"
        for side in ("left", "right")
        for key in ("arm", "pinch", "spacer")
    }
    fingers.update(
        key + letter
        for key in ("top", "top_lock", "axle", "axle_lock", "axle_washer")
        for letter in "LR"
    )
    rotating = {"lever", "camL", "camR", "jamL", "jamR"}
    coaxial = {
        "crossrod",
        "stop_sleeve",
        "drive_key",
        "drive_lock",
        "drive_washer",
        "shimL",
        "shimR",
        "keyL",
        "keyR",
    }
    # Preload range, full hook region and static journal radius.
    guards = {k: v for k, v in home.items() if k not in fingers | rotating | coaxial}
    for s, label in [(-1, "L"), (1, "R")]:
        guards["spring" + label] = vertical(s * 156, SPRING, 32, 26, 6.45).val()
        guards["clevis" + label] = block(s * 156, SPRING, 16.25, 10.5, 13, 32.5).val()
        guards["pin_env" + label] = block(s * 162.75, SPRING, 25.5, 3, 5.5, 10.5).val()
    n = 0
    for name in sorted(fingers | rotating):
        obj = home[name]
        box = obj.BoundingBox()
        y, z, limit = (Y, Z, TRAVEL) if name in rotating else (PIVOT, AXLE, 5)
        radius = max(
            hypot(j - y, k - z)
            for j in (box.ymin, box.ymax)
            for k in (box.zmin, box.zmax)
        )
        for key, target in guards.items():
            # Same-axis sliding interfaces, or intentional sheet contacts.
            if name in fingers and key in {"pivotL", "pivotR"}:
                continue
            if name.endswith("_pinch") and key == "sheet":
                continue
            if name.endswith("_arm") and key.startswith("spring"):
                continue
            if name.startswith("top") and key.startswith("spring"):
                continue
            b = target.BoundingBox()
            if (
                box.xmin >= b.xmax - 1e-6
                or box.xmax <= b.xmin + 1e-6
                or separating_bound(box, b) > radius * radians(limit)
            ):
                continue
            n += prove(
                lambda a, obj=obj, y=y, z=z: twist(obj, a, y, z),
                target,
                radians(radius),
                0,
                limit,
                name + "/" + key,
            )
    return n


def coupon():
    slab = block(0, 0, 0, 66, 18, 4)
    for i in range(4):
        bore = hexagon(0, -24 + i * 16, 0, 8, AF - 0.15 + i * 0.1)
        slab = slab.cut(
            bore.rotate((0, 0, 0), (0, 1, 0), 90).rotate((0, 0, 0), (0, 0, 1), -90)
        )
    return slab.cut(vertical(-30, -6, -3, 6, 1.8))


def drawing():
    title = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="495" viewBox="0 0 720 330">'
    src = [
        title,
        '<rect width="720" height="330" fill="#faf8f2"/>',
        '<g font-family="sans-serif" fill="#1d3544"><text x="25" y="30" font-size="20" font-weight="bold">OpenPlotter  /  pinch release</text>',
        '<text x="25" y="51" font-size="12">Right side, front to the left. Cam on the outside of each arm. Covers and spacers hidden.</text>',
    ]
    for offset, angle in ((180, 0), (535, TRAVEL)):
        lift = lift_for(angle)
        y, z = toe(angle)
        p, h = follower(lift)
        lift_mm = PIVOT * sin(radians(lift))
        name = "GRIP" if not angle else "RELEASE"
        src.append(f"""<g transform="translate({offset} 371) scale(3.9 -3.9)">
<path d="M-37 {NIP:.2f}H35" stroke="#299a91" stroke-width=".55"/>
<circle r="8.3" cy="46" fill="#b8925d"/>
<circle r="4" cy="46" fill="#677880"/>
<path d="M{p:.3f} {h:.3f} L-25 27" stroke="#1d3544" stroke-width="2" stroke-dasharray=".65 1.1"/>
<path d="M{p:.3f} {h:.3f} L-25 27" stroke="#1d3544" stroke-width=".4"/>
<rect x="-30" y="22" width="10" height="8" rx="2" fill="#526779"/>
<g transform="rotate({-lift:.3f} 27 62.4)">
<circle cy="62.4" r="8" fill="#172f3e"/>
<rect x="-34" y="55.4" width="68" height="14" rx="4" fill="#658e97" fill-opacity=".83"/>
<circle cy="62.4" cx="27" r="2.5" fill="#e7e7d9"/>
<circle cy="62.4" r="3.5" fill="#e7e7d9"/>
<circle cy="62.4" cx="-25" r="2.75" fill="#203745"/>
</g>
<path d="M{Y} {Z} L{y:.3f} {z:.3f}" stroke="#d0643e" stroke-width="8" stroke-linecap="round"/>
<circle cx="{Y}" cy="{Z}" r="8" fill="#d0643e"/>
<circle cx="{Y}" cy="{Z}" r="5" fill="#ede3ce"/>
<circle cx="{Y}" cy="{Z}" r="3" fill="#1d3544"/>
</g>
<text text-anchor="middle" x="{offset}" y="311" font-size="14">{name}   /   {angle}° handle   /   {lift_mm:.2f} mm lift</text>""")
    (DEST / "positions.svg").write_text("".join(src) + "</g></svg>")


def export():
    DEST.mkdir(parents=True, exist_ok=True)
    result = simulate()
    drawing()
    items = frame()
    parts = release()
    # Export just the drive subassembly. Include the revised wall and pilot holes.
    core = {
        k: v
        for k, v in items.items()
        if k in {"base", "shaft", "sideL", "deck"}
        or k.startswith(("left_", "right_"))
        and k.split("_", 1)[1] in {"cheek", "bearing", "arm", "pinch", "grit", "spacer"}
    }
    model = cq.Assembly(name="GripRelease")
    print_parts = {}
    for n, (part, _, bed) in {**core, **parts}.items():
        model.add(part, name=n)
        if bed and (n in parts or n in {"left_cheek", "right_cheek", "sideL"}):
            print_parts[n] = (part, bed)
    print_parts["key_coupon"] = (coupon(), "flat")
    for n, (part, bed) in print_parts.items():
        path = DEST / f"{n}.stl"
        cq.exporters.export(on_bed(part, bed), str(path), tolerance=0.02)
        check_stl(path)
    target = DEST / "release.step"
    model.export(str(target))
    imported = cq.importers.importStep(str(target)).solids().vals()
    if len(imported) != len(parts) + len(core) or not all(
        s.isValid() for s in imported
    ):
        raise ValueError("release STEP failed readback")
    print(
        f"{len(imported)} solids read back, {len(print_parts)} print meshes verified",
        flush=True,
    )
    home = {**items, **parts}
    check(home)
    check(combined(items, TRAVEL, 0))
    check(combined(items, result["geometry"]["peak_at_deg"], 4.5))
    print("closed, maximum and stop poses verified", flush=True)
    result["intervals"] = audit(home)
    print("Release sweep", result["intervals"])
    (DEST / "screen.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    export()
