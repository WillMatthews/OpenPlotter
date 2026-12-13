"""Check the lever on the hand-feed frame including the stowed servo and controller."""

from math import cos, hypot, radians, sin

import electrics as e
import sweep
from hand import audit as original
from hand_lever import model as m
from hand_lever.export import compare
from pen_wire.wire import box
from rig import AXLE, NIP, PAPER, PIVOT, SPRING, block, check

r = m.r
BELOW = -17


def table():
    return box(-300, 300, -110, 260, BELOW - 25, BELOW)


def grip_centre(angle):
    arm = radians(angle - 24)
    return (r.Y - 54 * cos(arm), r.Z + 54 * sin(arm))


def loading(data):
    fixed = {k: v for k, v in data.items() if k not in ("pusher", "sheet")}
    # The open nip presents the whole throat to the sheet. Check every
    # lengthwise position from outside the face to the rear stops.
    sheet = box(-148.5, 148.5, -250, m.REAR, NIP, NIP + PAPER)
    e.ensure_clear({"page_path": (sheet,)}, fixed)
    # A 32 mm insertion guard for the pusher, beginning at the slot.
    # Up to +4 past the standard edge accommodates a shorter page.
    tool = {"grip": (box(-115, 115, -94, -54, m.DECK, m.DECK + 11),)}
    for x in (-105, 105):
        tool[f"blade{x}"] = (box(x - 10, x + 10, -88, -8, m.DECK, m.DECK + 1.6),)
        tool[f"pad{x}"] = (box(x - 10, x + 10, -76, -40, m.DECK, m.DECK + 8),)
    e.ensure_clear(tool, fixed)
    return tool


def lever_limits(data):
    handle = data["lever"][0].val()
    stop = data["stop_sleeve"][0].val()
    # The full circular sleeve travels in an R26 arc, slot width 6.2 on Ø6.
    # Check the physical ends and the manufactured overtravel failure.
    for angle in (-0.35, 0, 7.5, 15, 22.5, m.OPEN, m.OPEN + 0.35):
        p = r.twist(handle, angle)
        if 0 <= angle <= m.OPEN:
            sweep.clear("slot", p.distance(stop), 0.099)
        elif p.intersect(stop).Volume() < 1e-6:
            raise ValueError(("missing stop", angle))
    # No shelf-edge benefit assumed, even the portion outside the front
    # face is tested against the horizontal table.
    floor = table().val()
    clearance = grip_centre(0)[1] - 8 - BELOW
    if abs(handle.distance(floor) - clearance) > 1e-5:
        raise ValueError("grip lower bound")
    print("Minimum tip to table", round(clearance, 4), "mm", flush=True)
    print("End centres Y / Z", grip_centre(0), grip_centre(m.OPEN), flush=True)


def sweep_lever(data):
    movable = {
        side + "_" + k for side in ("left", "right") for k in ("arm", "pinch", "spacer")
    }
    movable.update(
        k + s
        for k in ("axle", "axle_washer", "axle_lock", "top", "top_lock")
        for s in "LR"
    )
    drive = {
        "lever",
        "camL",
        "camR",
        "jamL",
        "jamR",
        "keyL",
        "keyR",
        "drive_key",
        "drive_lock",
    }
    parts = sweep.solids(data)
    stationary = (
        set(parts)
        - drive
        - movable
        - {"crossrod", "stop_sleeve", "shimL", "shimR", "drive_washer"}
    )
    guards = {k: parts[k] for k in stationary}
    guards["bench"] = table().val()
    for s, side in [(-1, "L"), (1, "R")]:
        guards["spring" + side] = r.vertical(s * 156, SPRING, 32, 26, 6.45).val()
        guards["clevis" + side] = block(s * 156, SPRING, 16.25, 10.5, 13, 32.5).val()
        guards["pin_" + side] = block(s * 162.75, SPRING, 25.5, 3, 5.5, 10.5).val()
    fixed = {k: (p, p.BoundingBox()) for k, p in guards.items()}
    tests = 0
    for k in sorted(movable | drive):
        s = parts[k]
        b = s.BoundingBox()
        y, z, travel = (r.Y, r.Z, m.OPEN) if k in drive else (PIVOT, AXLE, 5.0)
        radius = max(
            hypot(i - y, j - z) for i in (b.ymin, b.ymax) for j in (b.zmin, b.zmax)
        )
        for n, (target, t) in fixed.items():
            if k in movable and n in ("pivotL", "pivotR"):
                continue
            if k.endswith("_pinch") and n == "sheet":
                continue
            if (k.endswith("_arm") or k.startswith("top")) and n.startswith("spring"):
                continue
            if t.xmin >= b.xmax - 1e-6 or b.xmin >= t.xmax - 1e-6:
                continue
            if sweep.separating_bound(b, t) > radians(travel) * radius:
                continue
            tests += sweep.prove(
                lambda angle, s=s, y=y, z=z: r.twist(s, angle, y, z),
                target,
                radians(radius),
                0,
                travel,
                k + "/" + n,
            )
    print("Rotation interval checks", tests, flush=True)


def passage(data):
    raw = m.hand.build(rear=m.REAR, keys=True)
    new = {k: v for k, v in data.items() if k not in raw and k != "pusher"}
    # Existing cheeks and side are smaller after drilling. All other changes
    # are in the added release hardware.
    guard = sweep.solids(new)
    travel = (sweep.LEFT, sweep.RIGHT)
    try:
        sweep.LEFT, sweep.RIGHT = -133, 130.3
        sweep.carriage_sweep(guard, sweep.installed()[1])
    finally:
        sweep.LEFT, sweep.RIGHT = travel
    extra = 0
    for key, s in m.hand.mobile().items():
        a = s.val()
        b = a.BoundingBox()
        for n, p in guard.items():
            t = p.BoundingBox()
            if (
                t.ymin >= b.ymax
                or t.ymax <= b.ymin
                or b.zmin >= t.zmax
                or b.zmax <= t.zmin
            ):
                continue
            lo, hi = max(-133, t.xmin - b.xmax), min(130.3, t.xmax - b.xmin)
            if hi < lo:
                continue
            extra += sweep.prove(
                lambda x, a=a: a.translate((x, 0, 0)), p, 1, lo, hi, key + "/" + n
            )
    print("FS90 extra translation checks", extra, flush=True)


def measure(data):
    rod = data["crossrod"][0].val()
    for n in (
        "sideR",
        "regulator",
        "insulator",
        "feed_branch",
        "riser_-30",
        "frontL",
        "bottom",
        "dc_wire_allowance",
    ):
        if n in data:
            print("rod to", n, round(rod.distance(data[n][0].val()), 4), flush=True)
    z = max(s.val().BoundingBox().zmax for s, *_ in e.controller().values())
    print("sled headroom", rod.BoundingBox().zmin - z, flush=True)


def audit():
    calc = r.simulate()
    closed = m.build(tool=True)
    for key, v in compare(closed).items():
        if not v[0]:
            raise ValueError(("different mesh", key))
    lever_limits(closed)
    measure(closed)
    for angle, setting in [
        (0, r.GAP),
        (calc["geometry"]["peak_at_deg"], 4.5),
        (m.OPEN, 0),
    ]:
        data = closed if not angle else m.build(angle, tool=True, gap=setting)
        check(data)
        print("pose", angle, len(data), "solids", flush=True)
        if angle in (0, m.OPEN):
            original.service({k: v for k, v in data.items() if k != "pusher"})
            original.keys(data)
            tool = loading(data)
            print("Loading", len(tool), "tool bounds clear", flush=True)
    sweep_lever(closed)
    passage(closed)
    print("Verified", flush=True)


if __name__ == "__main__":
    audit()
