"""Check the two released panels, retainer rotations and travel envelopes."""

from math import radians

import case
import pen_drive
import sweep
from electrics import ensure_clear
from glazing import model as g
from lean import model as lean
from manual import model as hand
from rig import block, check


def audit():
    g.export()
    fit = g.parts(storage=True)
    check(fit)
    working = g.parts()
    check(working)
    sweep.carriage_sweep(sweep.solids(working), sweep.installed()[1])
    # Uncut panel removal prism along its normal, including the seated pose.
    free = g.parts(storage=True, release=True)
    check(free)
    lift = {}
    for name, y, d in (("window", -51, 99), ("insert", -118.5, 28)):
        del free[name]
        lift[name] = (case.incline(block(0, y, g.TABLE + 21.5, 357, d, 43)),)
    ensure_clear(lift, free)
    # Test each button against its fastener and adjacent housing over a quarter turn.
    # Its underside rests flat on the lip. No material above the landing except
    # screws and tabs. The circular through bore is concentric with the screw.
    static = {k: v for k, v in fit.items() if not k.startswith(("pin", "turn", "lip"))}
    n = 0
    for i, y in enumerate(g.SCREWS):
        turn = g.toggle()
        for k, p in sweep.solids(static).items():
            n += sweep.prove(
                lambda a, turn=turn, y=y: case.incline(
                    turn.rotate((0, 0, 0), (0, 0, 1), a).translate((g.X, y, g.LAND))
                ).val(),
                p,
                radians(14),
                0,
                90,
                k,
            )
    # Left side is a mirror and the closest neighbouring axes are 37 apart.
    if min(abs(a - b) for a, b in zip(g.SCREWS, g.SCREWS[1:])) < 28:
        raise ValueError("adjacent turn radii")
    print(n, "right turn intervals", flush=True)
    for label, build in (
        ("350", hand.build),
        ("400", lambda **kw: lean.build(pcb=False, **kw)),
    ):
        for x in (-132, 130):
            data = build(x=x)
            for name in ("window", "lipL", "lipR"):
                del data[name]
            ensure_clear(working, data)
            for name in ("nib", "barrel", "adapter"):
                data.pop(name)
            ensure_clear(fit, data)
            ensure_clear(lift, data)
            print(label, x, "travel, storage and release clear", flush=True)
    for name, p in pen_drive.additions().items():
        for k, obs in sweep.solids(working).items():
            sweep.prove(
                lambda x, p=p: p.val().translate((x, 0, 0)),
                obs,
                1,
                -132,
                130,
                name + " vs " + k,
            )
    ensure_clear(sweep.pack(pen_drive.track()), working)
    print("FS90 rigid additions clear")


if __name__ == "__main__":
    audit()
