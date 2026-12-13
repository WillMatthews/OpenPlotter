"""Verify the passive detector against the custom shelf and service path."""

from runpy import run_path

import hardware as h
from hardware import cam, law, old


def inspect(added, obs):
    if "linkL" in obs:
        obs = obs | {"linkL": h.drilled(h.cq.Workplane(obj=obs["linkL"])).val()}
    errors = old.compare(added, obs, True)
    for k, p in added.items():
        if not p.val().isValid() or len(p.solids().vals()) != 1:
            errors.append(k)
    if errors:
        raise ValueError(errors)


def shelf():
    fascia = run_path(str(h.ROOT / "electronics/fascia/fit.py"))
    model = fascia["model"]
    items = model.shelf.build(**model.integration.POSES["draw"])
    obs = fascia["overlay"](model.build(items))
    return obs


def installed(obs=None):
    if obs is None:
        obs = shelf()
    fascia = run_path(str(h.ROOT / "electronics/fascia/fit.py"))
    cables = fascia["loom"]()[0] | fascia["anchors"](94)
    obs.update({"fascia_" + k: v.val() for k, v in cables.items()})
    stands = old.actuators.assembly(0, old.relay_lift.turn_for(old.LIFT_R), 180)
    obs.update({"trial_" + n: p[0].val() for n, p in stands.items()})
    obs.update({"det_" + n: p.val() for n, p in h.original(5).items()})
    obs.update(
        {
            k: p[0].val()
            for k, p in h.raised().items()
            if k.startswith(
                ("link", "exit_slide", "exit_cam", "set", "dial", "exit_knob")
            )
        }
    )
    added = h.parts()
    print(len(obs), "installed obstacles", flush=True)
    inspect(added, obs)
    obs["linkL"] = h.drilled(h.cq.Workplane(obj=obs["linkL"])).val()
    bounds = {n: o.BoundingBox() for n, o in obs.items()}
    for k, p in added.items():
        s = p.val()
        b = s.BoundingBox()
        for n, o in obs.items():
            if old.sweep.separating_bound(b, bounds[n]) > 1.5:
                continue
            gap = s.distance(o)
            if gap < 1.5:
                print(k, n, round(gap, 3), flush=True)
    old.sweep.carriage_sweep(
        {n: p.val() for n, p in added.items()}, old.sweep.installed()[1]
    )
    print("Installed check passed", flush=True)


def service():
    # Access bores in the slides translate with the follower. Move the installed
    # upper parts to the exact mechanical service datum without rebuilding tray parts.
    obs = {
        k: v[0].val()
        for k, v in h.raised().items()
        if k in ("linkL", "linkR", "exit_slideL", "exit_slideR")
    }
    for side in ("R", "L"):
        key = "exit_slide" + side
        obs[key] = obs[key].translate((0, 0, law.rise(law.SERVICE) - law.LIFT))
    z = cam.Z
    for side in ("R", "L"):
        tool = cam.motion.y_hole(cam.X, cam.Y - 47, z, 80, 2)
        if side == "L":
            tool = tool.mirror("YZ")
        obs["driver" + side] = tool.val()
    added = h.parts(law.rise(law.SERVICE))
    inspect(added, obs)
    for k in ("driverL", "driverR"):
        print(
            k,
            "min gap from addition",
            min(o.val().distance(obs[k]) for o in added.values()),
        )
        for n in ("link", "exit_slide"):
            gap = obs[k].distance(obs[n + k[-1]])
            print(k, n, gap, flush=True)
            if gap < 1.09:
                raise ValueError((k, n, "access blocked"))


def travel():
    a = h.raised()
    # Both cams and their screws fit their swept cylinders. Check all angles.
    cylinders = {
        side: old.round_x(sign * cam.X, cam.Y, cam.Z, 8, 2 * law.HIGH).val()
        for sign, side in ((1, "R"), (-1, "L"))
    }
    inspect(h.parts(0), cylinders)
    for ang in (0, 70, 110, 120, 130, 140):
        v = round(law.rise(ang), 6)
        obs = {
            name: wp.val().translate((0, 0, v - law.LIFT))
            for name, (wp, *_) in a.items()
            if name.startswith(
                (
                    "exit_slide",
                    "exit_sense_",
                    "exit_motor",
                    "exit_cradle",
                    "exit_insert",
                    "exit_collar",
                    "exit_shaft",
                    "exit_bush",
                    "exit_hub",
                    "exit_ring",
                )
            )
        }
        added = h.parts(v)
        inspect(added, obs)
        gap = added["tip"].val().distance(obs["exit_sense_carrier"])
        if abs(gap - max(0, h.tolerance()["down_gap"] - v)) > 1e-4:
            raise ValueError(("gap", ang, gap))
        print("sample", ang, v, gap, flush=True)
    # Free plunger contains all compressed positions. All AS5600 parts travel vertically.
    # Their relative Z path is parameterised by lift, independent of the cam law.
    count = 0
    for k, p in h.parts(0).items():
        guard = p.val()
        for n, (load, *_) in a.items():
            if not n.startswith(
                (
                    "exit_sense_",
                    "exit_slide",
                    "exit_shaft",
                    "exit_bush",
                    "exit_motor",
                    "exit_cradle",
                    "exit_insert",
                    "exit_ring",
                    "exit_hub",
                    "exit_collar",
                )
            ):
                continue
            if n == "exit_sense_carrier" and k == "tip":
                continue
            obj = load.val().translate((0, 0, -law.LIFT))
            if old.sweep.separating_bound(guard.BoundingBox(), obj.BoundingBox()) > 6:
                continue
            count += old.sweep.prove(
                lambda z, obj=obj: obj.translate((0, 0, z)),
                guard,
                1,
                0,
                5,
                k + " vs " + n,
            )
    print(count, "Lipschitz tests passed")


if __name__ == "__main__":
    h.export()
    service()
    travel()
    installed()
