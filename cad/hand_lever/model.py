"""Manual over-centre grip option for the 350 mm hand feed assembly."""

from functools import cache
from pathlib import Path

import release as r
from hand import model as hand
from rig import block, round_x

HERE = Path(__file__).resolve().parent
REPLACE = ("sideL", "left_cheek", "right_cheek")
ADD = ("camL", "camR", "journalL", "journalR", "lever", "stop_sleeve")
DECK = 54.1
REAR = hand.stop.FACE
TIP = REAR - 210
OPEN = r.TRAVEL


@cache
def pusher():
    """Rear edge of each finger at Y−12. Translation in Y applies to the whole tool."""
    # Grip at front, V-like centre notch at the cabinet seam. Two independent
    # contact pads leave a generous cutout near the pen and grit tracks.
    rail = block(0, -62, DECK + 5.5, 230, 8, 11).edges("|Z").fillet(2)
    rail = rail.cut(block(0, -62, DECK + 11, 1.6, 10, 1.6))
    for x in (-105, 105):
        t = block(x, -36, DECK + 0.8, 20, 48, 1.6)
        t = t.union(block(x, -46, DECK + 4, 20, 4, 8))
        t = t.cut(block(x, -40, DECK + 1.6, 22, 1, 1))
        rail = rail.union(t)
    return rail


@cache
def bored():
    # The hand-feed base already has countersunk anchors, and its right side
    # carries the regulator. Only these three pieces are replaced.
    parts = {}
    for name in REPLACE:
        p, c, _ = hand.frame()[name]
        if name == "sideL":
            p = p.cut(round_x(-206, r.Y, r.Z, 10, 9)).cut(
                round_x(-206, r.Y + r.STOP, r.Z, 10, 4.3)
            )
        else:
            p = p.cut(round_x(0, r.Y, r.Z, 380, 8.2))
        parts[name] = (p, c, "side")
    return parts


def install(data, angle=0, gap=r.GAP):
    if not 0 <= angle <= OPEN:
        raise ValueError("outside mechanical stops")
    data = data | bored()
    fitted = r.combined(data, angle, gap)
    # Retain purchased arm bushes, inner-race washers and hand kit print selection.
    for name in data.keys() & fitted.keys():
        fitted[name] = (fitted[name][0], *data[name][1:])
    return fitted


def build(angle=0, *, x=0, lift=4, rear=REAR, keys=True, tool=False, gap=r.GAP):
    if not 0 <= angle <= OPEN:
        raise ValueError("outside mechanical stops")
    if (angle or keys or tool) and (x != 0 or lift != 4):
        raise ValueError("Raise the pen and park centrally before loading")
    if tool and (not keys or rear != REAR):
        raise ValueError("Show tool only at the aligned sheet")
    parts = install(hand.build(x, lift, rear, keys), angle, gap)
    if tool:
        parts["pusher"] = (pusher(), "sun", "flat")
    return parts
