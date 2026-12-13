"""Optional end detectors for a pocket shelf. Geometry in installed millimetres."""

import math
import sys
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "cad"))
import actuators
import cadquery as cq
import exit_lift
import relay_lift
import release
import sweep
from case import on_bed
from rig import AXLE, PIVOT, block, round_x
from verify import check_stl

DEPRESSED = 7.52
FREE = 8.50
UP_Y = -17.5
DOWN_Y = 10.75
H = release.lift_for(release.TRAVEL)
LIFT_R = relay_lift.UP
LIFT_E = exit_lift.height(180)
# Motion is negative about X. Top of eccentric lags the tread's parked position.
PEAK = 29
RADIUS = 6.05
OFFSET = 1.2
TAB = 0.20
INDEX = 137 + RADIUS + OFFSET
REST = INDEX - 1.1
CX = 142
SY = -61
SX = 195
SPRING_TOP = 83.3
PINHOLES = [(x, y, 1.15) for x in (0.15, 3.4) for y in (-1.65, 1.65)] + [(2.45, 0, 1.3)]


def box(x1, x2, y1, y2, z1, z2):
    return block((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2, x2 - x1, y2 - y1, z2 - z1)


def cyl(x, y, lo, hi, d, bore=0):
    w = cq.Workplane("XY", origin=(x, y, lo)).circle(d / 2)
    return (w.circle(bore / 2) if bore else w).extrude(hi - lo)


def face(y, lift, top):
    a = math.radians(lift)
    return AXLE + (PIVOT - y) * math.tan(a) + (7 if top else -7) / math.cos(a)


def cam(deg):
    body = round_x(CX, 230, 137 + OFFSET, 5, 2 * RADIUS)
    return body.cut(round_x(CX, 230, 137, 8, 8.15)).rotate(
        (0, 230, 137), (1, 230, 137), PEAK - deg
    )


def build(angle=0, relay=LIFT_R, ex=LIFT_E, deg=0):
    parts = {}

    def add(name, shape):
        if (
            name in parts
            or len(shape.solids().vals()) != 1
            or not shape.val().isValid()
        ):
            raise ValueError(name)
        parts[name] = shape

    # Vertical switch. X along the long edge. The first pair of tabs
    # straddles the lever. Use a drilling jig and finish to fit the sample.
    def unit(key, x, y, z, up, reach, arm, extra=None, sign=1):
        def place(suffix, shape):
            if up:
                shape = shape.mirror("XY")
            p = shape.translate((x, y, z))
            add(key + suffix, p if sign > 0 else p.mirror("YZ"))

        tongue = box(-2.45, reach, -3.35, 3.35, -1.6, 0)
        if extra is not None:
            tongue = tongue.union(extra)
        for a, b, d in PINHOLES:
            tongue = tongue.cut(cyl(a, b, -5, 2, d))
        place("_seat", tongue)
        # Width includes end retention tabs. Terminal roots fit within the holes.
        shell = box(-1.55, 4.85, -2.15, 2.15, 0, 4.9)
        shell = shell.union(box(-0.95, 0.95, -0.95, 0.95, 4.9, 5.9))
        for a, b, d in PINHOLES:
            shell = shell.union(cyl(a, b, -1 if not b else -2.7, 0.05, d - 0.13))
        place("_case", shell)
        if not 6.1 < arm <= FREE:
            raise ValueError((key, arm))
        place("_tip", cyl(0, 0, 5.9, arm, 1.27))
        # Local keepout for short solder joints on the wire side.
        place("_tails", box(-0.65, 4.25, -2.4, 2.4, -4, -2.7))

    for hand, sign in (("L", -1), ("R", 1)):
        tilt = release.lift_for(angle)
        for up, y in ((True, UP_Y), (False, DOWN_Y)):
            x = 156
            s = 1 if up else -1
            z = face(y, H if up else 0, up) + s * DEPRESSED
            tip = min(
                FREE, s * (z - face(y, tilt, up)) - 0.635 * math.tan(math.radians(tilt))
            )
            # X165.8 leaves 0.2 for the cheek bond. The upper shoe reaches
            # down the side of the cheek. Both shoes sit clear of the bearing.
            if up:
                bracket = box(7.4, 9.8, -3.35, 3.35, -1.6, z - 66.5)
            else:
                bracket = box(7.4, 9.8, -1, 8, -5.8, 5.7)
            unit(
                "grit_" + hand + ("_up" if up else "_down"),
                x,
                y,
                z,
                up,
                9.8,
                tip,
                bracket,
                sign,
            )

    # Transfer sensors attach to the inner face of the right wall.
    for up in (True, False):
        x = 182
        z = relay_lift.Z + (LIFT_R + 5 + DEPRESSED if up else -8.9 - DEPRESSED)
        tip = min(FREE, DEPRESSED + (LIFT_R - relay if up else relay))
        reach = 203.8 - x
        flange = box(reach - 3, reach, -6, 6, -7, 5)
        rib = box(6, reach, -2, 2, -4, 0)
        unit(
            "relay_" + ("up" if up else "down"),
            x,
            145,
            z,
            up,
            reach,
            tip,
            flange.union(rib),
        )

    # Open C frame fixed to the outer face of the hanger. Two drilled
    # tongues key into the upright. A return spring sits over the motor.
    ez = exit_lift.PRESS
    uz = ez + LIFT_E + 5 + DEPRESSED
    dz = ez - 8.9 - DEPRESSED
    base = box(169.2, 199, -71, -50, 18, 25)
    base = base.union(box(169.2, 173.2, -71, -50, 10, 28))
    base = base.union(box(185.5, 199, -50, -45, 18, uz + 5))
    # Ribs meet the rear-facing edges of the tongues.
    for up, x, z in [(True, 185.15, uz), (False, 194, dz)]:
        foot = box(182.55, 199, -57.65, -49, z if up else z - 5, z + 5 if up else z)
        base = base.union(foot)
        unit(
            "exit_" + ("up" if up else "down"),
            x,
            SY,
            z,
            up,
            (190.5 if up else 199) - x,
            min(FREE, DEPRESSED + (LIFT_E - ex if up else ex)),
        )
    # Bond a holder into the top tongue and a pilot seat on the can.
    base = base.union(parts.pop("exit_up_seat")).union(parts.pop("exit_down_seat"))
    base = base.union(box(191, 199, -65, -57.65, SPRING_TOP, uz + 5))
    base = base.union(cyl(SX, SY, SPRING_TOP - 7.4, SPRING_TOP, 6.8, 5.5))
    add("exit_frame", base)
    seat_z = ez + 5 + ex + 2
    add(
        "exit_button",
        cyl(SX, SY, seat_z - 1.8, seat_z, 7).union(
            cyl(SX, SY, seat_z, seat_z + 2.5, 3.2)
        ),
    )
    add("exit_coil", cyl(SX, SY, seat_z, SPRING_TOP, 4.78, 4.06))

    # Smooth eccentric on the picker tube. A sacrificial leaf separates the
    # rotating surface from the straight plunger. The STEP uses the parked flat.
    z = INDEX + TAB + DEPRESSED
    heel = box(-2.45, 8.3, -13.8, -10, -1.6, z - REST - TAB - 0.2)
    span = box(-2.45, 8.3, -10.5, -3, -1.6, 0)
    foot = box(6.1, 8.3, -10.5, 3.35, -4, 4)
    contact = max(REST, INDEX - OFFSET * (1 - math.cos(math.radians(PEAK - deg))))
    unit(
        "pick",
        CX,
        230,
        z,
        True,
        8.3,
        min(FREE, z - TAB - contact),
        heel.union(span).union(foot),
    )
    add("pick_cam", cam(deg))
    # Approximate the leaf with a flat region near the contact.
    strip = (
        cq.Workplane("YZ", origin=(CX - 2, 0, 0))
        .polyline(
            [
                (216.2, REST),
                (220, REST),
                (228, contact),
                (234, contact),
                (234, contact + TAB),
                (228, contact + TAB),
                (220, REST + TAB),
                (216.2, REST + TAB),
            ]
        )
        .close()
        .extrude(4)
    )
    add("pick_leaf", strip)
    return parts


def bounds(s):
    q = s.BoundingBox()
    return (q.xmin, q.xmax, q.ymin, q.ymax, q.zmin, q.zmax)


def compare(parts, obstacles, log=False):
    previous = {n: (p, bounds(p)) for n, p in obstacles.items()}
    errors = []
    for n, p in parts.items():
        s = p.val()
        a = bounds(s)
        for name, (other, b) in previous.items():
            if any(
                a[i] >= b[i + 1] - 1e-6 or b[i] >= a[i + 1] - 1e-6 for i in (0, 2, 4)
            ):
                continue
            v = s.intersect(other).Volume()
            if v > 1e-5:
                errors.append((n, name, round(v, 5)))
                if log:
                    print("clash", errors[-1], flush=True)
        previous[n] = (s, a)
    return errors


def sweep_contacts(parts, down):
    """Bound the moving loads against fixed mounts, except intended contact pairs."""
    fixed = {
        n: p.val()
        for n, p in parts.items()
        if not n.endswith(("_tip", "_button", "_coil", "_leaf", "_cam"))
    }
    sweep.carriage_sweep(fixed, sweep.installed()[1])
    tests = 0

    def test(label, shape, axis, travel):
        nonlocal tests
        b = shape.BoundingBox()
        for n, other in fixed.items():
            if sweep.separating_bound(b, other.BoundingBox()) > 8:
                continue
            if axis == "arm":

                def position(t):
                    return release.twist(shape, t, PIVOT, AXLE)

                k = math.radians(72)
            else:

                def position(t):
                    return shape.translate((0, 0, t))

                k = 1
            tests += sweep.prove(position, other, k, 0, travel, label + "/" + n)

    for side in ("left", "right"):
        for item in ("arm", "pinch", "spacer"):
            name = side + "_" + item
            test(name, down[name], "arm", 5)
        for item in ("top", "top_lock", "axle", "axle_lock", "axle_washer"):
            name = item + side[0].upper()
            test(name, down[name], "arm", 5)
    for key, travel in [("exit", LIFT_E), ("relay", relay_lift.rise(115))]:
        for item in (
            "motor",
            "cradle",
            "insert",
            "stud_-1",
            "stud_1",
            "stud_R",
            "stud_L",
            "slideR",
            "blockR",
        ):
            name = key + "_" + item
            if name in down:
                test(name, down[name], "z", travel)
    test("exit_button", parts["exit_button"].val(), "z", LIFT_E)
    # Dynamic radial envelope about pickup. Exclude only the attached
    # shaft and the intended sliding PET leaf.
    ring = round_x(CX, 230, 137, 5, 2 * (OFFSET + RADIUS))
    near = {
        k: p
        for k, p in (fixed | down).items()
        if k != "pick_axle"
        and sweep.separating_bound(ring.val().BoundingBox(), p.BoundingBox()) < 0.1
    }
    if compare({"swept_index": ring}, near):
        raise ValueError("index sweep")
    print(tests, "arm and slide intervals,", len(near), "index neighbours", flush=True)


def export(parts):
    a = cq.Assembly(name="Limits")
    printables = {"exit_frame": "flat", "exit_button": "flat", "pick_cam": "side"}
    printables.update({n: "side" for n in parts if n.endswith("_seat")})
    for name, p in parts.items():
        col = (0.04, 0.48, 0.46) if name in printables else (0.23, 0.31, 0.36)
        if name.endswith(("_tip", "_coil", "_leaf")):
            col = (0.96, 0.64, 0.14)
        a.add(p, name=name, color=cq.Color(*col))
    path = HERE / "limits.step"
    a.export(str(path))
    check = cq.importers.importStep(str(path)).solids().vals()
    if len(check) != len(parts) or not all(p.isValid() for p in check):
        raise ValueError("STEP readback")
    for n, bed in printables.items():
        p = parts[n]
        if n.startswith("grit_L"):
            p = p.rotate((0, 0, 0), (0, 1, 0), 180)
        if n == "exit_frame":
            p = p.rotate((0, 0, 0), (1, 0, 0), -90)
        path = HERE / (n + ".stl")
        cq.exporters.export(on_bed(p, bed), str(path), tolerance=0.01)
        check_stl(path)
    print(len(check), "STEP solids,", len(printables), "STLs verified", flush=True)


def audit():
    fascia = run_path(str(HERE.parent / "fascia/fit.py"))
    model = fascia["model"]
    low = {}
    for pose in ("draw", "eject", "handoff", "registered"):
        options = model.integration.POSES[pose]
        scene = model.shelf.build(**options)
        if pose == "eject":
            del scene["sheet"]
        obs = fascia["overlay"](model.build(scene))
        loom = fascia["loom"](94)[0] | fascia["anchors"](94)
        angle = options.get("grip", 0)
        lift = options.get("relay", LIFT_R)
        ex = options.get("exit_mm", LIFT_E)
        stands = actuators.assembly(angle, relay_lift.turn_for(lift), 180 if ex else 0)
        # Stands are separate trials. Keep all envelopes for this screen.
        obs.update({"bench_" + n: p[0].val() for n, p in stands.items()})
        obs.update({"lead_" + n: p.val() for n, p in loom.items()})
        parts = build(angle, lift, ex)
        errs = compare(parts, obs, True)
        if errs:
            raise ValueError(errs)
        print(pose, len(parts), "parts against", len(obs), "neighbours", flush=True)
        if pose == "draw":
            low = obs.copy()
            export(parts)
        if pose in ("handoff", "eject"):
            prefix = "relay_" if pose == "handoff" else "exit_"
            low.update({n: p for n, p in obs.items() if n.startswith(prefix)})
    sweep_contacts(build(0, 0, 0), low)
    for phase in (29, 90, 180, 240, 300):
        moving = {n: p for n, p in build(deg=phase).items() if n.startswith("pick_")}
        if compare(moving, low):
            raise ValueError(("index", phase))
    print("5 extra index phases checked")


if __name__ == "__main__":
    audit()
