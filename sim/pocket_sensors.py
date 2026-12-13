"""Offline fabric receiver experiment. No hardware access or authority to advance."""

import itertools
from math import isfinite, sqrt
from pathlib import Path

from firmware.transport_control import DEBOUNCE, MAX_GAP

PAGE = 297 * 210 * 80 / 1e6
Z = -166
FLOOR = -390
SEAM = -106
STACK = -172
WIDTH = 297
LENGTH = 210
WINDOW = 8
PULSE = 20


def sightline(z=Z):
    """Y of rear and front lining before billow, fasteners and patch thickness."""
    u = (SEAM - z) / (SEAM - FLOOR)
    if not 0 <= u <= 1:
        raise ValueError("outside sewn walls")
    return -51 - 20 * u, -202 + 102 * u


def tilted(rise=20):
    """A rigid A4 rectangle in the X-Z plane, centred by its bounding box."""
    if not 0 <= rise < WIDTH:
        raise ValueError("unsupported rise")
    s = rise / WIDTH
    c = sqrt(1 - s * s)
    left = -(WIDTH * c + LENGTH * s) / 2
    top = FLOOR + LENGTH * c
    return (
        (left, top),
        (left + WIDTH * c, top + rise),
        (-left, FLOOR + rise),
        (-left - WIDTH * c, FLOOR),
    )


def top_at(x, rise=20):
    (x0, z0), (x1, _z1), *_ = tilted(rise)
    if not x0 <= x <= x1:
        raise ValueError("outside top edge")
    return z0 + rise * (x - x0) / (x1 - x0)


def one_page(before, after):
    """Compare two windows of independently timestamped, calibrated masses in g."""
    if len(before) != WINDOW or len(after) != WINDOW:
        return False
    for samples in (before, after):
        if not all(isfinite(t) and isfinite(g) for t, g in samples):
            return False
        if any(not 9 <= b[0] - a[0] <= 18 for a, b in itertools.pairwise(samples)):
            return False
        grams = [g for _, g in samples]
        if max(grams) - min(grams) > 0.5:
            return False
    change = sum(b[1] - a[1] for a, b in zip(before, after)) / WINDOW
    return before[-1][0] < after[0][0] and abs(change - PAGE) <= 1


def event_times(rate=80, phase=0, quiet_ms=120, guard_ms=50):
    """Bound an idealised indication after confirmed beam clearance.

    quiet_ms includes the time for impact and mechanical settling. The guard
    is an additional trial allowance for analogue settling. Conversion phase
    is relative to the end of both waits. 10 Hz is a timing comparison only.
    """
    period = 1000 / rate
    if not 0 <= phase <= period:
        raise ValueError("sample phase")
    if min(quiet_ms, guard_ms) < 0:
        raise ValueError("negative delay")
    t = quiet_ms + guard_ms + phase + (WINDOW - 1) * period
    # Allow up to a scan to see data-ready, then generate and clear a pulse.
    # Every conversion can also be delayed by the time to read the last one.
    available = t + WINDOW * (MAX_GAP + 0.1)
    return available, available + PULSE + MAX_GAP + DEBOUNCE


def diagram():
    out = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 866" '
            'width="1280" height="866" font-family="DejaVu Sans, sans-serif">'
        ),
        "<title>Checking the hanging receiver with optical and weight measurements</title>",
        (
            "<desc>A side section locates the beam. A front section shows a tilted sheet "
            "that passes both sensor tests. An example timeline shows a separate check "
            "of both corners is still required.</desc>"
        ),
        '<rect width="1280" height="866" fill="#f2f5f3"/>',
    ]
    ink, muted, blue, orange, green = (
        "#153448",
        "#476274",
        "#4c728e",
        "#b4431c",
        "#007566",
    )

    def label(x, y, text, size=18, colour=ink, bold=False, anchor="start"):
        out.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{700 if bold else 400}" fill="{colour}">{text}</text>'
        )

    def line(pts, colour=ink, w=2, dash="", fill="none"):
        data = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        attr = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(
            f'<polyline points="{data}" stroke="{colour}" stroke-width="{w}" '
            f'stroke-linejoin="round" fill="{fill}"{attr}/>'
        )

    def dot(x, y, r=6, colour=orange):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{colour}"/>')

    label(34, 46, "How a drawing can fool two sensors", 33, bold=True)
    label(
        34,
        80,
        "The centre beam clears and the pocket gains 4.99 g. One corner can still be high.",
        21,
        muted,
    )
    for x, y, w, h in ((28, 108, 537, 493), (585, 108, 667, 493), (28, 620, 1224, 223)):
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="white"/>'
        )
    label(53, 147, "Side view   /   X = 0 mm", 23, bold=True)
    label(53, 178, "Mount both optical faces inside the lining.", 17, muted)

    def side(y, z):
        return 147 + 1.15 * (-y - 51), 219 - 1.15 * (z - SEAM)

    wall = [side(-51, SEAM), side(-71, FLOOR), side(-100, FLOOR), side(-202, SEAM)]
    line(wall, blue, 8, fill="#ebf1f4")
    for y in (-51, -202):
        dot(*side(y, -102), 8, ink)
    a, b = [side(y, Z) for y in sightline()]
    line([a, b], orange, 3, "7 4")
    for pt in (a, b):
        dot(*pt)
    label(225, 269, "125.2 mm", 17, orange, True, "middle")
    line([b, (334, 288), (350, 263)], orange)
    label(354, 262, "Beam at Z −166", 18, orange, True)
    line([side(-85, FLOOR), side(-85, -180)], green, 5)
    line([side(-85, -180), (326, 322), (348, 322)], green, 2)
    label(354, 322, "Seated top", 18, green, True)
    label(354, 346, "Z −180 nominal", 17, green)
    label(354, 372, "Z −172 limit", 17, green)
    line([wall[1], wall[2]], ink, 7)
    line([wall[2], (330, 546)], ink, 1.5)
    label(340, 553, "Floor at Z −390", 17, ink, True)
    label(53, 578, "Front to the right. Sensor dots enlarged.", 16, muted)
    label(610, 147, "Front view   /   one possible jam", 23, bold=True)
    label(610, 178, "The top right corner sits 20 mm above the other.", 17, muted)
    centre = 901

    def front(x, z):
        return centre + x * 1.51, 553 - (z - FLOOR) * 1.51

    line(
        [front(-159, -150), front(-159, FLOOR), front(159, FLOOR), front(159, -150)],
        blue,
        6,
    )
    corners = [front(x, z) for x, z in tilted()]
    line(corners + corners[:1], muted, 2, fill="#ecf3f6")
    line([front(-159, STACK), front(159, STACK)], green, 2, "6 4")
    line([front(0, -155), front(0, -213)], muted, 1, "4 5")
    dot(*front(0, Z), 3, orange)
    dot(*corners[1], 5, orange)
    line([corners[1], (1159, 191)], orange)
    label(1170, 195, "High", 16, orange, True)
    line([front(0, Z), (872, 209), (748, 209)], orange)
    label(683, 214, "Beam", 16, orange, True)
    label(centre, 326, "Centre clears by 4.0 mm", 21, bold=True, anchor="middle")
    label(centre, 362, "The whole sheet can still weigh", 18, muted, anchor="middle")
    label(centre, 388, "on the same pair of rods.", 18, muted, anchor="middle")
    label(centre, 468, "Inspect both ends of the top edge.", 20, orange, True, "middle")
    label(610, 581, "Green dashed line shows the highest permitted stack.", 16, green)
    label(53, 658, "Timing example   /   80 readings per second", 23, bold=True)
    label(
        53,
        688,
        "Time from confirmed beam clearance. Trial budgets require a bench check.",
        17,
        muted,
    )
    start, end = event_times(phase=12.5)
    for i, (left, right, text, colour) in enumerate(
        [
            (0, 120, "Impact and settling", blue),
            (120, 170, "Guard", muted),
            (170, start, "8 fresh readings", green),
            (start, end, "", orange),
            (end, 500, "Time left to the 500 ms limit", "#dbe6eb"),
        ]
    ):
        x = 56 + left * 2.32
        width = (right - left) * 2.32
        out.append(
            f'<rect x="{x}" width="{width}" y="712" height="47" fill="{colour}"/>'
        )
        label(x + width / 2, 742, text, 17, "white" if i < 4 else ink, True, "middle")
    for t in (0, 120, 170, end, 500):
        label(56 + t * 2.32, 783, f"{t:g}", 16, ink, True, "middle")
    label(
        56,
        821,
        "Orange includes the pulse and clearance check. A further 500 ms dwell follows.",
        17,
        orange,
    )
    return "\n".join(out + ["</svg>"]) + "\n"


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "docs" / "pocket-sensors.svg"
    target.write_text(diagram(), encoding="utf-8")
    print("Wall Y, centre and corner Z (mm)", sightline(), top_at(0), tilted()[1][1])
    print("80 Hz (ms)", event_times(phase=12.5))
    print("10 Hz comparison (ms)", event_times(10, 100, guard_ms=400))
