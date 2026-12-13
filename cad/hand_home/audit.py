"""Contact, adjustment, loading and travel checks on the installed 350 mm frame."""

from functools import cache
from math import hypot, radians

import motion
import pen_drive
import sweep
from glazing import model as glass
from hand_home import model as h
from manual import model as hand
from pen_wire import wire
from rig import AXLE, PIVOT, check


def fixed():
    base = sweep.solids(hand.frame())
    # Check the supplied glazing plus the alternate lift-off pane in the seated position.
    base.update({"raised_" + k: p for k, p in sweep.solids(glass.parts()).items()})
    return base


@cache
def plate_for(fs90):
    return (pen_drive.seat() if fs90 else motion.carriage()).val()


def touches(x, offset, fs90):
    parts = h.build(x, offset)
    plate = plate_for(fs90).translate((x, 0, 0))
    tip = parts["home_tip"][0].val()
    gap = max(0, x + h.EDGE - h.PLANE - offset - h.FREE)
    if tip.intersect(plate).Volume() > 1e-6 or abs(tip.distance(plate) - gap) > 1e-6:
        raise ValueError(("plunger", x, offset, fs90))
    return tip.distance(plate)


def adjust(frame, added):
    count = 0
    bounds = {k: s.BoundingBox() for k, s in frame.items()}
    for k, s in added.items():
        for n, o in frame.items():
            if sweep.separating_bound(s.BoundingBox(), bounds[n]) > h.ADJUST + 1e-5:
                continue
            if n == "beam" and k in ("home_carrier", "home_screw0", "home_screw1"):
                # All three sit on the upper horizontal face. No internal nut in this envelope.
                seat = s.intersect(h.box(-200, 200, 48, 68, 60, 120).val())
                if abs(seat.BoundingBox().zmin - bounds[n].zmax) > 1e-5:
                    raise ValueError(("beam face", k))
                continue
            count += sweep.prove(
                lambda t, s=s: s.translate((t, 0, 0)),
                o,
                1,
                -h.ADJUST,
                h.ADJUST,
                k + "/" + n,
            )
    return count


def loading(frame, added):
    checks = 0
    # The arm test includes both centre-parked carriages. FS90 and generic
    # are alternatives. Their solids are separate obstacles, never fused.
    parked = sweep.solids(motion.moving(0, 4, 12))
    parked.update({"fs90_" + k: p.val() for k, p in pen_drive.additions().items()})
    parked.update({"loom_" + k: p.val() for k, p in wire.moving().items()})
    targets = added | parked
    count = 0
    # The grip arms are manually loaded only at pen X zero. Include washers and pins.
    for name, p in frame.items():
        if name not in {
            a + "_" + b for a in ("left", "right") for b in ("pinch", "arm", "spacer")
        } | {
            a + b
            for a in ("axle", "axle_lock", "axle_washer", "top", "top_lock")
            for b in ("L", "R")
        }:
            continue
        b = p.BoundingBox()
        r = max(
            hypot(y - PIVOT, z - AXLE)
            for y in (b.ymin, b.ymax)
            for z in (b.zmin, b.zmax)
        )
        # In the switch frame widen each arm solid by the full adjustment.
        guard = h.box(
            b.xmin - h.ADJUST, b.xmax + h.ADJUST, b.ymin, b.ymax, b.zmin, b.zmax
        ).val()
        count += 1
        for key, q in targets.items():
            checks += sweep.prove(
                lambda angle, a=guard: a.rotate(
                    (0, PIVOT, AXLE), (1, PIVOT, AXLE), -angle
                ),
                q,
                radians(r),
                0,
                8,
                name + "/" + key,
            )
    if count != 16:
        raise ValueError(("loading count", count))
    return checks


def travel():
    frame = fixed()
    added = sweep.solids(h.build())
    print("frame", len(frame), "adjustment intervals", adjust(frame, added), flush=True)
    print("arm intervals", loading(frame, added), flush=True)
    # Conservative plate-only clearance over the full X interval. Only the
    # left edge in this band can reach the actuator on either plate.
    for fs90 in (False, True):
        plate = plate_for(fs90)
        pad = h.box(-18, -15, 31, 35, h.Z - 1, h.Z + 1).val()
        if (
            abs(plate.intersect(pad).Volume() - pad.Volume()) > 1e-6
            or abs(plate.BoundingBox().xmin + 18) > 1e-6
        ):
            raise ValueError("unexpected strike face")
    # A matched lever protects the following X-travel bound. Verify the
    # independent dimensional allowances even at the most adverse slot end.
    if h.Y - 0.635 - 31 < 0.6 or h.extension(h.LO, h.ADJUST) - h.FULL < 0.149:
        raise ValueError("plunger margin")

    # The undeformed tip contains all positions. Its only intended touch is the plate
    # at local X -18. The rest of that carriage stays to the right of this plane.
    for x in (h.LO, h.TRIP, -131.25, -130, 0, h.HI):
        for offset in (-h.ADJUST, 0, h.ADJUST):
            for fs90 in (False, True):
                touches(x, offset, fs90)
    slide = sweep.installed()[1]
    limits = sweep.LEFT, sweep.RIGHT
    try:
        sweep.LEFT, sweep.RIGHT = h.LO, h.HI
        main = sweep.solids(hand.frame())
        sweep.carriage_sweep(main, slide)
        sweep.LEFT, sweep.RIGHT = h.LO - h.ADJUST, h.HI + h.ADJUST
        sweep.carriage_sweep({k: p for k, p in added.items() if k != "home_tip"}, slide)
    finally:
        sweep.LEFT, sweep.RIGHT = limits
    counts = 0
    moving = sweep.solids(motion.moving(0, 0, 12)) | sweep.solids(sweep.pack(slide))
    fs = sweep.solids(
        sweep.pack(
            pen_drive.additions() | {"wire_" + n: p for n, p in wire.moving().items()}
        )
    )
    for name, p in (moving | fs).items():
        for key, q in added.items():
            if key == "home_tip" and name in ("carriage", "seat"):
                continue
            if name in moving and key != "home_tip":
                continue
            a, b = p.BoundingBox(), q.BoundingBox()
            if a.ymax < b.ymin or a.ymin > b.ymax or a.zmax < b.zmin or a.zmin > b.zmax:
                continue
            start = max(h.LO - h.ADJUST, b.xmin - a.xmax)
            end = min(h.HI + h.ADJUST, b.xmax - a.xmin)
            if end < start:
                continue
            counts += sweep.prove(
                lambda x, p=p: p.translate((x, 0, 0)),
                q,
                1,
                start,
                end,
                name + "/" + key,
            )
    # The active loop is in front of the pen. No allowance for later fixed wiring.
    if min(a.BoundingBox().ymin for a in added.values()) <= pen_drive.FRONT + 4.5:
        raise ValueError("ribbon")
    print("FS90 and plunger intervals", counts, flush=True)
    check(hand.build(x=h.TRIP) | h.build(h.TRIP))
    for n in ("home_switch", "home_carrier"):
        other = motion.bearing_block().translate((h.LO - h.ADJUST, 0, 0)).val()
        print(
            n, "block clearance at left test limit", round(other.distance(added[n]), 4)
        )
    print("checked both plate variants at 36 poses", flush=True)


if __name__ == "__main__":
    travel()
