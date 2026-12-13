"""Independent service, key removal and carriage sweeps on the combined cabinet."""

import electrics as e
import sweep
from hand import model as h
from hand.power import leads
from hand_home import model as home
from pen_wire import wire as w
from rig import block


def service(parts):
    # Remove paper and loading keys, park with pen up. Include a 40 mm
    # translation of every point, even on the front above the slot.
    fixed = {
        k: v
        for k, v in parts.items()
        if k not in {"frontL", "frontR", "riser_-30", "sheet", "stopL", "stopR"}
        and not k.startswith("riser_screw")
    }
    box = w.box
    path = {
        "front": (box(-204, 204, -80, -36, 0, 52),),
        "upper": (box(-204, 204, -80, -36, 59, 94),),
        "left": (box(-204, -156, -80, -36, 52, 59),),
        "right": (box(156, 204, -80, -36, 52, 59),),
        "timber": (box(-148, 128, -75, -23, 0, 52.1),),
        "relief": (box(128, 148, -75, -23, 18, 52.1),),
    }
    for x in (-70, 0, 100):
        path[f"pad{x}"] = (block(x, -55.5, 23, 30, 41, 34),)
    e.ensure_clear(path, fixed)
    print("Face + riser pull clear", flush=True)
    # Unplug the DC lead, remove the four base screws, disconnect the loom
    # and hold it out of the swept volume before pulling the sled.
    for k in (
        list(e.controller())
        + list(e.mounting())
        + ["dc_plug_allowance", "dc_wire_allowance"]
    ):
        del fixed[k]
    boxes = [p.val().BoundingBox() for p, *_ in e.controller().values()]
    x0, x1 = min(b.xmin for b in boxes), max(b.xmax for b in boxes)
    y0, y1 = min(b.ymin for b in boxes), max(b.ymax for b in boxes)
    if y1 - 160 > -40:
        raise ValueError("sled still in cabinet")
    sled = box(x0, x1, y0 - 160, y1, 0, max(b.zmax for b in boxes))
    park = block(-143, 5, 15, 26, 20, 18)
    e.ensure_clear({"sled": (sled,)}, fixed)
    e.expect_gap(sled, park, 3, "parked plug")
    e.expect_gap(sled, fixed["shaft"][0], 8, "shaft")
    print("Sled pull clear", flush=True)


def slide(parts):
    # Sweep the complete new lead and servo assembly with the contact
    # handled by the dedicated switch analysis. The flexible working loop
    # and its terminal faces have separate checks.
    static = sweep.solids(h.frame() | home.build())
    del static["home_tip"]
    moving = {k: p.val() for k, p in h.mobile().items()}
    for n in ("adapter", "horn", "barrel", "belt_link", "block", "belt_clamp"):
        moving[n] = parts[n][0].val()
    bounds = {n: p.BoundingBox() for n, p in static.items()}
    count = 0
    for n, p in moving.items():
        a = p.BoundingBox()
        for k, q in static.items():
            b = bounds[k]
            if a.ymin > b.ymax or b.ymin > a.ymax or a.zmin > b.zmax or b.zmin > a.zmax:
                continue
            low, high = max(-133, b.xmin - a.xmax), min(130, b.xmax - a.xmin)
            if low > high:
                continue
            # Original guide and belt running faces are intentional contacts.
            if n in (
                "adapter",
                "horn",
                "barrel",
                "belt_link",
                "block",
                "belt_clamp",
            ) and not k.startswith(
                (
                    "sill",
                    "front",
                    "lip",
                    "turn",
                    "pin",
                    "fixed_",
                    "home_",
                    "window",
                    "sideR",
                )
            ):
                continue
            count += sweep.prove(
                lambda x, p=p: p.translate((x, 0, 0)), q, 1, low, high, n + "/" + k
            )
    print(count, "translation checks", flush=True)


def keys(parts):
    for s, t in ((-1, "L"), (1, "R")):
        x = s * h.stop.X
        blade = block(x, 202, (54.1 + 117.5 + 60) / 2, 14, 8, 117.5 + 60 - 54.1)
        cap = block(x, 198, (113.5 + 134.5 + 60) / 2, 14, 24, 81)
        e.ensure_clear(
            {"key" + t: (blade.union(cap),)},
            {k: v for k, v in parts.items() if k != "stop" + t},
        )
    print("Key pulls clear", flush=True)


def audit():
    parts = h.build(rear=198, keys=True)
    keys(parts)
    for a, b in (
        ("fixed_return", "sillR"),
        ("fixed_return", "lipR"),
        ("feed_branch", "frontR"),
        ("feed_branch", "clevisR"),
        ("regulator", "frontR"),
        ("regulator", "belt"),
        ("sideR", "belt"),
    ):
        print(a, b, round(parts[a][0].val().distance(parts[b][0].val()), 4), flush=True)
    print(leads(), sum(leads().values()), flush=True)
    service(parts)
    slide(parts)


if __name__ == "__main__":
    audit()
