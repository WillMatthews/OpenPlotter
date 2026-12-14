"""Compare the guide opening, registration keys and two driven contacts."""

import argparse
import csv
import json
from dataclasses import replace
from itertools import product
from math import atan, cos, isfinite
from pathlib import Path

import numpy as np
import rig
from centre import model as guide
from openplotter.job import HEIGHT, WIDTH, Layer, program
from openplotter.virtual import run
from square import stop

from sim import mechanics as m
from sim.sheet_fit.model import Load, margins

HERE = Path(__file__).resolve().parent
BASE = Load()


def profiles(dt=0.01):
    if (rig.TRACK * 2, rig.GRIT_OD, stop.FACE, stop.X) != (
        m.TRACK,
        m.GRIT,
        BASE.left,
        120,
    ):
        raise ValueError("Update model for new CAD datums")
    border = Layer(
        1, "#162f39", [[(0, 0), (WIDTH, 0), (WIDTH, HEIGHT), (0, HEIGHT), (0, 0)]]
    )
    samples = m.sample(run(program(border)[0]).moves, dt)
    return {
        name: m.pose(samples[1], samples[2], m.CASES[name])
        for name in ("reference", "trial", "mismatch")
    }


def screen(poses, minimum, maximum, extra=0):
    if (
        not all(map(isfinite, (minimum, maximum, extra)))
        or not 295 <= minimum <= maximum <= 299
        or extra < 0
    ):
        raise ValueError(
            "need 295 <= minimum <= maximum <= 299 and nonnegative extra offset"
        )
    size = guide.choice(maximum)
    opening = size + guide.PLAY
    shift = (opening - minimum) / 2 + extra
    # Shift and yaw are independent stress inputs after all tools are removed.
    # Minimum over both signs of lateral shift is exact for each rigid pose.
    cases = []
    for name, sgn, skew in product(poses, (-1, 1), (-0.16, 0, 0.16)):
        load = replace(
            BASE,
            width=minimum,
            offset=sgn * shift,
            left=198 - skew / 2,
            right=198 + skew / 2,
        )
        margins_at = margins(poses[name], load)
        for key in ("left_side", "right_side"):
            i = int(np.argmin(margins_at[key]))
            cases.append(
                (
                    float(margins_at[key][i]),
                    name,
                    sgn * shift,
                    skew,
                    key,
                    float(poses[name][-1][i]),
                )
            )
    margin, name, offset, skew, key, feed = min(cases)
    return {
        "minimum": minimum,
        "maximum": maximum,
        "guide": size,
        "opening": round(opening, 3),
        "offset": round(offset, 4),
        "rear_difference": skew,
        "case": name,
        "edge": key,
        "feed": round(feed, 3),
        "margin": round(margin, 5),
        "clear": margin > 0,
    }


def constraints(poses):
    """At zero offset find the swept half-width needed in each yaw case.

    Trying both offset signs adds |offset| cos(phi) to each support
    distance. The time of its maximum therefore stays unchanged.
    """
    cases = []
    for name, pose in poses.items():
        for skew in (-0.16, 0, 0.16):
            load = replace(BASE, left=BASE.left - skew / 2, right=BASE.right + skew / 2)
            vals = margins(pose, load)
            extent = load.width / 2 - min(
                float(vals[k].min()) for k in ("left_side", "right_side")
            )
            cases.append([name, skew, extent, cos(atan(skew / (2 * stop.X)))])
    return cases


def calculator(poses):
    template = (HERE / "template.html").read_text()
    return template.replace(
        "__DATA__",
        json.dumps(
            {"cases": constraints(poses), "play": guide.PLAY, "sizes": guide.WIDTHS}
        ),
    )


def figure(rows):
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="500" viewBox="0 0 1080 500" role="img"><title>Smallest clearance between a driven tread and the side edge of landscape A4</title><rect width="1080" height="500" rx="20" fill="#f6f5f0"/><g font-family="DejaVu Sans,sans-serif" fill="#183941">'
    ]

    def label(x, y, t, sz=16, bold=False, col="#183941"):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{sz}" fill="{col}" font-weight="{700 if bold else 400}">{t}</text>'
        )

    label(42, 45, "Will the full grit face stay on the sheet?", 28, True)
    label(
        42,
        77,
        "Smallest simulated side margin over one full border, in mm. Negative means part of a tread is exposed.",
        17,
    )
    for x, text in [
        (42, "Stock width"),
        (235, "Guide"),
        (360, "Exposed"),
        (655, "Covered"),
        (912, "Margin"),
    ]:
        label(x, 121, text, 16, True)
    zero = 532
    for i, row in enumerate(rows):
        y = 155 + 43 * i
        lo, hi = row["minimum"], row["maximum"]
        label(42, y, f"{lo:.1f}" if lo == hi else f"{lo:.1f} – {hi:.1f}")
        label(235, y, f"{row['guide']:.1f}")
        v = row["margin"]
        col = "#08786d" if v > 0 else "#bc481b"
        w = 310 * v
        out.append(
            f'<rect x="{zero + min(w, 0)}" y="{y - 15}" width="{abs(w)}" height="17" rx="3" fill="{col}"/>'
        )
        label(912, y, f"{v:+.3f}", 17, True, col)
    out.append(f'<path d="M {zero} 128 V 431" stroke="#183941" stroke-width="2"/>')
    label(
        42,
        470,
        "Nominal opening, no jaw motion. Compare the narrowest page with the guide selected for the widest.",
        16,
    )
    return "\n".join(out + ["</g></svg>\n"])


def sweep(poses):
    return [
        screen(poses, a, b)
        for a, b in [
            (295, 295),
            (295, 295.5),
            (295.1, 295.1),
            (295.5, 295.5),
            (296, 296),
            (296, 297),
            (297, 297),
        ]
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", nargs=2, type=float, metavar=("MIN", "MAX"))
    parser.add_argument("--extra", type=float, default=0)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    poses = profiles()
    if args.stock:
        print(screen(poses, *args.stock, args.extra))
    elif args.extra:
        parser.error("--extra needs --stock")
    else:
        rows = sweep(poses)
        for row in rows:
            print(row)
        if args.write:
            (HERE / "guide.svg").write_text(figure(rows))
            (HERE / "fit.html").write_text(calculator(poses))
            with (HERE / "guide.csv").open("w") as f:
                w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
                w.writeheader()
                w.writerows(rows)
