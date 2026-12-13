"""Verify the exported, populated PCB in the manual cabinet at the common sled datum."""

import sys

from pins import HERE, ROOT

sys.path.insert(0, str(ROOT / "cad"))
import cadquery as cq
import electrics as e
from case import cabinet_frame
from rig import block


def placed():
    step = cq.importers.importStep(str(HERE / "lean.step")).solids().vals()

    def bounds(s):
        b = s.BoundingBox()
        return tuple(
            round(getattr(b, k), 2)
            for k in ("xmin", "xmax", "ymin", "ymax", "zmin", "zmax")
        )

    boxes = [bounds(s) for s in step]
    # Verify actual footprint orientations, including the shifted antenna and USB.
    required = [
        (8.10, 36.30, 2.90, 54.70, 12.63, 14.24),
        (18.2, 26.2, 2.2, 8.8, 14.24, 17.44),
        (50.73, 65.97, 29.95, 50.27, 12.63, 14.24),
        (50.73, 65.97, 4.45, 24.77, 12.63, 14.24),
    ]
    for target in required:
        if not any(
            all(abs(a - b) < 0.015 for a, b in zip(box, target)) for box in boxes
        ):
            raise ValueError(("recheck module", target))
    if sum(abs(b[-1] - 23.54) < 0.02 for b in boxes) != 12:
        raise ValueError("missing cooler fins")
    print(len(step), "solids, USB and module stations and 12 fins verified", flush=True)
    return {
        f"body_{i}": (cq.Workplane().add(s.translate((e.LEFT, e.FRONT, e.POST_Z))),)
        for i, s in enumerate(step)
    }


def main():
    body = placed()
    sled = e.controller()
    sled = {
        name: v
        for name, v in sled.items()
        if name.startswith("board_screw") or name == "sled"
    }
    obstacles = cabinet_frame()
    obstacles["riser_-30"] = (e.riser(),)
    obstacles.update(sled | e.mounting() | e.riser_mounts())
    e.ensure_clear(body, obstacles)
    print(
        "STEP against",
        len(obstacles),
        "manual cabinet and sled solids clear",
        flush=True,
    )
    # USB lead at Z22.84, short straight plug, R16 bend to left, cable OD4.
    x, y, z = -90.8, 22.14, 22.84
    p = (
        cq.Workplane("XY", origin=(0, 0, z))
        .moveTo(x, y - 18)
        .radiusArc((x - 16, y - 34), 16)
        .lineTo(-116, y - 34)
    )
    cable = cq.Workplane("XZ", origin=(x, y - 18, z)).circle(2).sweep(p)
    # Additional volume above the connector bodies for lead tails and boots.
    paths = {
        "usb_plug": (block(x, y - 9, z, 11, 18, 6),),
        "usb_elbow": (cable,),
        "J1": (block(-36.54, 98, 15, 10, 16, 5),),
        "J2": (block(-57.62, 98, 15, 20, 16, 5),),
        "J3": (block(-29, 60.17, 25.9, 6, 12.4, 20),),
        "J4": (block(-29, 34.67, 25.9, 6, 12.4, 20),),
        "J5": (block(-109.3, 59.73, 21.3, 3, 5.3, 20),),
        "J6": (block(-109.3, 43.19, 21.3, 3, 10.3, 20),),
        "J7": (block(-71, 40.46, 21.3, 3, 8, 20),),
    }
    # A female plug surrounds its own vertical male contact. Keep the neighbours.
    for key, (probe,) in paths.items():
        others = body.copy()
        if key in ("J5", "J6", "J7"):
            center = probe.val().Center()
            for label, (s,) in body.items():
                box = s.val().BoundingBox()
                if (
                    abs(box.center.x - center.x) < 0.1
                    and abs(box.center.y - center.y) < 0.1
                    and box.zlen < 13
                    and box.xlen < 3
                ):
                    del others[label]
            if len(others) != len(body) - 1:
                raise ValueError((key, "mating header not found"))
        e.ensure_clear({key: (probe,)}, others | obstacles)
    print("Plug probes and initial USB bend clear")
    hi = max(p.val().BoundingBox().zmax for (p,) in body.values())
    lo = min(p.val().BoundingBox().zmin for (p,) in body.values())
    print(
        "Z min/max",
        round(lo, 3),
        round(hi, 3),
        "deck gap",
        round(obstacles["deck"][0].val().BoundingBox().zmin - hi, 3),
        "over 3 mm sled",
        round(lo - 3, 3),
    )


if __name__ == "__main__":
    main()
