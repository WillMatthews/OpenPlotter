"""Match the grit shaft height to a measured physical wheel OD in mm.

Only explicit --out creates files, always in a new directory. The deck, pen,
pinch pivots, release bore, sensors and auxiliary nips keep their coordinates.
"""

import argparse
import math
from pathlib import Path

import cadquery as cq
import jig
import release
import rig
from verify import check_stl

TARGET = 0.20
DECK = rig.NIP - TARGET
LIMITS = 16.20, 16.80
WINDOW = 0.10, 0.30  # provisional bench screen, not a tracking tolerance


def setting(od, economy=False):
    if (rig.SHAFT_Z, rig.GRIT_OD, rig.TRACK, rig.NIP) != (46, 16.6, 143, 54.3):
        raise ValueError("expected the original M1 paper and bearing coordinates")
    if not LIMITS[0] <= od <= LIMITS[1]:
        raise ValueError(f"physical OD outside {LIMITS} mm")
    z = rig.NIP - od / 2
    rise = z - rig.SHAFT_Z
    old_y = math.sqrt(70**2 - (rig.SHAFT_Z - rig.MOTOR_Z) ** 2) if economy else rig.MY
    centre = math.hypot(old_y, rig.SHAFT_Z - rig.MOTOR_Z)
    y = math.sqrt(centre**2 - (z - rig.MOTOR_Z) ** 2)
    angle = math.degrees(
        math.atan2(rig.MOTOR_Z - z, y) - math.atan2(rig.MOTOR_Z - rig.SHAFT_Z, old_y)
    )
    web = math.hypot(release.Y, z - release.Z) - rig.BEARING_POCKET / 2 - 4.1
    if web < 1.2 or abs(y - rig.MY) > 2.5:
        raise ValueError("release ligament or tension slot exhausted")
    return {
        "physical_od": od,
        "shaft_z": z,
        "shift": rise,
        "motor_y": y,
        "motor_dy": y - old_y,
        "belt_angle_deg": angle,
        "slot_reserve": 2.5 - abs(y - rig.MY),
        "release_web": web,
        "steps_per_mm": (3200 if economy else 9600) / (math.pi * od),
    }


def assess(ranges, uncertainty, drop=0.0):
    """Installed deck-relative crown extrema per track, with measurement uncertainty."""
    if (
        len(ranges) != 4
        or not all(map(math.isfinite, [*ranges, uncertainty, drop]))
        or min(uncertainty, drop) < 0
    ):
        raise ValueError("need two min/max pairs and non-negative uncertainty and drop")
    if ranges[0] > ranges[1] or ranges[2] > ranges[3]:
        raise ValueError("reversed extrema")
    lo, hi = min(ranges) - uncertainty - drop, max(ranges) + uncertainty
    return lo, hi, lo >= WINDOW[0] - 1e-10 and hi <= WINDOW[1] + 1e-10


def gauge(track):
    """Trial bridge envelope with the pinch secured up and paper removed."""
    if track not in (0, -rig.TRACK, rig.TRACK):
        raise ValueError("unknown contact")
    toward = 1 if track >= 0 else -1
    parts = {
        "bridge": rig.block(track, 0, DECK + 0.90, 8, 50, 0.80),
        "blade": rig.block(track - 6 * toward, 0, DECK + 0.35, 20, 8, 0.30),
    }
    for y in (-18, 18):
        parts["foot" + str(y)] = rig.block(track, y, DECK + 0.25, 8, 6, 0.5)
    return {key: (part, "grey", None) for key, part in parts.items()}


def cheek(original, x, z):
    """Re-cut both concentric seats. A local plug leaves all other features intact."""
    sign = 1 if x > 0 else -1
    # Plug is confined to solid web between the old bore and the M6 journal.
    plug = rig.round_x(x, 0, rig.SHAFT_Z, 10, rig.BEARING_POCKET + 0.2)
    fixed = (
        original.union(plug)
        .cut(rig.round_x(x, 0, z, 12, 17))
        .cut(rig.round_x(x + sign * 2, 0, z, 8, rig.BEARING_POCKET))
    )
    if abs(fixed.val().Volume() - original.val().Volume()) > 1e-4:
        raise ValueError("seat intersects another feature")
    return fixed


def adjust(items, od):
    """Return just the changed parts of an existing jig, M1 or pocket assembly."""
    hand = "cheekL" in items
    economy = "shaft_20T" in items
    config = setting(od, economy)
    z = config["shaft_z"]
    dz = config["shift"]
    if not hand and abs(items["right_grit"][0].val().Center().x - rig.TRACK) > 1e-6:
        raise ValueError("the narrow pinch alternative is outside this study")
    changed = {}

    def put(name, shape):
        changed[name] = (shape, *items[name][1:])

    def shift(name, dy=0, dz=dz):
        put(name, items[name][0].translate((0, dy, dz)))

    shift("shaft")
    for sign, side in ((-1, "left"), (1, "right")):
        end = side[0].upper()
        name = "cheek" + end if hand else side + "_cheek"
        x = sign * (jig.CHEEK_X if hand else 171)
        put(name, cheek(items[name][0], x, z))
        if hand:
            for key in ("bearing", "shim", "collar"):
                shift(key + end)
        else:
            shift(side + "_bearing")
            put(side + "_grit", rig.tube(sign * rig.TRACK, 0, z, 8, od, 8))
    if hand:
        put("grit", rig.tube(0, 0, z, 8, od, 8))
        for key in ("wheel", "clamp", "clamp_head", "clamp_nut"):
            shift(key)
    else:
        shift("shaft_20T" if economy else "shaft_60T")
        for key in ("motor", "motor_shaft", "20T"):
            shift(key, config["motor_dy"], 0)
        # Rigid rotation preserves the pitch length, wraps and tangent spans.
        put(
            "belt",
            items["belt"][0]
            .translate((0, 0, dz))
            .rotate((0, 0, z), (1, 0, z), config["belt_angle_deg"]),
        )
    return changed


def verify(items, changed):
    """Exact solid intersections for all pairs involving a replacement part."""
    seen = {}
    for name, (part, *_) in (items | changed).items():
        s = part.val()
        if name in changed and (len(part.solids().vals()) != 1 or not s.isValid()):
            raise ValueError("invalid solid " + name)
        box = s.BoundingBox()
        for other, (t, b) in seen.items():
            if name not in changed and other not in changed:
                continue
            if any(
                getattr(box, k + "max") <= getattr(b, k + "min") + 1e-6
                or getattr(b, k + "max") <= getattr(box, k + "min") + 1e-6
                for k in "xyz"
            ):
                continue
            if s.intersect(t).Volume() > 1e-5:
                raise ValueError(f"interference {name} / {other}")
        seen[name] = (s, box)
    for name, (part, *_) in changed.items():
        if (
            name.endswith("grit")
            and abs(part.val().BoundingBox().zmax - rig.NIP) > 1e-5
        ):
            raise ValueError("wrong crown height")


def study(od, kind):
    if kind == "jig":
        items = jig.assembly()
    elif kind == "pocket":
        items = release.frame()
        items.update(release.release())
    elif kind in ("m1", "direct"):
        items = rig.assembly(economy=kind == "direct")
    else:
        raise ValueError(kind)
    changed = adjust(items, od)
    verify(items, changed)
    return changed


def export(changed, folder):
    folder.mkdir(parents=True, exist_ok=False)
    model = cq.Assembly(name="Crown")
    for name, (part, *_) in changed.items():
        model.add(part, name=name)
        if "cheek" in name:
            out = folder / (name + ".stl")
            label = "L" if name.startswith("left") or name.endswith("L") else "R"
            cq.exporters.export(
                jig.flat(part, "outside", label),
                str(out),
                tolerance=0.005,
                angularTolerance=0.05,
            )
            check_stl(out)
    target = folder / "changed.step"
    model.export(str(target))
    parts = cq.importers.importStep(str(target)).solids().vals()
    if len(parts) != len(changed) or not all(s.isValid() for s in parts):
        raise ValueError("STEP readback failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("od", type=float, help="mean physical outside diameter in mm")
    parser.add_argument(
        "--kind", choices=("m1", "direct", "jig", "pocket"), default="m1"
    )
    parser.add_argument(
        "--out", type=Path, help="new directory for the two cheeks and STEP overlay"
    )
    parser.add_argument(
        "--installed", type=float, nargs=4, metavar=("L_MIN", "L_MAX", "R_MIN", "R_MAX")
    )
    parser.add_argument(
        "--uncertainty", type=float, help="bound in mm for installed reading"
    )
    parser.add_argument(
        "--drop", type=float, help="worst extra loss in mm on applying the pinch load"
    )
    args = parser.parse_args()
    if len({v is None for v in (args.installed, args.uncertainty, args.drop)}) > 1:
        parser.error("use --installed, --uncertainty and --drop together")
    try:
        params = setting(args.od, args.kind == "direct")
        for k, v in params.items():
            if (args.kind != "jig" or k in ("physical_od", "shaft_z", "shift")) and (
                k != "release_web" or args.kind == "pocket"
            ):
                print(f"{k} {v:.5f}")
        if args.installed:
            lo, hi, ok = assess(args.installed, args.uncertainty, args.drop)
            print(f"installed range with uncertainty {lo:.4f} to {hi:.4f} mm")
            if not ok:
                parser.exit(1, "HOLD: crown outside provisional window\n")
        changed = study(args.od, args.kind)
        print(f"Checked {len(changed)} replacement solids in {args.kind}")
        if args.out:
            export(changed, args.out)
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
