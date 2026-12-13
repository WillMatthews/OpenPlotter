"""AS5600 roller-end feedback. Coordinates and mounting limits in docs/feedback.md."""

import json
from functools import lru_cache
from math import cos, pi, sqrt

import auxiliary as aux
import cadquery as cq
import relay_lift
from batch import assembled
from case import on_bed
from rig import OUT, block, check, round_x, tube
from verify import check_stl

DEST = OUT / "feedback"
STICKOUT = 2.5
PCB_X = -9.25
PCB_T = 1.6
GAP = 1.5
PLATE = 5.25
MOUNT = aux.LUG
BOARD_HOLES = tuple((y, z) for y in (-10.16, 10.16) for z in (-6.35, 6.35))
# Local X = 0 is the outer face of a left-hand bracket. Outboard X is negative.


def bracket():
    body = block(-PLATE / 2, 0, 0, PLATE, 26.4, 18).edges("|X").fillet(2)
    # The wall side has a recess for the plug flange. The outer lip limits
    # travel toward the sensor die without requiring another rotating fastener.
    body = body.cut(round_x(-2, 0, 0, 10, 9.8))
    body = body.cut(round_x(-1.35, 0, 0, 4.7, 11.4))
    for y in (-MOUNT, MOUNT):
        body = body.cut(round_x(-2, y, 0, 10, 3.7))
        body = body.cut(round_x(-4.25, y, 0, 4, 6.4))
    for y, z in BOARD_HOLES:
        body = body.union(round_x((PCB_X - PLATE) / 2, y, z, -PCB_X - PLATE, 4.6))
        body = body.cut(round_x(-7, y, z, 7, 1.6))
    return body


def plug():
    collar = round_x(-4.3, 0, 0, 3.6, 8.4)
    collar = collar.union(round_x(-3.0, 0, 0, 1.0, 10.4))
    # Bore diameter 6.1, depth 2.6. Bond a 6 x 2.5 diametric magnet.
    collar = collar.cut(round_x(-5.5, 0, 0, 4, 6.1))
    return collar.union(round_x(1.5, 0, 0, 8, 5.85))


def gauge():
    # Temporary guide for centring the bracket before fitting the sensor board.
    handle = round_x(-8.25, 0, 0, 4, 13)
    nose = round_x(-5.05, 0, 0, 2.4, 9.65)
    return handle.union(nose).cut(round_x(-7, 0, 0, 10, 8.55))


def spacer():
    return tube(-1.35, 0, 0, 2.3, 10.4, 8.2)


@lru_cache(maxsize=1)
def head():
    pcb = block(PCB_X - PCB_T / 2, 0, 0, PCB_T, 25.4, 17.78).edges("|X").fillet(2.54)
    parts = {
        "carrier": (bracket(), "ink", None),
        "cap": (plug(), "sun", None),
        "magnet": (round_x(-4.75, 0, 0, 2.5, 6), "grey", None),
        "ic": (block(PCB_X + 0.875, 0, 0, 1.75, 5, 6.2), "black", None),
    }
    for i, (y, z) in enumerate(BOARD_HOLES):
        pcb = pcb.cut(round_x(PCB_X, y, z, 8, 2.5))
        # M2 x 6 thread core plus nominal head.
        start = PCB_X - PCB_T
        screw = round_x(start + 3, y, z, 6, 1.55).union(round_x(start - 1, y, z, 2, 4))
        parts[f"pcb_screw_{i}"] = (screw, "grey", None)
    parts["pcb"] = (pcb, "mint", None)
    for sign in (-1, 1):
        # Plastic socket allowances. Unused header row left unpopulated.
        socket = block(PCB_X + 1.65, sign * 9.652, 0, 3.3, 6.096, 7.5)
        parts[f"socket_{sign}"] = (socket, "bone", None)
        # M3 x 6, thread core. The 2.25 mm web leaves 3.75 in the support.
        y = sign * MOUNT
        bolt = round_x(0.75, y, 0, 6, 2.45).union(round_x(-3.75, y, 0, 3, 5.5))
        parts[f"fix_{sign}"] = (bolt, "grey", None)
    # Short QT plug body projecting from the rear-facing (+Y) socket.
    parts["connector"] = (block(PCB_X + 1.65, 15.2, 0, 3.3, 5, 7.5), "black", None)
    return parts


def sensor(name, xyz):
    """Place one left head using (positive tube half-length, axis Y, axis Z)."""
    x, y, z = xyz
    if x <= STICKOUT:
        raise ValueError("positive tube half-length required")
    origin = (STICKOUT - x, y, z)
    assembly = head().copy()
    if name in ("pick", "separate"):
        assembly["spacer"] = (spacer(), "slate", None)
    return {
        f"{name}_sense_{key}": (wp.translate(origin), colour, bed)
        for key, (wp, colour, bed) in assembly.items()
    }


def tapped(support, xyz):
    """Two pilots in the outside face. Use only on unmodified supports."""
    x, y, z = xyz
    for sign in (-1, 1):
        support = support.cut(
            round_x(STICKOUT - x + 1.75, y + sign * MOUNT, z, 5.5, 2.5)
        )
    return support


def magazine_wall(wall):
    for key in ("pick", "separate"):
        wall = tapped(wall, aux.locations(0)[key])
    return wall


def fit_feed(items, lift):
    """Copy an assembled machine with hollow shafts and moving relay pilots."""
    result = items.copy()
    wall, colour, bed = items["magazineL"]
    result["magazineL"] = (magazine_wall(wall), colour, bed)
    for key, xyz in aux.locations(lift).items():
        result.update(sensor(key, xyz))
    return result


def check_heads(heads, items):
    # Static assemblies have their own audits. Here check just the new interfaces.
    bounds = {name: (p.val(), p.val().BoundingBox()) for name, (p, *_) in items.items()}
    for name, (part, *_) in heads.items():
        obj = part.val()
        a = obj.BoundingBox()
        for key, (other, b) in bounds.items():
            if any(
                getattr(a, axis + "min") >= getattr(b, axis + "max") - 1e-6
                or getattr(a, axis + "max") <= getattr(b, axis + "min") + 1e-6
                for axis in "xyz"
            ):
                continue
            if obj.intersect(other).Volume() > 1e-5:
                raise ValueError(f"{name} intersects {key}")


def field_mt(height, samples=256):
    """Peak Bz on a 1 mm Hall circle, ideal uniformly magnetized Ø6 by 2.5."""
    total = 0.0
    for sample in range(samples):
        c = cos(2 * pi * sample / samples)
        r2 = 3**2 + 1**2 - 2 * 3 * c
        total += c * (1 / sqrt(r2 + height**2) - 1 / sqrt(r2 + (height + 2.5) ** 2))
    return 1310 * 3 * total / (2 * samples)


def calculations():
    result = {"field_mt_by_die_spacing_mm": {}, "stations": {}}
    for h in (1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0):
        value = field_mt(h)
        if abs(value - field_mt(h, 512)) > 1e-6:
            raise ValueError("Field integration failed convergence check")
        result["field_mt_by_die_spacing_mm"][h] = round(value, 3)
    for d in (16, 20):
        mm = pi * d / 4096
        result["stations"][d] = {
            "mm_per_raw": round(mm, 6),
            "mm_per_256_count": round(16 * mm, 6),
            "equivalent_counts_per_200ms_at_20_mm_s": round(4 / (16 * mm), 4),
            "two_degree_error_mm": round(pi * d / 180, 4),
            "two_ms_at_20_mm_s": 0.04,
        }
    return result


def retention():
    # Slide across the axial float. At each end the thrust stop is nominally tangent.
    fixed = bracket()
    for shift in (-0.2, 0, 0.2):
        move = plug().translate((shift, 0, 0))
        washer = spacer().translate((shift, 0, 0))
        check(
            {
                "plate": (fixed, "ink", None),
                "cap": (move, "ink", None),
                "washer": (washer, "ink", None),
            }
        )
        if abs(move.val().distance(fixed.val()) - (shift + 0.2)) > 1e-5:
            raise ValueError("incorrect flange end float")
        if abs(washer.val().BoundingBox().xmax - (shift - 0.2)) > 1e-5:
            raise ValueError("incorrect thrust washer position")
    for shift in (-0.21, 0.21):
        target = bracket() if shift < 0 else block(1, 0, 0, 2, 20, 20)
        mover = plug() if shift < 0 else spacer()
        if mover.translate((shift, 0, 0)).val().intersect(target.val()).Volume() < 0.01:
            raise ValueError("thrust stop missing")


def audit(exit_module):
    report = calculations()
    report.update(
        transfer=[], exit=[], nominal_air_gap_mm=GAP, nominal_total_endplay_mm=0.4
    )
    parts = head()
    retention()
    check(parts | {"spacer": (spacer(), "slate", None)})
    check(
        {
            k: v
            for k, v in parts.items()
            if k in ("carrier", "cap", "magnet", "fix_-1", "fix_1")
        }
        | {"gauge": (gauge(), "ink", None)}
    )
    gap = parts["magnet"][0].val().distance(parts["ic"][0].val())
    if abs(gap - GAP) > 1e-6:
        raise ValueError("incorrect air gap")
    base = aux.modify(assembled()) | aux.drives()
    for turn in (0, -relay_lift.START, relay_lift.TRAVEL):
        lift = relay_lift.rise(turn)
        feed = fit_feed(relay_lift.install(base, turn=turn), lift)
        sensors = {k: v for k, v in feed.items() if "_sense_" in k}
        check_heads(sensors, {k: v for k, v in feed.items() if k not in sensors})
        gap = (
            feed["relay_sense_carrier"][0]
            .val()
            .distance(feed["relay_crossrod"][0].val())
        )
        print(
            f"Transfer lift {lift:.3f} mm, sensor to lift shaft {gap:.3f} mm",
            flush=True,
        )
        if gap < 5:
            raise ValueError("relay cam clearance")
        report["transfer"].append(
            {"lift_mm": round(lift, 4), "rod_gap_mm": round(gap, 4)}
        )
    for h in (0, 2.5, 5):
        full = exit_module.install(feed, h)
        heads = {k: v for k, v in full.items() if k.startswith("exit_sense_")}
        if len(heads) != len(parts):
            raise ValueError("missing exit sensor")
        check_heads(heads, {k: v for k, v in full.items() if k not in heads})
        data = {"lift_mm": h}
        for name, limit in (
            ("exit_rod", 1.4),
            ("tray_floorL", 0.35),
            ("exit_coverL", 10.0),
            ("exit_camL", 1.5),
        ):
            gap = min(
                part.val().distance(full[name][0].val()) for part, *_ in heads.values()
            )
            if gap < limit - 1e-6:
                raise ValueError(f"{name} gap only {gap:.3f}")
            data[name + "_gap_mm"] = round(gap, 4)
        print("Exit", data, flush=True)
        report["exit"].append(data)
    return full, report


def export(exit_module):
    full, report = audit(exit_module)
    DEST.mkdir(parents=True, exist_ok=True)
    prints = {
        "carrier": (bracket(), "side"),
        "magnet_cap": (plug(), "opposite"),
        "centring_tool": (gauge(), "opposite"),
        "thrust_spacer": (spacer(), "side"),
        "magazineL": (full["magazineL"][0], "side"),
    }
    for key, (part, orientation) in prints.items():
        if orientation == "opposite":
            part = part.rotate((0, 0, 0), (0, 1, 0), -90)
        path = DEST / f"{key}.stl"
        cq.exporters.export(on_bed(part, orientation), str(path), tolerance=0.015)
        check_stl(path)
    # Isolate the four mating interfaces for inspection in the machine coordinates.
    keep = {
        "magazineL",
        "relay_blockL",
        "relay_bearingL",
        "exit_slideL",
        "exit_bushL",
        "pick_axle",
        "separate_axle",
        "relay_axle",
        "exit_shaft",
    }
    selected = {k: v for k, v in full.items() if "_sense_" in k or k in keep}
    if not keep.issubset(selected):
        raise ValueError("incomplete interface study")
    check(selected)
    assembly = cq.Assembly(name="OpenPlotterFeedback")
    for key, (part, *_) in selected.items():
        assembly.add(part, name=key)
    out = DEST / "feedback.step"
    assembly.export(str(out))
    solids = cq.importers.importStep(str(out)).solids().vals()
    if len(solids) != len(selected) or not all(s.isValid() for s in solids):
        raise ValueError("STEP re-import failed")
    (DEST / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
    print(len(solids), "valid solids", len(prints), "print meshes")


if __name__ == "__main__":
    # The exit stage calls sensor() itself. Keep its import outside the part API.
    import exit_lift

    export(exit_lift)
