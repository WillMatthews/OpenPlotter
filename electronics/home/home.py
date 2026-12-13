"""Bracket and fork for X homing. All coordinates in machine mm."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "cad"))
import cadquery as cq
import motion
import pen_drive
import rig
import sweep
from motion import vertical, y_hole
from rig import block
from verify import check_stl

SX = -160.5
SZ = 84.1
SY = 17
TRIP = -132.0
# The added 1 mm is only a verification boundary.
MIN_X = -133.0
MAX_X = 130.3
EDGE = SX - TRIP
FLAG_T = 1.2
ADJUST = 0.75


def mount():
    # Plate, narrow arm to the left of the fork, and tapped spine.
    plate = block(-161, 57.5, 94, 26, 19, 4)
    # Keep the narrow bridge outboard of the leftmost block shoulder.
    plate = plate.union(block(-170, 31, 94, 8, 39, 4))
    web = block(-165, 14, 84.2, 18, 6, 23.6).cut(block(-171, 14, 71, 13, 10, 10))
    # Solder and lead clearance. Pin rectangle 2.54 x 7.6.
    web = web.cut(block(SX, 14, SZ, 6.4, 8, 12))
    for z in (SZ - 9.5, SZ + 9.5):
        web = web.cut(y_hole(SX, 14, z, 9, 2.5))
    plate = plate.union(web)
    for x in (-168, -154):
        plate = plate.cut(vertical(x, 58, 91, 6, 3.5))
    return plate


def sensor():
    # Max body depth is 11.1. Use minimum 3.0 slot and 6.35 overall width.
    housing = block(SX, SY + 1.6, SZ, 6.35, 3.2, 24.6)
    for s in (-1, 1):
        housing = housing.cut(y_hole(SX, SY + 1.6, SZ + s * 9.5, 5, 3.3))
        housing = housing.union(block(SX, SY + 7.15, SZ + s * 3.75, 6.35, 7.9, 4.5))
    return housing


def flag():
    # Left two block screws sandwich this flange against the front plate.
    piece = block(-12.5, 30, 82, 11, 2, 26)
    for z in (72, 92):
        piece = piece.cut(y_hole(-10, 30, z, 4, 3.4))
    # Black PETG opacity must be checked at 950 nm.
    piece = piece.union(block((-7 + EDGE) / 2, 25.25, SZ, -7 - EDGE, 7.5, FLAG_T))
    return piece.union(block(-11.5, 27, SZ, 9, 4, 5))


def stationary():
    parts = {"carrier": mount(), "fork": sensor()}
    for i, x in enumerate((-168, -154)):
        # Beam is modelled as solid, so omit the sliding T-nut and metal within it.
        parts[f"beam_bolt{i}"] = vertical(x, 58, 92, 4, 3).union(
            vertical(x, 58, 96, 3, 5.5)
        )
    for i, z in enumerate((SZ - 9.5, SZ + 9.5)):
        # Model the thread at its pilot, add a flat washer under the head.
        parts[f"fork_screw{i}"] = y_hole(SX, 16.7, z, 8, 2.5).union(
            y_hole(SX, 22.2, z, 3, 5.5)
        )
        parts[f"fork_washer{i}"] = y_hole(SX, 20.45, z, 0.5, 6.8).cut(
            y_hole(SX, 20.45, z, 1, 3.2)
        )
    # Sleeved leads including the first part of each wire to Y3.
    for i, x in enumerate((SX - 1.27, SX + 1.27)):
        for j, z in enumerate((SZ - 3.8, SZ + 3.8)):
            parts[f"tail{i}{j}"] = y_hole(x, 10, z, 14, 1.6)
    return parts


def slider():
    parts = {"flag": flag()}
    for z in (72, 92):
        parts[f"long_screw{z}"] = y_hole(-10, 33, z, 10, 2.4).union(
            y_hole(-10, 26.5, z, 3, 5.5)
        )
        parts[f"shim{z}"] = y_hole(-10, 28.5, z, 1, 6.6).cut(
            y_hole(-10, 28.5, z, 2, 3.2)
        )
    return parts


def bed(p, flag_side=False):
    q = p.rotate(
        (0, 0, 0), (0, 1, 0) if flag_side else (1, 0, 0), 90 if flag_side else 180
    )
    b = q.val().BoundingBox()
    return q.translate((-b.xmin, -b.ymin, -b.zmin))


def hardware():
    fixed, slide = sweep.installed()
    for z in (72, 92):
        del slide[f"block_screw_-10_{z}"]
    return fixed, slide


def travel():
    fixed, slide = hardware()
    frame = motion.cabinet_frame()
    del frame["insert"]
    frame.update(motion.gantry())
    frame.update(sweep.pack(fixed))
    stationary_parts = stationary()
    rig.check(sweep.pack(stationary_parts))
    fixed_shapes = sweep.solids(frame)
    for name, obj in stationary_parts.items():
        sh = obj.val()
        for n, s in fixed_shapes.items():
            if (
                sweep.separating_bound(sh.BoundingBox(), s.BoundingBox()) <= 0
                and sh.intersect(s).Volume() > 1e-5
            ):
                raise ValueError(f"fixed {name}/{n}")
            if (
                sweep.separating_bound(sh.BoundingBox(), s.BoundingBox())
                < ADJUST + sweep.EPS
            ):
                if sh.distance(s) < sweep.EPS:
                    if n != "beam" or name not in (
                        "carrier",
                        "beam_bolt0",
                        "beam_bolt1",
                    ):
                        raise ValueError(f"unexpected touch {name}/{n}")
                    for offset in (-ADJUST, ADJUST):
                        if sh.translate((offset, 0, 0)).intersect(s).Volume() > 1e-5:
                            raise ValueError(f"adjust {name}/{n}")
                else:
                    sweep.prove(
                        lambda x, a=sh: a.translate((x, 0, 0)),
                        s,
                        1,
                        -ADJUST,
                        ADJUST,
                        name + "/" + n,
                    )
    moving = slide | slider()
    for lift in (0, 4):
        mob = motion.moving(0, lift, 12) | sweep.pack(moving)
        rig.check(mob)
    # Use the existing full-lift conservative solids, including intermediate horn angles.
    rig.check(sweep.pack(pen_drive.additions() | slider() | slide))
    # The rolling servo leg and guides share a separate Y band.
    if (
        min(p.val().BoundingBox().ymin for p in (stationary_parts | slider()).values())
        <= pen_drive.FRONT + 4.5
    ):
        raise ValueError("servo lead")
    new = sweep.solids(sweep.pack(stationary_parts))
    old = sweep.LEFT, sweep.RIGHT
    try:
        sweep.LEFT, sweep.RIGHT = MIN_X, MAX_X
        sweep.carriage_sweep(sweep.solids(frame), moving)
        sweep.LEFT -= ADJUST
        sweep.RIGHT += ADJUST
        sweep.carriage_sweep(new, moving)
        for name, p in pen_drive.additions().items():
            sh = p.val()
            for n, s in new.items():
                sweep.prove(
                    lambda x, a=sh: a.translate((x, 0, 0)),
                    s,
                    1,
                    sweep.LEFT,
                    sweep.RIGHT,
                    name + "/" + n,
                )
    finally:
        sweep.LEFT, sweep.RIGHT = old
    # Mid-travel service with the new fixed components and flag in place.
    sweep.service(fixed_shapes | new | sweep.solids(sweep.pack(moving)))
    # Optical shutter covers the projected aperture within the slot.
    target = block(SX, SY + 8.2, SZ, 1, 0.1, 1).val()
    blade = moving["flag"].val()
    for x, fraction in ((MIN_X, 1), (TRIP, 0.5), (-130, 0)):
        if (
            abs(
                blade.translate((x, 0, 0)).intersect(target).Volume() / target.Volume()
                - fraction
            )
            > 1e-5
        ):
            raise ValueError(f"aperture at {x}")
    for x in (MIN_X, TRIP, -130, 0, 130, MAX_X):
        parts = motion.moving(x, 4, 12) | sweep.pack(
            {k: p.translate((x, 0, 0)) for k, p in moving.items()}
        )
        a = parts["flag"][0].val()
        print(
            f"X {x:.2f} flag to sensor {a.distance(stationary_parts['fork'].val()):.3f} mm"
        )
    return frame


def export():
    group = cq.Assembly(name="Optical")
    add = stationary() | {k: v.translate((TRIP, 0, 0)) for k, v in slider().items()}
    for name, p in add.items():
        group.add(p, name=name)
        if name in ("carrier", "flag"):
            path = HERE / (name + ".stl")
            cq.exporters.export(
                bed(p, name == "flag"), str(path), tolerance=0.01, angularTolerance=0.1
            )
            check_stl(path)
    path = HERE / "home.step"
    group.export(str(path))
    readback = cq.importers.importStep(str(path)).solids().vals()
    if len(readback) != len(add) or any(not p.isValid() for p in readback):
        raise ValueError("STEP failed readback")


if __name__ == "__main__":
    travel()
    if "--export" in sys.argv:
        export()
