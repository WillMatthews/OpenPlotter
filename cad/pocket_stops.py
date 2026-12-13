"""Positive rod keepers and axial wheel spacers for the assisted hanging receiver."""

import math
from functools import lru_cache

import basket
import cadquery as cq
import exit_lift
import pocket_lift as pocket
from case import on_bed
from rig import NIP, OUT, block, check, round_x, tube
from verify import check_stl

DEST = OUT / "pocket_stops"
THRUST_ID = 4.3
THRUST_OD = 6.3
UP = (pocket.Y, pocket.GUIDE)
LOW = (exit_lift.Y, NIP - 8)
RIM = basket.RIM
FRONT_ANGLE = math.degrees(math.atan2(basket.FRONT - 66, -RIM - 7))
CAPS = [
    ("lower", *LOW, 180),
    ("rear", -basket.REAR, RIM, 0),
    ("front", -basket.FRONT, RIM, -FRONT_ANGLE),
]
PITCH = 12
GO_Y = -44.5
GO_Z = 48.2
GUIDE_STOP = (GO_Y, GO_Z)


def bolt(face, length, y, z):
    shank = round_x(face - length / 2, y, z, length, 2.45)
    return shank.union(round_x(face + 1.5, y, z, 3, 5.5))


def cap():
    # All three exposed rods project 5 from the outer arm.
    piece = round_x(172.75, 0, 0, 7.5, 9.5)
    piece = piece.union(block(170.75, 0, PITCH / 2, 3.5, 8, PITCH))
    piece = piece.union(round_x(170.75, 0, PITCH, 3.5, 8))
    piece = piece.cut(round_x(171, 0, 0, 7, 5))
    return piece.cut(round_x(171, 0, PITCH, 7, 3.4))


def guide_cap():
    # At the upper guide, use the existing deep stationary rail as an end seat.
    # A short spigot projects down the hole, behind the moving sensor and drive.
    arm = block(177.85, GO_Y, 55.0, 3.5, 5.6, 16)
    foot = block(174.3, GO_Y, 46.95, 10.6, 7.2, 6.1)
    pin = round_x(175.30, *UP, 1.6, 3.0)
    return arm.union(foot).union(pin).cut(round_x(174, *GUIDE_STOP, 13, 3.4))


def spacer(x, station, length):
    return tube(x, *station, length, THRUST_OD, THRUST_ID)


@lru_cache(maxsize=1)
def kit():
    added = {}
    link = pocket.link()

    def both(key, wp, color="slate"):
        added[key + "R"] = (wp, color, None)
        added[key + "L"] = (wp.mirror("YZ"), color, None)

    def add(action, wp, color="slate"):
        both("stop_" + action, wp, color)

    for name, y, z, angle in CAPS:
        place = cap().rotate((0, 0, 0), (1, 0, 0), angle).translate((0, y, z))
        sy = y - PITCH * math.sin(math.radians(angle))
        sz = z + PITCH * math.cos(math.radians(angle))
        add(name, place)
        add(name + "_bolt", bolt(172.5, 10, sy, sz), "grey")
        link = link.cut(round_x(166, sy, sz, 8, 2.5))
    add("guide", guide_cap())
    add("guide_bolt", bolt(179.6, 16, *GUIDE_STOP), "grey")
    link = link.cut(round_x(166.5, *GUIDE_STOP, 7, 2.5))
    both("link", link, "bone")
    add("out", spacer((145.5 + 161) / 2, LOW, 15.4), "ink")
    add("in", spacer((131 + 134.5) / 2, LOW, 3.4), "ink")
    added["stop_centre"] = (spacer(0, LOW, 1.8), "ink", None)
    add("guide_out", spacer(153, UP, 15.9), "ink")
    for i in range(5):
        added["stop_bridge" + str(i)] = (spacer((i - 2) * 54, UP, 53.9), "ink", None)
    return added


def install(items):
    if not {"linkR", "guide_bar", "support_bar", "front_bar", "back_bar"}.issubset(
        items
    ):
        raise ValueError("supply a hanging pocket with four stationary rods")
    return {**items, **kit()}


def axial_stack(clear, centre, outer, roller):
    """Travel limits of the right roller with all free clearance to either side."""
    free = 2 * (clear - outer - roller) - centre
    if free < 0:
        raise ValueError("axial bind")
    return (free, clear - outer - roller / 2 - free, clear - outer - roller / 2)


def report():
    import json

    lower = axial_stack(161, 2 * (130 + 3.4) + 1.8, 15.4, 11)
    upper = axial_stack(161, 5 * 53.9, 15.9, 10)
    # Upper rod bending, including the guide wheels and spacer mass as a single
    # conservative midspan point load. Full-density plastic assumed.
    L = 330
    inertia = math.pi * 4**4 / 64
    steel = math.pi * 4**2 * L / 4 * 7.85e-6
    plastic = (
        math.pi
        / 4
        * (
            (THRUST_OD**2 - THRUST_ID**2) * (5 * 53.9 + 2 * 15.9)
            + (10**2 - 4.25**2) * 20
        )
        * 1.3e-6
    )
    sag = (steel + plastic) * 9.80665 * L**3 / (48 * 200000 * inertia)
    gap = (
        pocket.GUIDE
        - THRUST_OD / 2
        - (THRUST_ID - 4) / 2
        - sag
        - (NIP + 0.1 + basket.HOLD_GAP)
    )
    if gap < 1 or max(lower[0], upper[0]) > 0.8:
        raise ValueError("spacer clearance")
    result = {
        "lower_free_min_max_mm": lower,
        "upper_free_min_max_mm": upper,
        "guide_sag_bound_mm": sag,
        "guide_clearance_mm": gap,
    }
    print(result, flush=True)
    (DEST / "stack.json").write_text(json.dumps(result, indent=2) + "\n")


def export(items):
    DEST.mkdir(parents=True, exist_ok=True)
    report()
    model = cq.Assembly(name="PocketStops")
    for name, (wp, _, _) in items.items():
        model.add(wp, name=name)
    for name in (
        "linkL",
        "linkR",
        "stop_rearR",
        "stop_guideR",
        "stop_guideL",
        "stop_inR",
        "stop_outR",
        "stop_centre",
        "stop_guide_outR",
        "stop_bridge0",
    ):
        wp = items[name][0]
        if name in ("linkR", "stop_rearR", "stop_guideL"):
            wp = wp.rotate((0, 0, 0), (0, 1, 0), 180)
        path = DEST / (name + ".stl")
        cq.exporters.export(on_bed(wp, "side"), str(path), tolerance=0.02)
        check_stl(path)
    file = DEST / "pocket_stops.step"
    model.export(str(file))
    read = cq.importers.importStep(str(file)).solids().vals()
    if len(read) != len(items) or not all(s.isValid() for s in read):
        raise ValueError("bad STEP readback")
    print(f"{len(read)} solids read back", flush=True)


def main():
    import integration

    for pose in ("draw", "eject"):
        fitted = install(pocket.install(integration.build(**integration.POSES[pose])))
        check(fitted)
        print(pose, len(fitted), flush=True)
        if pose == "draw":
            export(
                {
                    n: a
                    for n, a in fitted.items()
                    if n.startswith("exit_") or n in pocket.fixed() or n in kit()
                }
            )
        else:
            print("lift intervals", pocket.sweep(fitted), flush=True)


if __name__ == "__main__":
    main()
