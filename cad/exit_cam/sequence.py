"""Drive the actual offline coordinator with switch observations from the cam."""

from math import acos, degrees

from cad.exit_cam import law
from electronics.limits import check


def crossing(height):
    return law.START + degrees(acos((law.MID - law.TOUCH - height) / law.ECC)) / law.K


def trial(span, *, delay=65, weak_end=0, jam=0, stuck=False, series=False, short=False):
    samples = {}
    onset = crossing(0.25)
    drop = round(onset * span / law.STROKE) + delay

    def capture(rig):
        target, since = rig.actuators.get("exit", ("up", -span))
        fraction = min(1, (rig.now - since) / span)
        angle = (fraction if target == "up" else 1 - fraction) * law.STROKE
        if target == "up" and "lower_exit" not in samples:
            angle = law.STROKE
        motor = max(jam, law.rise(angle))
        # The far lobe loses phase on the first lowering. Initial home is real.
        remote_angle = max(0, angle - weak_end) if "lower_exit" in samples else angle
        remote = max(jam, law.rise(remote_angle))
        rig.frame["exit_up"] = motor >= law.LIFT - check.ALLOW and (
            not series or short or remote >= law.LIFT - check.ALLOW
        )
        rig.frame["exit_down"] = motor <= check.ALLOW and not stuck
        samples.setdefault(rig.unit.state, (rig.now, motor, remote, angle))

    run = check.simulate(inject=capture, drop=drop, durations={"exit": span})
    edges = {state: t for t, state in run.transitions}
    return {
        "complete": run.unit.completed,
        "hold": run.unit.fault,
        "drop": drop,
        "lower_ms": edges["release"] - edges["lower_exit"]
        if "release" in edges
        else None,
        "up_ms": next(
            (
                edges[t] - edges["raise_exit"]
                for t in ("fall", "land", "settle")
                if t in edges
            ),
            None,
        ),
        "feed_mm": samples.get("outfeed", (None, None))[1],
        "end_mm": samples.get("settle", (None, None, None))[2],
    }


if __name__ == "__main__":
    print(
        "down releases at",
        crossing(check.ALLOW),
        "up closes at",
        crossing(5 - check.ALLOW),
    )
    for span in (560, 1020, 1240, 1500):
        print(span, trial(span))
    for failure in (
        {"stuck": True},
        {"delay": -20},
        {"jam": 0.2},
        {"weak_end": 60},
        {"weak_end": 60, "series": True},
        {"weak_end": 60, "series": True, "short": True},
    ):
        print(failure, trial(1020, **failure))
