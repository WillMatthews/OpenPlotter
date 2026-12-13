"""Fit the powered exit and manual cam lift to the hanging A4 pocket."""

import json
from functools import lru_cache
from math import pi

import basket
import cadquery as cq
import exit_lift as lift
import tray
from case import on_bed
from rig import NIP, OUT, PAPER, block, check, round_x
from sweep import prove, solids
from verify import check_stl

DEST = OUT / "pocket_lift"
GUIDE = NIP + PAPER + basket.HOLD_GAP + 5
Y = -basket.HOLD


@lru_cache(maxsize=1)
def link():
    """Retain the hanger below the lift, splicing in the original cam guides."""
    arm = basket.arm().cut(block(165, -55, 81, 50, 100, 60))
    tower = lift.floor().intersect(block(168.55, lift.Y, 70, 15.1, 36, 40))
    boss = block(162.5, Y + 1, GUIDE - 4, 3, 9, 14)
    return arm.union(tower).union(boss).cut(round_x(169, Y, GUIDE, 21, 4.25))


@lru_cache(maxsize=1)
def fixed():
    parts = basket.basket()
    for name in ("exit_shaft", "driveL", "driveR"):
        del parts[name]
    parts["linkR"] = (link(), "bone", "side")
    parts["linkL"] = (link().mirror("YZ"), "bone", "side")
    return parts


def install(items):
    """Replace a folding receiver in an exit_lift-equipped assembly at any lift."""
    result = {n: v for n, v in items.items() if not n.startswith("tray_")}
    h = result["exit_shaft"][0].val().BoundingBox().zmin + 4 - lift.PRESS
    if not -1e-6 <= h <= 5.000001:
        raise ValueError("unexpected shaft travel")
    relief = (
        round_x(170, Y, GUIDE, 14, 5)
        .union(block(170, Y, GUIDE - 5, 14, 5, 10))
        .translate((0, 0, h))
    )
    for side, tool in (("R", relief), ("L", relief.mirror("YZ"))):
        name = "exit_slide" + side
        wp, col, bed = result[name]
        result[name] = (wp.cut(tool), col, bed)
    result.update(fixed())
    if "copies" in result:
        result["copies"] = (
            block(
                0,
                -85,
                basket.FLOOR + basket.LENGTH / 2,
                basket.WIDTH,
                9 * PAPER,
                basket.LENGTH,
            ),
            "paper",
            None,
        )
    return result


def sweep(down):
    """Check moving solids through full lift, excluding wheel/paper and cam contacts."""
    parts = solids(down)
    static = {
        n: p
        for n, p in parts.items()
        if (not n.startswith("exit_") and n != "sheet")
        or n.startswith(("exit_cover", "exit_rod", "exit_stop", "exit_knob"))
    }
    boxes = {n: p.BoundingBox() for n, p in static.items()}
    intervals = 0
    for name, shape in parts.items():
        if name in static or name.startswith(("sheet", "exit_cam", "exit_lock")):
            continue
        b = shape.BoundingBox()

        def raised(d, *, shape=shape):
            return shape.translate((0, 0, d))

        for label, p in static.items():
            bounds = boxes[label]
            if (
                bounds.zmin > b.zmax + 5.01
                or bounds.zmax < b.zmin - 0.01
                or bounds.xmin > b.xmax + 0.01
                or bounds.xmax < b.xmin - 0.01
                or bounds.ymin > b.ymax + 0.01
                or bounds.ymax < b.ymin - 0.01
            ):
                continue
            intervals += prove(raised, p, 1, 0, 5, f"{name}/{label}")
    # Full rotational hull of each cam must also clear the new side links.
    for sign, side in ((1, "R"), (-1, "L")):
        hull = round_x(sign * lift.CENTRE, lift.Y, lift.ROD, 8, 2 * (lift.R + lift.ECC))
        for name in fixed():
            if hull.val().distance(parts[name]) < 1e-5:
                raise ValueError(f"cam {side}/{name}")
    return intervals


def export(parts):
    DEST.mkdir(parents=True, exist_ok=True)
    model = cq.Assembly(name="PocketLift")
    for name, (wp, _, _) in parts.items():
        model.add(wp, name=name)
        if name not in ("linkR", "linkL", "exit_slideR", "exit_slideL"):
            continue
        # Lay the inboard faces on the bed so the guide rails grow outwards.
        if name.endswith("R"):
            wp = wp.rotate((0, 0, 0), (0, 1, 0), 180)
        path = DEST / (name + ".stl")
        cq.exporters.export(on_bed(wp, "side"), str(path), tolerance=0.02)
        check_stl(path)
    path = DEST / "pocket_lift.step"
    model.export(str(path))
    saved = cq.importers.importStep(str(path)).solids().vals()
    if len(saved) != len(parts) or not all(s.isValid() for s in saved):
        raise ValueError("invalid STEP round trip")
    print("STEP solids", len(saved), flush=True)


def mechanics(parts):
    """Use the actual reduced slide volumes and a simply supported lower axle."""
    import exit_load

    groups = exit_load.masses()
    for side in ("L", "R"):
        shape = parts["exit_slide" + side][0].val()
        groups["slide" + side] = (shape.Volume() * 0.85 / 1000, shape.Center().x)
    nominal = exit_load.evaluate(groups)
    binding = exit_load.evaluate(
        groups, slider_loss=0.22, mu=0.25, drag=0.15, cam_mu=0.4
    )
    length = 2 * basket.CHEEK
    ei = 200000 * pi * 4**4 / 64
    gravity = exit_load.G
    own = 7.85e-6 * gravity * pi * 4**2 / 4
    loads = []
    for side in ("L", "R"):
        # Full steel rings bound plain idler weights. The hollow sleeves rest on
        # their two narrow end lands. Split the printed weight equally.
        idler = parts["idler" + side][0].val()
        force = nominal["sides"][side]["normal_n"] + idler.Volume() * 7.85e-6 * gravity
        loads.append((basket.CHEEK + idler.Center().x, force))
        sleeve = parts["sleeve" + side][0].val()
        for d in (-61.5, 61.5):
            loads.append(
                (
                    basket.CHEEK + sleeve.Center().x + d,
                    sleeve.Volume() * 0.85e-6 * gravity / 2,
                )
            )

    def sag(x):
        # Superpose self-weight and point loads. Reflect the beam whenever
        # the observation lies to the right of a point load.
        total = own * x * (length**3 - 2 * length * x**2 + x**3) / (24 * ei)
        for a, force in loads:
            u, b = (x, length - a) if x <= a else (length - x, a)
            total += force * b * u * (length**2 - b**2 - u**2) / (6 * length * ei)
        return total

    if abs(sag(0)) + abs(sag(length)) > 1e-8:
        raise ValueError("end displacement")
    report = {
        "nominal": nominal,
        "binding": binding,
        "lower_bar_sag_mm": {
            key: sag(basket.CHEEK + x)
            for key, x in (("left", -140), ("centre", 0), ("right", 140))
        },
    }
    (DEST / "load.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


def main():
    import integration

    for pose in ("draw", "eject"):
        parts = install(integration.build(**integration.POSES[pose]))
        check(parts)
        print(pose, len(parts), "solids", flush=True)
        if pose == "draw":
            export(
                {
                    name: value
                    for name, value in parts.items()
                    if name.startswith("exit_") or name in fixed()
                }
            )
        else:
            print("proved intervals", sweep(parts), flush=True)
    mechanics(parts)
    check(install(lift.at(tray.tray(), 90)))
    print("mid-cam pose checked")


if __name__ == "__main__":
    main()
