"""Check the union of every coupon position over a 4 mm stroke in the pocket."""

import sys
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad"))
import exit_lift
import pocket_lift
import tray
from rig import NIP, PAPER, block

limits = run_path(str(ROOT / "electronics/limits/fit.py"))
paper = run_path(str(ROOT / "electronics/paper/fit.py"))


def distance(a, b):
    if a.val().intersect(b.val()).Volume() > 1e-6:
        raise ValueError("overlapping volumes")
    return a.val().distance(b.val())


def bound(a, b):
    return max(
        0,
        a.xmin - b.xmax,
        b.xmin - a.xmax,
        a.ymin - b.ymax,
        b.ymin - a.ymax,
        a.zmin - b.zmax,
        b.zmin - a.zmax,
    )


def audit(lift):
    assert abs(NIP - 54.3) < 1e-6 and PAPER == 0.1 and tray.EXIT_Y == -61
    fixed = {
        k: p
        for k, (p, _, _) in pocket_lift.install(
            exit_lift.install(tray.tray(), lift)
        ).items()
    }
    fixed.update(
        {k: p for k, p in limits["build"](ex=lift).items() if k.startswith("exit_")}
    )
    fixed["detector"] = block(*paper["SITES"]["exit"])
    fixed["arm"] = paper["brackets"]()["exit_arm"][0]
    bounds = {name: p.val().BoundingBox() for name, p in fixed.items()}
    for x, side in [(-140, "L"), (140, "R")]:
        # Back edge at Y -52, stroke towards -Y. Z faces on idler tangent.
        checks = {"strip": block(x, -118, NIP + PAPER / 2, 14, 132, PAPER)}
        checks["support"] = block(x, -161, NIP - 8, 24, 16, 16)
        if lift == 5:
            checks.update(
                {
                    "runner": block(x, -124, NIP + 1, 14, 144, 2),
                    "ballast": block(x, -99, NIP + 32, 20, 24, 60),
                }
            )
        for label, probe in checks.items():
            gaps = {}
            box = probe.val().BoundingBox()
            best = float("inf")
            for lower, name in sorted((bound(box, b), n) for n, b in bounds.items()):
                if lower > best + 0.01:
                    break
                part = fixed[name]
                try:
                    gaps[name] = distance(probe, part)
                    if gaps[name] > 1e-5:
                        best = min(best, gaps[name])
                except ValueError as err:
                    raise ValueError((side, label, name)) from err
            if label in ("strip", "runner"):
                assert gaps.pop("idler" + side) < 1e-5
            if label == "strip" and lift == 0:
                for ring in range(3):
                    assert gaps.pop("exit_ring" + str(ring) + side) < 1e-5
            if label == "strip" and 0 < lift < 1:
                for ring in range(3):
                    assert abs(gaps["exit_ring" + str(ring) + side] - lift) < 1e-5
            closest = min(gaps, key=gaps.get)
            print(side, lift, label, closest, round(gaps[closest], 4), flush=True)
            assert gaps[closest] > 0.01


if __name__ == "__main__":
    onset = round(7.75 - limits["DEPRESSED"], 6)
    assert onset == 0.23
    for height in (0, onset, 5):
        audit(height)
