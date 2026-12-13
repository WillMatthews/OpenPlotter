"""Mechanical checks for both controllers. No STL or STEP regeneration required."""

import csv
from math import isclose
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import rig
import sweep
from model import HERE, OD, block, build, cq, e, manual


def service(items):
    # Remove the front subassembly, release the plug, then remove the sled.
    # The riser and apron can leave without disturbing the electronics.
    fixed = {
        n: v
        for n, v in items.items()
        if not n.startswith(("apron", "throat", "riser_screw", "base_screw"))
        and n != "riser_-30"
    }
    e.ensure_clear(
        {
            "front_timber": (block(0, -43, 26.05, 296, 40, 52.1),),
            "lower_panel": (block(0, -57, 26, 408, 42, 52),),
        },
        fixed,
    )
    # During disconnection the plug at the front is pulled straight forward.
    e.ensure_clear(
        {"usb_pull": (block(-90.8, 6.14, 22.84, 11, 32, 6),)},
        {k: v for k, v in fixed.items() if k not in ("usb", "usb_plug")},
    )
    # Front pull, two rectangular swept envelopes, 190 mm travel.
    fixed = {
        k: v
        for k, v in fixed.items()
        if not k.startswith(("body_", "board_screw", "usb", "buck", "J"))
        and k != "sled"
    }
    front = block(-68, -47.5, 18, 116, 287, 36)
    tail = block(-76.5, -22, 10, 95, 336, 20)
    for n, (p, *_) in items.items():
        if (
            n.startswith(("J", "buck", "body_", "board_screw"))
            and n != "J1_supply"
            or n == "sled"
        ):
            b = p.val().BoundingBox()
            if b.ymax > 96.00001:
                # Verify only the part aft of the front envelope.
                b = p.intersect(block(-65, 146, 25, 200, 100, 60)).val().BoundingBox()
                assert (
                    b.xmin >= -124.00001
                    and b.xmax <= -28.99999
                    and b.zmax <= 20.00001
                    and b.ymax <= 146.00001
                ), n
            whole = p.val().BoundingBox()
            assert (
                whole.xmin >= -126.00001
                and whole.xmax <= -9.99999
                and whole.zmax <= 36.00001
                and whole.ymin >= -1.00001
                and whole.zmin >= -0.00001
            ), n
    e.ensure_clear(
        {"front_sweep": (front,), "tail_sweep": (tail,)},
        fixed | {"supply": items["J1_supply"]},
    )
    e.expect_gap(front, items["shaft"][0], 6, "sled to shaft")
    e.expect_gap(tail, items["riser_112"][0], 0.99, "sled tail to middle riser")
    e.expect_gap(items["usb"][0], items["dc_supply"][0], 4, "USB to supply")
    assert 146 - 190 < -40
    for k in ("J3", "J4", "J5", "J6", "J7"):
        e.expect_gap(items[k][0], items["deck"][0], 16, "plug reserve " + k)
    print("Service bounds clear")


def travel():
    # The controller change is wholly below the shaft. Test arms open only at centre.
    m = build(pcb=False)
    moving = set(manual.build()) - set(manual.frame())
    obstacles = {k: v for k, v in m.items() if k not in moving}
    sweep.carriage_sweep(sweep.solids(obstacles), sweep.installed()[1])
    for a in (-1, -3, -5, -8):
        arm = build(angle=a, pcb=False)
        changed = {
            k: v
            for k, v in arm.items()
            if k.startswith(("axle", "top", "spring"))
            or k.endswith(("_arm", "_624_0", "_624_1", "_sleeve", "_spacer"))
        }
        e.ensure_clear(changed, {k: v for k, v in m.items() if k not in changed})
        rig.check(changed)
        print("arm", a)
    for x, lift, rear in ((-132, 0, 3), (-132, 4, 198), (130, 0, 198), (130, 4, 3)):
        trial = build(x, lift, rear, pcb=False)
        e.ensure_clear({k: v for k, v in trial.items() if k in moving}, obstacles)
        print(x, lift, rear)
    for side in ("left", "right"):
        pinch = m[side + "_sleeve"][0].val()
        assert isclose(pinch.BoundingBox().zmin, rig.NIP + rig.PAPER, abs_tol=1e-5)
        assert isclose(OD**2, 250)
        e.expect_gap(
            m["guide"][0], m["side" + side[0].upper()][0], 4, "rail end " + side
        )
        e.expect_gap(
            m[side + "_shelf"][0],
            m["side" + side[0].upper()][0],
            1.25,
            "shelf edge " + side,
        )
    for sign in (-1, 1):
        for d in (162.5, 187.5):
            e.expect_gap(
                m["rail_screw" + str(sign * d)][0],
                m["stand_head_" + str(sign)][0],
                1.5,
                "M3 to M5",
            )
    e.expect_gap(m["20T"][0], m["right_cheek"][0], 3, "Y pulley web")
    print("MKS and common motion checks passed")


def holes():
    with TemporaryDirectory() as tmp, ZipFile(HERE / "lean.zip") as z:
        base = cq.importers.importStep(z.extract("base.step", tmp))
    rings = {
        tuple(round(t, 4) for t in (p.x + 200, p.y + 40, p.z, edge.radius() * 2))
        for edge in base.edges().vals()
        if edge.geomType() == "CIRCLE"
        for p in [edge.arcCenter()]
    }
    with (HERE / "holes.csv").open() as f:
        for name, _, x, y, d, o, how in list(csv.reader(f))[1:]:
            assert (float(x), float(y), 0, float(d)) in rings, name
            if name.startswith("F"):
                assert (float(x), float(y), -9, 2.5) in rings
    assert {r for r in rings if r[2] == -9} == {
        (92.5, 220, -9, 2.5),
        (23.5, 178, -9, 2.5),
    }
    print("Base bores confirmed")


if __name__ == "__main__":
    travel()
    service(build())
    holes()
