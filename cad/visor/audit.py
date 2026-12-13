"""Test the complete open-top hand machine at registration and during service."""

from electrics import ensure_clear
from hand import audit
from hand import model as hand
from pen_wire.wire import box
from rig import check
from sweep import prove
from visor.model import fit, pieces


def run():
    parts = fit(hand.build(rear=198, keys=True))
    check(parts)
    print("assembled", len(parts), flush=True)
    for n in ("lipR", "sideR", "fixed_return", "sillR", "frontR", "regulator"):
        print(n, parts["socketR"][0].val().distance(parts[n][0].val()), flush=True)
    # The moving strip, caps and upright never reach forward beyond Y-36.
    # The screen sockets also have to clear the plug and tails through X.
    moving = {
        k: v for k, v in parts.items() if k.startswith("moving_") or k == "ribbon"
    }
    for name, (p, *_) in moving.items():
        b = p.val().BoundingBox()
        if b.ymin < -36.0001:
            raise ValueError("projection", name, b.ymin)
        if name != "ribbon" and (b.xmax + 130 > 192 or b.xmin - 133 < -192):
            raise ValueError("side overlap", name)
    intervals = 0
    for name, (p, *_) in moving.items():
        if name == "ribbon":
            continue
        q = p.val()
        for k, (v, *_) in pieces().items():
            intervals += prove(
                lambda x, q=q: q.translate((x, 0, 0)),
                v.val(),
                1,
                -133,
                130,
                name + "/" + k,
            )
    print(intervals, "translation checks", flush=True)
    # Bound only the working strip in the forward Y plane, then test each
    # rigid part above separately. The arm seats share some X with the loom.
    envelope = box(-170, 170, -32.1, -25.9, 100.9, 179)
    ensure_clear({"sweep": (envelope,)}, pieces())
    audit.service(parts)
    print("service and moving envelopes clear", flush=True)


if __name__ == "__main__":
    run()
