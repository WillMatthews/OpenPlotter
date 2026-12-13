"""Compose the assisted prototypes. Selection is explicit to avoid duplicate parts."""

from functools import lru_cache

import auxiliary
import cadquery as cq
import electrics
import exit_lift
import feedback
import feeder
import relay_lift
import release
import tray
import treads
from rig import OUT, block, check
from sweep import installed, pack


@lru_cache(maxsize=1)
def base():
    parts = release.frame()
    parts["base"] = (electrics.drilled(parts["base"][0]), "wood", None)
    parts["riser_-30"] = (electrics.riser(), "wood", None)
    for kit in (
        electrics.controller(),
        electrics.power_path(),
        electrics.mounting(),
        electrics.restraint(),
        electrics.riser_mounts(),
        pack(installed()[1]),
    ):
        if kit.keys() & parts.keys():
            raise ValueError(kit.keys() & parts.keys())
        parts.update(kit)
    return auxiliary.modify(parts)


@lru_cache(maxsize=2)
def tread(pick):
    return treads.wheel(pick)


def build(*, grip=0, relay=relay_lift.UP, exit_mm=5, wing=0, rear=3):
    items = release.combined(base(), grip)
    items.update(auxiliary.drives(relay))
    items = relay_lift.install(items, relay)
    items = feedback.fit_feed(items, relay)
    for name, (_, y, z) in auxiliary.locations(relay).items():
        for s, side in ((-1, "L"), (1, "R")):
            del items[name + "_tyre" + side]
            for key, (shape, col, _) in tread(name == "pick").items():
                items[name + "_" + key + side] = (
                    shape.translate((80 * s, y, z)),
                    col,
                    None,
                )
    if wing:
        items.update(tray.tray(wing))
    items = exit_lift.install(items, exit_mm)
    del items["sheet"]
    if rear is not None:
        items["sheet"] = (block(0, rear - 105, 54.35, 297, 210, 0.1), "paper", None)
        if rear == feeder.REGISTER_Y:
            sheet = feeder.feed_path().intersect(block(0, rear - 105, 54, 300, 210, 5))
            items["sheet"] = (sheet, "paper", None)
    items["copies"] = (
        block(0, -165, tray.FLOOR_Z + 0.45, 297, 210, 0.9),
        "paper",
        None,
    )
    return items


POSES = {
    "registered": {"rear": 198},
    "handoff": {"rear": 198, "relay": 0},
    "draw": {},
    "eject": {"grip": release.TRAVEL, "exit_mm": 0, "rear": -60.5},
    "drop": {"grip": release.TRAVEL, "wing": 90, "rear": None},
}


def export():
    import math
    from sweep import prove

    handle = release.handle().val()
    for name, obstacle in {
        "knob": release.round_x(-209, -61, 80.1, 10, 22),
        "pin": release.round_x(-209, -54, 80.1, 18, 6),
    }.items():
        prove(
            lambda angle: release.twist(handle, angle),
            obstacle.val(),
            math.radians(70),
            0,
            release.TRAVEL,
            name,
        )
    for pose, options in POSES.items():
        parts = build(**options)
        print(pose, len(parts), flush=True)
        check(parts)
        if pose == "draw":
            model = cq.Assembly(name="Assisted")
            for name, (part, _, _) in parts.items():
                model.add(part, name=name)
            model.export(str(OUT / "assisted.step"))


if __name__ == "__main__":
    export()
