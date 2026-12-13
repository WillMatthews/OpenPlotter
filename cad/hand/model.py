"""Hand-fed 350 mm beam, DLC32, raised window and FS90. Dimensions in mm."""

from functools import cache
from pathlib import Path

import case
import pen_drive as d
from glazing import model as glazing
from hand.power import BORE, TAIL, mount
from hand_home import model as home
from manual import model as manual
from pen_wire import wire as w
from rig import block
from square import stop

HERE = Path(__file__).resolve().parent


def sill(side, original):
    # Extend the original adhesive interfaces 0.15 mm to merge the prints.
    shape = original
    for x0, x1 in [(-161, -2.1)] if side == "L" else [(0.2, 20), (39, 179.5)]:
        bed = case.incline(block((x0 + x1) / 2, -140.05, 0, x1 - x0, 8, 0.6))
        channel = d.guide(x0, x1)
        if x0 == 39:
            # Static round return needs a deeper floor than the moving flat strip.
            channel = channel.cut(w.box(38, 180, -32.1, -25.9, 99.85, 106))
        shape = shape.union(bed).union(channel)
    if side == "R":
        for station in (70, 145):
            shape = shape.cut(block(station, -29, 98, 3, 16, 1.8))
        shape = shape.union(case.incline(block(25.5, -140, 0, 11, 8, 0.6))).union(
            w.clamp(False)["support"]
        )
    return shape


def pack(prefix, parts, x=0):
    return {
        prefix + k: (p.translate((x, 0, 0)), "grey", None) for k, p in parts.items()
    }


@cache
def frame():
    items = manual.frame().copy()
    stop.roof(items)
    mount(items)
    items.update(glazing.parts())
    for k in ("key0", "key1", "key2", "light"):
        del items[k]
    for sign, side in ((-1, "L"), (1, "R")):
        del items["fascia" + side]
        front = block(sign * 102.1, -38, 76.5, 203.8, 4, 35)
        for part in ("end", "throat", "apron"):
            front = front.union(items.pop(part + side)[0])
        items["front" + side] = (front, "ink", "front")
    lip, col, bed = items["lipR"]
    items["lipR"] = (lip.cut(w.post(*BORE, 87, 101, 4)), col, bed)
    for side in "LR":
        name = "sill" + side
        items[name] = sill(side, items[name][0]), "ink", "slope"
    parts = w.clamp(False)
    del parts["support"]
    parts["return"] = w.wire(TAIL, 6, 3.8)
    return items | pack("fixed_", parts)


@cache
def mobile():
    return w.moving() | {name: p for name, p in d.additions().items() if name != "mast"}


def build(x=0, lift=4, rear=105, keys=False):
    items = frame().copy()
    items.update(
        {
            k: v
            for k, v in manual.build(x, lift, rear).items()
            if k not in manual.frame() and k not in ("servo", "carriage")
        }
    )
    items.update(home.build(x))
    items.update(pack("moving_", mobile(), x))
    items["ribbon"] = (d.ribbon(x), "sun", None)
    if keys:
        if rear != stop.FACE or x != 0 or lift != 4:
            raise ValueError(
                "Use keys only at centre with the raised pen and registered sheet"
            )
        for sign, s in ((-1, "L"), (1, "R")):
            items["stop" + s] = (stop.key(sign * stop.X), "sun", None)
    return items
