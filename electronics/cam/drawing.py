"""Generate the cam, contact, hole and setting diagrams from local coordinates."""

import math
from html import escape

from . import fit as f

BG = "#f5f4ee"
NAVY = "#173449"
TEXT = "#506576"
LIGHT = "#d6e8e5"
GREEN = "#077770"
RED = "#b04426"
GOLD = "#edaa34"
WHITE = "#ffffff"


def draw():
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 1010" width="1440" height="1010" role="img"><title>Two independent cam contacts</title><desc>Three side views show the keyed cam at rest, peak lift and release stop. A drill layout locates the mounting screw on the cheek. The switch should open again before the cam returns to 26 degrees.</desc><g font-family="DejaVu Sans,Arial,sans-serif">'
    ]

    def text(x, y, s, size=17, color=NAVY, b=400, anchor="start"):
        out.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{b}" text-anchor="{anchor}">{escape(s)}</text>'
        )

    def rect(x, y, w, h, c, r=0):
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
        )

    def circle(pt, r, c):
        out.append(f'<circle cx="{pt[0]}" cy="{pt[1]}" r="{r}" fill="{c}"/>')

    def path(pts, c, w=2, dash="none"):
        pp = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        out.append(
            f'<polyline points="{pp}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}" stroke-linecap="round"/>'
        )

    def polygon(pts, c):
        pp = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        out.append(f'<polygon points="{pp}" fill="{c}"/>')

    rect(0, 0, 1440, 1010, BG)
    text(40, 44, "OPENPLOTTER    /    POCKET   •   J11", 17, GREEN, 700)
    text(
        1400,
        44,
        "GRIT CAM    /    RIGHT SIDE    /    DIMENSIONS IN mm",
        17,
        GREEN,
        700,
        "end",
    )
    text(40, 99, "Read the angle at each cam", 40, NAVY, 700)
    text(
        40,
        136,
        "The gold cam lifts the arm at its round end. Its straight edge presses the switch only after peak lift.",
        20,
        TEXT,
    )
    for i, (angle, label, cap) in enumerate(
        [
            (0, "0°    Rest", "Arm down"),
            (24.55, "24.55°    Peak", "Arm up, cam still unconfirmed"),
            (30, "30°    At the stop", "Check both sides separately"),
        ]
    ):
        x = 40 + i * 460
        rect(x, 161, 440, 427, WHITE, 17)
        text(x + 23, 204, label, 22, NAVY, 700)
        cx, cy, k = x + 226, 449, 8.5

        def point(y, z, cx=cx, cy=cy, k=k):
            return cx + k * (y - f.release.Y), cy - k * (z - f.release.Z)

        def local(u, v):
            return point(*f.world(u, v))

        def segment(a, b, c, d, col):
            polygon([local(a, c), local(a, d), local(b, d), local(b, c)], col)

        p = point(*f.release.toe(angle))
        a = math.radians(f.release.HOME - angle)
        u = k * f.release.SHOE * math.cos(a)
        v = k * f.release.SHOE * math.sin(a)
        circle((cx, cy), k * 8, GOLD)
        polygon(
            [
                (cx - u, cy + v),
                (p[0] - u, p[1] + v),
                (p[0] + u, p[1] - v),
                (cx + u, cy - v),
            ],
            GOLD,
        )
        circle(p, k * f.release.SHOE, GOLD)
        circle(p, 3.5, NAVY)
        path([(cx, cy), p], NAVY, 1.5, "5 5")
        polygon(
            [
                (
                    cx + 49 * math.cos(math.radians(60 * j - angle)),
                    cy + 49 * math.sin(math.radians(60 * j - angle)),
                )
                for j in range(6)
            ],
            NAVY,
        )
        circle((cx, cy), 25, LIGHT)
        circle((cx, cy), 4, NAVY)
        for s in [
            (8.5, 24.3, 11.75, 13.35),
            (8.5, 11, 6.6, 11.75),
            (19.1, 24.3, 6.6, 11.75),
        ]:
            segment(*s, GREEN)
        segment(13, 14, f.V - f.height(angle), f.V, GOLD)
        segment(12.55, 14.45, 5.85, 7, NAVY)
        segment(11.95, 18.35, 6.85, f.V, NAVY)
        for t in (0.15, 3.40):
            segment(f.U + t - 0.38, f.U + t + 0.38, f.V, f.V + 2.7, GOLD)
        circle(local(f.HEAD_U, f.HEAD_V), 21, LIGHT)
        circle(local(f.HEAD_U, f.HEAD_V), 14, NAVY)
        circle(local(f.HEAD_U, f.HEAD_V), 5, WHITE)
        color = GREEN if angle == 30 else TEXT
        rect(x + 300, 460, 114, 36, color, 8)
        text(
            x + 357, 484, "CLOSED" if angle == 30 else "OPEN", 16, WHITE, 700, "middle"
        )
        text(x + 23, 558, cap, 18, TEXT)
    rect(40, 610, 565, 354, WHITE, 17)
    text(64, 655, "Pilot from the inside face", 23, NAVY, 700)
    hx, hz = f.world(f.HEAD_U, f.HEAD_V)
    ax, ay = 145, 715
    k = 9
    px = ax + k * (23 + hx)
    py = ay + k * (74 - hz)
    rect(ax, ay, 343, 204, LIGHT)
    path([(ax, 919), (ax, ay), (455, ay)], GREEN, 4)
    circle((px, py), 7.2, NAVY)
    circle((px, py), 2.5, WHITE)
    path([(ax, py), (px, py), (px, ay)], TEXT, 1.8, "5 4")
    for y in (ay, py):
        path([(104, y), (138, y)], TEXT)
    path([(121, ay), (121, py)], TEXT)
    for x in (ax, px):
        path([(x, 680), (x, 708)], TEXT)
    path([(ax, 695), (px, 695)], TEXT)
    rect(163, 683, 64, 23, WHITE)
    text(196, 701, "11.337", 16, NAVY, 700, "middle")
    rect(76, 749, 62, 23, WHITE)
    text(103, 767, "9.917", 16, NAVY, 700, "middle")
    path([(px + 10, py), (px + 49, py)], NAVY)
    text(px + 61, py + 6, "Ø1.6 × 6.2 deep", 17, NAVY, 700)
    text(164, 747, "Top", 16, GREEN, 700)
    text(164, 893, "Front edge at left", 17, GREEN, 700)
    rect(625, 610, 775, 354, NAVY, 17)
    text(651, 655, "Measure both transitions", 23, WHITE, 700)
    text(651, 693, "Bench acceptance windows   /   local cam angle", 17, LIGHT)
    scale = lambda a: 815 + (a - 24) * 88
    for a in range(24, 31):
        x = scale(a)
        path([(x, 737), (x, 861)], TEXT, 1.3)
        text(x, 727, f"{a}°", 16, LIGHT, 400, "middle")
    x = scale(24.55)
    path([(x, 737), (x, 861)], GOLD, 2, "4 5")
    for label, lo, hi, y, col in [
        ("Opening →", 28.1, 28.9, 750, GOLD),
        ("Returning ←", 26.5, 28.9, 817, LIGHT),
    ]:
        text(651, y + 23, label, 17, WHITE, 700)
        rect(scale(lo), y, scale(hi) - scale(lo), 30, col, 5)
        text(scale(lo) - 12, y + 21, f"{lo:.1f}–{hi:.1f}°", 16, WHITE, 700, "end")
    text(651, 900, "The contact must be open by 26° on return.", 18, WHITE, 700)
    text(
        651, 932, "Keep checking actual wheel clearance and positive stops.", 17, LIGHT
    )
    out.append("</g></svg>")
    (f.HERE / "contacts.svg").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    draw()
