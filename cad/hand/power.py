"""Right side servo supply and small-signal routing envelopes for the DLC32 build."""

from pen_wire import wire as w
from rig import block

BORE = (193, -29)
TAIL = [(38, -29, 102), (*BORE, 102), (*BORE, 52)]
# Control and supply branch ends in the low loom reservation. Keep the
# right end of the timber support open so the service pull misses it.
FEED = [
    (193, -33.75, 19),
    (193, -33.75, 9.5),
    (136, -33.75, 9.5),
    (136, 12, 9.5),
    (98, 12, 9.5),
]


def tab():
    # Front faces -Y. The wall grows straight up with the outside face down.
    tab = w.box(180, 204, -25.5, -23.5, 13, 58)
    for x in (182.5, 201.5):
        for z in (23, 48):
            tab = tab.cut(block(x, -24.5, z, 1.8, 4, 3))
    return tab


def panel(side):
    return side.union(tab())


def mount(items):
    part, c, b = items["sideR"]
    items["sideR"] = panel(part), c, b
    part, c, b = items["riser_-30"]
    part = part.cut(w.box(128, 149, -36, -22, -1, 18))
    items["riser_-30"] = part, c, b
    # 33 x 16 x 5.7 board, held against a separate insulating backer.
    items["insulator"] = (w.box(184, 200, -27.5, -25.5, 19, 52), "ink", None)
    items["regulator"] = (w.box(184, 200, -33.2, -27.5, 19, 52), "mint", None)
    items["feed_branch"] = (w.wire(FEED, 6, 3.8), "sun", None)


def leads():
    return {
        "stock": 200,
        "moving": w.spine(w.PIG, 7).Length() + 17,
        "flex": w.d.length(0),
        "return": w.spine(TAIL, 6).Length() + 18,
    }
