"""Pocket bench screen. Distances mm, masses g, forces mN. No GPIO."""

import csv
import math
import sys
from pathlib import Path

G = 9.80665  # mN per gram
A4 = 0.210 * 0.297
HERE = Path(__file__).resolve().parent


def finite(*values):
    if any(not math.isfinite(v) or v < 0 for v in values):
        raise ValueError("need finite nonnegative inputs")


def runner(mass_g, cg_mm, stroke_mm=4, span_mm=100):
    """Vertical reaction at the inboard wheel, centre moving outwards."""
    finite(mass_g, cg_mm, stroke_mm, span_mm)
    if not (mass_g and 0 < cg_mm < cg_mm + stroke_mm < span_mm):
        raise ValueError("centre of gravity must stay between supports")
    return tuple(mass_g * G * (1 - d / span_mm) for d in (cg_mm + stroke_mm, cg_mm))


def assess(
    closed_g,
    open_g,
    runner_g,
    error_g,
    drag_mn,
    share,
    *,
    gsm=80,
    acceleration=200,
    angle_deg=1,
    reserve_mn=10,
):
    """Min closed, max open, max loaded rolling pull. Inputs in equivalent grams."""
    finite(
        closed_g,
        open_g,
        runner_g,
        error_g,
        drag_mn,
        share,
        gsm,
        acceleration,
        angle_deg,
        reserve_mn,
    )
    if not (
        0.5 <= share <= 1
        and 0 < runner_g
        and 0 < error_g
        and 0 < gsm
        and 0 <= angle_deg <= 1
    ):
        raise ValueError(
            "check rolling pull, split, calibration, stock and pull alignment"
        )
    closed = max(0, closed_g - error_g) * G * math.cos(math.radians(angle_deg))
    opened = (open_g + error_g) * G
    rolling = (runner_g + error_g) * G
    contact = closed - opened
    net = contact - 2 * rolling
    demand = (drag_mn + gsm * A4 * acceleration / 1000) * share
    margin = net - demand
    result = (
        "no contrast"
        if contact <= 0
        else "reject"
        if margin <= reserve_mn
        else "candidate"
    )
    return contact, rolling, net, demand, margin, result


def report(path):
    groups = {}
    with Path(path).open(newline="") as f:
        for row in csv.DictReader(f):
            case, side = row["case"].strip(), row["side"].strip()
            if not case or side not in ("L", "R"):
                raise ValueError("case and side L/R required")
            readings = [
                float(row[n])
                for n in (
                    "closed_g",
                    "open_g",
                    "runner_g",
                    "error_g",
                    "drag_mn",
                    "share",
                )
            ]
            assess(*readings)  # Reject invalid observations before pooling.
            groups.setdefault(case, {}).setdefault(side, []).append(readings)
    if not groups:
        raise ValueError("no measurements")
    print("case / side         contrast  roller     net    need  margin    mN")
    for case, sides in groups.items():
        if set(sides) != {"L", "R"}:
            raise ValueError(f"{case} needs both edges")
        outcomes = []
        for side in ("L", "R"):
            # Each edge must work across all sampled phases and closures.
            # The worst rolling loss can coincide with the weakest tread.
            closed, opened, roller, error, drag, share = zip(*sides[side])
            r = assess(
                min(closed), max(opened), max(roller), max(error), max(drag), max(share)
            )
            print(
                f"{case:15} {side}  "
                + "".join(f"{v:8.1f}" for v in r[:5])
                + "   "
                + r[5]
            )
            outcomes.append(r[5])
        print(
            "  "
            + ("both candidate" if set(outcomes) == {"candidate"} else "reject pair")
        )


if __name__ == "__main__":
    report(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "examples.csv")
