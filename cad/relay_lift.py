"""Spring-loaded, bearing-guided transfer lift. Dimensions in mm."""

import json
from functools import cache
from math import acos, cos, degrees, pi, radians, sin

import auxiliary as aux
import cadquery as cq
import feeder as f
from batch import assembled
from case import on_bed
from jig import vertical
from release import hexagon, nut
from rig import OUT, block, check, round_x, tube
from verify import check_stl

DEST = OUT / "relay_lift"
X, Y, Z = 158.5, f.TRANSFER_Y, f.TRANSFER_DOWN
SHAFT = 84.7
THROW = 2.6
RADIUS = 8.2
START = -115
END = 12
TRAVEL = END - START
UP = f.TRANSFER_LIFT
CEILING = SHAFT + RADIUS + THROW * cos(radians(END)) - UP
TOP = CEILING + 2.5
CAP = 104
STOP = 14
SHAFT_KEY = 7.1
SPRING_FREE = 15.88
SPRING_RATE = 0.18
SPRING_SEAT = CAP + 2.2
SPRING_BASE = TOP - 1.2
SHIM = 1.0


def rise(turn):
    if turn == TRAVEL:
        return UP
    return max(0.0, SHAFT + THROW * cos(radians(START + turn)) + RADIUS - CEILING)


def turn_for(lift):
    if not 0 <= lift <= rise(-START):
        raise ValueError("transfer lift outside dial travel")
    if lift == UP:
        return TRAVEL
    if lift == 0:
        return 0.0
    return -START - degrees(acos((CEILING + lift - SHAFT - RADIUS) / THROW))


def rotated(part, turn):
    return part.rotate((0, Y, SHAFT), (1, Y, SHAFT), turn)


@cache
def support():
    # Full-depth side rails above the unchanged 26 mm mounting foot.
    body = block(X, Y, 26.9, 12, 26, 53.8)
    for sign in (-1, 1):
        body = body.cut(vertical(X, Y + sign * 8, -1, 20, 3.2))
        rail = block(X, Y + sign * 17.225, 76, 12, 7.55, 56)
        rail = rail.union(block(X, Y + sign * 13, 50.5, 12, 3, 5))
        rail = rail.cut(block(X, Y + sign * 14, 80, 5.4, 2.6, 56))
        rail = rail.cut(vertical(X, Y + sign * 17.5, 94, 12, 2.5))
        rail = rail.cut(round_x(156, Y + sign * 17.5, SHAFT, 10, 2.5))
        body = body.union(rail)
    return body


@cache
def slider():
    # Carried by the rails. Seat the 688 bearing on the inboard face.
    p = block(X, Y, (54.2 + TOP) / 2, 12, 26.4, TOP - 54.2)
    for sign in (-1, 1):
        p = p.union(block(X, Y + sign * 14, 75, 5, 2, 38))
        p = p.cut(round_x(162, Y + sign * aux.LUG, Z, 6, 2.5))
    p = p.cut(round_x(X, Y, Z, 16, 11))
    p = p.cut(round_x(154.5, Y, Z, 6, 16.1))
    p = p.cut(block(X, Y, (CEILING + 74.2) / 2, 14, 22.2, CEILING - 74.2))
    return p.cut(vertical(X, Y, SPRING_BASE, 2, 5.4))


@cache
def cap():
    p = block(X, Y, CAP + 1.6, 12, 42, 3.2)
    p = p.cut(vertical(X, Y, CAP - 1, 3.2, 5.4))
    for sign in (-1, 1):
        y = Y + sign * 17.5
        p = p.cut(vertical(X, y, CAP - 1, 6, 3.4))
        p = p.cut(cq.Solid.makeCone(1.7, 3.1, 1.4, cq.Vector(X, y, CAP + 1.8)))
    return p


@cache
def bearing_plate():
    p = block(149.25, Y, SHAFT, 6.5, 42, 11.5)
    p = p.cut(round_x(149, Y, SHAFT, 9, 4.3))
    for sign in (-1, 1):
        p = p.cut(round_x(149, Y + sign * 17.5, SHAFT, 9, 3.3))
    return p


@cache
def cam():
    centre = rotated(round_x(157.25, Y, SHAFT + THROW, 8.5, 2 * RADIUS), START)
    return centre.cut(hexagon(157.25, Y, SHAFT, 11, SHAFT_KEY))


@cache
def dial():
    x = -214.0
    p = round_x(x, Y, SHAFT, 8, 46)
    for i in range(18):
        a = radians(i * 20)
        p = p.cut(round_x(x, Y + 24 * cos(a), SHAFT + 24 * sin(a), 12, 5))

    def xy(radius, part):
        return (
            Y + radius * cos(radians(-TRAVEL * part)),
            SHAFT + radius * sin(radians(-TRAVEL * part)),
        )

    r = 2.6
    s = (
        cq.Workplane("YZ", origin=(x - 5, 0, 0))
        .moveTo(*xy(STOP - r, 0))
        .lineTo(*xy(STOP + r, 0))
        .threePointArc(xy(STOP + r, 0.5), xy(STOP + r, 1))
        .lineTo(*xy(STOP - r, 1))
        .threePointArc(xy(STOP - r, 0.5), xy(STOP - r, 0))
        .close()
        .extrude(10)
    )
    for part in (0, 1):
        s = s.union(round_x(x, *xy(STOP, part), 10, 2 * r))
    # Tap only when adding the external bench horn.
    p = p.cut(round_x(-216, Y, SHAFT + 10, 6, 1.6))
    # Recessed index dot is on the outboard face.
    p = p.cut(round_x(x - 3, Y - 15, SHAFT, 3, 3.2))
    return p.cut(s).cut(hexagon(x, Y, SHAFT, 10, SHAFT_KEY))


def lifted(turn=TRAVEL):
    if not 0 <= turn <= TRAVEL:
        raise ValueError("outside dial stops")
    lift = rise(turn)
    parts = {}

    def add(n, p, color="grey", bed=None):
        parts[n] = p, color, bed

    add("relay_crossrod", round_x(-28, Y, SHAFT, 400, 4))
    add("relay_dial", rotated(dial(), turn), "sun", "side")
    add("dial_key", rotated(nut(-216.7, Y, SHAFT, 3.2, 7, 4), turn))
    add("dial_washer", tube(-218.7, Y, SHAFT, 0.8, 10, 4.3))
    add("dial_lock", rotated(nut(-220.7, Y, SHAFT, 3.2, 7, 4), turn))
    stop = Y + STOP
    add(
        "dial_stop",
        round_x(-214, stop, SHAFT, 20, 3).union(round_x(-202.5, stop, SHAFT, 3, 5.5)),
    )
    add("dial_sleeve", tube(-214, stop, SHAFT, 9, 5, 3.2), "ink", "side")
    add("dial_inner", tube(-209.25, stop, SHAFT, 0.5, 9, 3.2))
    add("dial_outer", tube(-218.75, stop, SHAFT, 0.5, 9, 3.2))
    add("dial_stop_nut", nut(-221, stop, SHAFT, 4, 5.5, 3))
    hub = cam()
    for sign, label in [(-1, "L"), (1, "R")]:

        def pair(name, p, color="grey", bed=None, *, sign=sign, label=label):
            add(name + label, p if sign > 0 else p.mirror("YZ"), color, bed)

        def up(name, p, color="grey", bed=None, *, pair=pair):
            pair(name, p.translate((0, 0, lift)), color, bed)

        pair("transfer", support(), "slate", "side")
        up("relay_block", slider(), "bone", "side")
        up("relay_bearing", tube(155, Y, Z, 5, 16, 8))
        up("relay_collar", tube(149.2, Y, Z, 5, 14, 8))
        up("relay_shim", tube(152.15, Y, Z, 0.7, 10.5, 8.2))
        pair("relay_cap", cap(), "slate", "flat")
        pair("relay_journal", bearing_plate(), "ink", "side")
        pair("relay_cam", rotated(hub, turn), "orange", "side")
        pair("relay_key", rotated(nut(159.9, Y, SHAFT, 3.2, 7, 4), turn))
        pair("relay_ring", tube(161.9, Y, SHAFT, 0.8, 10, 4.3))
        pair("relay_lock", rotated(nut(163.9, Y, SHAFT, 3.2, 7, 4), turn))
        seat = SPRING_SEAT
        if sign < 0:
            seat -= SHIM
            pair("spring_trim", vertical(X, Y, seat, SHIM, 5), "sun", "flat")
        pair(
            "relay_spring",
            vertical(X, Y, SPRING_BASE + lift, seat - SPRING_BASE - lift, 4.78),
            "black",
        )
        for s in (-1, 1):
            y = Y + s * 17.5
            pair(
                f"journal_bolt{s}",
                round_x(152, y, SHAFT, 12, 2.45).union(
                    round_x(144.5, y, SHAFT, 3, 5.5)
                ),
            )
            head = cq.Solid.makeCone(1.5, 3.0, 1.5, cq.Vector(X, y, CAP + 1.7))
            pair(f"cap_bolt{s}", vertical(X, y, CAP - 6.8, 8.5, 2.45).union(head))
    return parts


def install(items, lift=UP, *, turn=None):
    """Copy a machine with auxiliary drives already installed. Replace only this stage."""
    result = items.copy()
    if turn is None:
        turn = turn_for(lift)
    lift = rise(turn)
    wall, color, bed = items["sideL"]
    wall = wall.cut(round_x(-206.5, Y, SHAFT, 10, 6))
    wall = wall.cut(round_x(-206.5, Y + STOP, SHAFT, 10, 3.3))
    result["sideL"] = (wall, color, bed)
    result.update(lifted(turn))
    for name, data in aux.drives(lift).items():
        if not name.startswith("relay_"):
            continue
        p, color, bed = data
        if "stud" in name:
            # Clamp the cradle against the moving block. A 0.5 washer takes
            # up the previous 0.2 sliding gap and backs off the stud 0.3.
            p = p.translate((0.3, 0, Z + lift - p.val().BoundingBox().center.z))
            y = p.val().BoundingBox().center.y
            result[name + "_washer"] = (
                tube(169.55, y, Z + lift, 0.5, 7, 3.2),
                "grey",
                None,
            )
        result[name] = (p, color, bed)
    for label in "LR":
        name = "relay_tyre" + label
        p, color, bed = items[name]
        result[name] = (
            p.translate((0, 0, Z + lift - p.val().BoundingBox().center.z)),
            color,
            bed,
        )
    return result


def mounted(lift=UP):
    return install(aux.modify(assembled()) | aux.drives(lift), lift)


def servo_trial(turn):
    """Optional envelope for a separately supported coaxial servo and trial horn."""
    horn = block(-231, Y, SHAFT + 5, 2, 5, 10).union(round_x(-231, Y, SHAFT + 10, 2, 5))
    horn = horn.union(round_x(-231, Y, SHAFT, 2, 8))
    hole = (
        cq.Workplane("YZ", origin=(-233, Y, SHAFT + 10)).slot2D(3.5, 2.3, 90).extrude(5)
    )
    horn = horn.cut(hole)
    bolt = round_x(-223, Y, SHAFT + 10, 18, 1.55).union(
        round_x(-233, Y, SHAFT + 10, 2, 3.8)
    )
    sleeve = tube(-224, Y, SHAFT + 10, 12, 4, 2.25)
    body = block(-253.5, Y + 6, SHAFT, 29, 23, 12.2).union(
        round_x(-235.5, Y, SHAFT, 7, 5)
    )
    return {
        "servo_space": (body, "blue", None),
        "horn_space": (rotated(horn, turn), "slate", None),
        "horn_spacer": (rotated(sleeve, turn), "slate", None),
        "horn_bolt": (rotated(bolt, turn), "grey", None),
    }


def moving_mass():
    """Estimate grams and motor-side first moment from part volumes."""
    drive = aux.drives()

    def grams(shape, density):
        return shape.val().Volume() * density / 1000

    both = grams(drive["relay_axle"][0], 2.70) + 2 * (
        grams(slider(), 0.95)
        + grams(tube(0, 0, 0, 20, 20, 8), 1.1)
        + 3.5
        + grams(tube(0, 0, 0, 5, 14, 8), 7.85)
        + grams(tube(0, 0, 0, 0.7, 10.5, 8.2), 7.85)
    )
    # Motor, cradle, insert, two studs and washers, slack wiring.
    extra = {
        184: 10.0,
        179: grams(drive["relay_cradle"][0], 0.95),
        162: grams(drive["relay_insert"][0], 1.1),
        166: 2.25,
        190: 1.5,
    }
    return both + sum(extra.values()), sum(x * g for x, g in extra.items())


def pressure(trim, mass, moment, lift):
    # Two identical springs with optional left preload correction.
    compression = SPRING_FREE - (SPRING_SEAT - SPRING_BASE - lift)
    total = (2 * compression + trim) * SPRING_RATE + mass * 0.00981
    residual = moment * 0.00981 - X * trim * SPRING_RATE
    return total, residual


def torque(turn, sign, mass, moment, mu, guide, drag, trim):
    a = radians(START + turn)
    lift = rise(turn)
    if lift == 0:
        return 0.0
    load, _ = pressure(trim, mass, moment, lift)
    # Friction on the cam flat reverses with shaft motion. Guide friction
    # follows the vertical slider and changes sign past dead centre.
    dy = -THROW * sin(a)
    direction = 1 if sign * dy >= 0 else -1
    normal = (load + direction * drag) / (1 - direction * mu * guide)
    return normal * (dy + sign * (mu * (RADIUS + THROW * cos(a)) + 0.15 * 2))


def diagnosis(left, right, obstruction=0):
    levels = [min(rise(left), UP + 1), min(rise(right), UP + 1) - obstruction]
    return {
        "lift_mm": levels,
        "ready": min(levels) >= 2.8
        and abs(levels[0] - levels[1]) <= 0.2
        and min(left, right) > -START
        and max(left, right) <= TRAVEL + 0.5,
    }


def simulate():
    result = {}
    mass, moment = moving_mass()
    rows = [i * 0.1 for i in range(TRAVEL * 10 + 1)]
    result["travel"] = {
        "settled_mm": rise(TRAVEL),
        "peak_mm": rise(-START),
        "free_down_mm": CEILING - (SHAFT + RADIUS + THROW * cos(radians(START))),
        "slot_side_mm": 11.1 - RADIUS - THROW,
        "slot_bottom_mm": min(
            SHAFT + THROW * cos(radians(START + t)) - RADIUS - 74.2 - rise(t)
            for t in rows
        ),
        "roof_mm": 108 - CAP - 3.2,
        "minimum_spring_mm": SPRING_SEAT - SHIM - SPRING_BASE - rise(-START),
        "peak_spring_N": (SPRING_FREE - SPRING_SEAT + SHIM + SPRING_BASE + rise(-START))
        * SPRING_RATE,
    }
    if (
        min(result["travel"].values()) <= 0
        or result["travel"]["minimum_spring_mm"] < SPRING_FREE - 11.84
    ):
        raise ValueError("check slot clearance or spring travel")
    result["moving_mass_g"] = mass
    for name, trim in [("stock", 0), ("trimmed", SHIM)]:
        load, residual = pressure(trim, mass, moment, 0)
        result[name] = {
            "total_N": load,
            "left_N": (load - residual / 80) / 2,
            "right_N": (load + residual / 80) / 2,
        }
    # Added feedback changes the appropriate spring setting. Illustrative mass.
    load, residual = pressure(0, mass + 15, moment - 15 * 171, 0)
    result["with_15g_left_no_trim"] = {
        "total_N": load,
        "left_N": (load - residual / 80) / 2,
        "right_N": (load + residual / 80) / 2,
    }
    for name, friction, guide, drag in [
        ("nominal", 0.20, 0.15, 0.10),
        ("sticky", 0.40, 0.3, 0.45),
    ]:
        torques = [
            torque(t, s, mass, moment, friction, guide, drag, SHIM)
            for t in rows
            for s in (-1, 1)
        ]
        peak = max(abs(t) for t in torques)
        j = pi * 3.1**4 / 32
        twist = degrees(peak * (60 + 315 / 2) / (79000 * j))
        play = 30 - degrees(acos(SHAFT_KEY * cos(pi / 6) / 7))
        lag = twist + 2 * play
        result[name] = {
            "peak_Nmm": peak,
            "hand_N": peak / 21,
            "twist_deg": twist,
            "key_half_play_deg": play,
            "angle_reserve_deg": END - lag,
            "max_difference_mm": max(
                abs(rise(t) - rise(max(0, t - lag))) for t in rows
            ),
            "settled_difference_mm": abs(rise(TRAVEL) - rise(TRAVEL - lag)),
        }
    result["faults"] = {
        "normal": diagnosis(TRAVEL, TRAVEL),
        "under_rotated": diagnosis(TRAVEL, TRAVEL - 14),
        "stuck_down": diagnosis(0, TRAVEL),
        "obstruction": diagnosis(TRAVEL, TRAVEL, 0.35),
    }
    if any(
        case["ready"] != (name == "normal") for name, case in result["faults"].items()
    ):
        raise ValueError("check fault cases")
    return result


def verify():
    import release

    # Start with both optional modules present. The first state feeds into
    # the open grit nip and the later states already have the page captured.
    base = release.frame()
    for name in ("stock", "sheet"):
        del base[name]
    base = aux.modify(base) | aux.drives()
    base["feed_path"] = (f.feed_path(), "paper", None)
    for a in (0.0, turn_for(UP / 2), -START, TRAVEL):
        parts = release.combined(base, release.TRAVEL if a == 0 else 0.0)
        parts = install(parts, turn=a)
        check(parts | servo_trial(a))
        print("Checked dial", round(a, 2), "lift", round(rise(a), 4), flush=True)
    # The outer wheels must have cleared the leading and trailing plot limits.
    settled = mounted()
    for rear in (198, 3):
        page = block(0, rear - 105, f.NIP + 0.05, 297, 210, 0.1)
        check(settled | {"active": (page, "paper", None)})
    return settled, parts["sideL"]


def save(items, stem):
    model = cq.Assembly(name=stem)
    for n, (p, _, _) in items.items():
        model.add(p, name=n)
    target = DEST / f"{stem}.step"
    model.export(str(target))
    pieces = cq.importers.importStep(str(target)).solids().vals()
    if len(pieces) != len(items) or not all(p.isValid() for p in pieces):
        raise ValueError(f"{stem} readback failed")
    print(f"{stem} {len(pieces)} solids read back", flush=True)


def diagram():
    """Nominal side sections. Y increases towards the back of the machine."""
    svg = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="960" height="636" viewBox="0 0 640 424">
    <rect width="640" height="424" fill="#faf8f2"/>
    <g font-family="sans-serif" fill="#193743">
    <text x="25" y="33" font-size="20" font-weight="bold">OpenPlotter   /   Transfer lift</text>
    <text x="25" y="57" font-size="13">Right side, front to the left. The motor and covers are hidden.</text>"""
    ]
    for x, turn in [(161, 0), (479, TRAVEL)]:
        lift = rise(turn)
        a = radians(START + turn)
        cy, cz = -THROW * sin(a), SHAFT + THROW * cos(a)
        top = TOP + lift
        shaft = Z + lift
        label = "FEED" if not turn else "RELEASE"
        svg.append(f'''<g transform="translate({x} 601) scale(4.7 -4.7)">
        <path d="M-27 54.15H27" stroke="#28937b" stroke-width=".45"/>
        <rect x="-21" y="104" width="42" height="3.2" fill="#587383"/>
        <path d="M-21 55V104H-13.45V55Z M21 55V104H13.45V55Z" fill="#9babb0"/>
        <rect x="-13.2" y="{54.2 + lift:.2f}" width="26.4" height="{TOP - 54.2:.2f}" fill="#dfd3b9"/>
        <rect x="-11.1" y="{74.2 + lift:.2f}" width="22.2" height="{CEILING - 74.2:.2f}" fill="#faf8f2"/>
        <circle cx="{cy:.2f}" cy="{cz:.2f}" r="{RADIUS}" fill="#d36a43"/>
        <circle cy="{SHAFT}" r="3.5" fill="#faf8f2"/>
        <circle cy="{SHAFT}" r="2" fill="#193743"/>
        <circle cy="{shaft:.2f}" r="10" stroke="#193743" stroke-width=".45" stroke-dasharray=".8 .5" fill="none"/>
        <circle cy="{shaft:.2f}" r="8" fill="#627d84"/>
        <circle cy="{shaft:.2f}" r="4" fill="#193743"/>
        <circle cy="{shaft:.2f}" r="3" fill="#faf8f2"/>''')
        pitch = (104 - top) / 10
        svg.append(
            '<polyline stroke="#193743" stroke-width=".55" fill="none" points="'
            + " ".join(
                f"{(-1) ** i * 2.2:.1f},{top + i * pitch:.2f}" for i in range(11)
            )
            + '"/>'
        )
        svg.append(
            f'''</g><text x="{x}" y="379" font-size="14" text-anchor="middle" font-weight="bold">{label}   /   {turn}° dial   /   {lift:.1f} mm lift</text>'''
        )
    svg.append(
        """<text x="320" y="406" font-size="12" text-anchor="middle">Orange eccentric lifts the slider. The dashed tyre outline shows the gap to paper.</text></g></svg>"""
    )
    (DEST / "section.svg").write_text("".join(svg))


def export():
    DEST.mkdir(parents=True, exist_ok=True)
    diagram()
    report = simulate()
    items, wall = verify()
    parts = lifted(0)
    # Use existing drive geometry at the same phase.
    base = install(items, 0)
    extras = {
        n: v for n, v in base.items() if n.startswith("relay_") and n not in parts
    }
    save(parts | extras | {"sideL": base["sideL"]}, "relay_lift")
    save({"relay_dial": parts["relay_dial"]} | servo_trial(0), "horn_envelope")
    # One copy for a symmetrical pair. The side label identifies the print datum.
    count = 0
    for name, (p, _, bed) in (parts | {"sideL": base["sideL"]}).items():
        if not bed or (name.endswith("L") and name not in ("sideL", "spring_trimL")):
            continue
        target = DEST / f"{name}.stl"
        cq.exporters.export(on_bed(p, bed), str(target), tolerance=0.02)
        check_stl(target)
        count += 1
    path = DEST / "sideL_both.stl"
    cq.exporters.export(on_bed(wall[0], "side"), str(path), tolerance=0.02)
    check_stl(path)
    print(count + 1, "meshes checked")
    (DEST / "screen.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    export()
