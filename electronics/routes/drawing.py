"""Orthographic encoder loom traces and selected-branch estimates."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from electronics.angle.sampling import wiring

COLOURS = ["#077572", "#cb5929", "#675094", "#2867a4"]
LENGTHS = [450, 400, 250, 550]
NAMES = ["Pickup", "Separator", "Transfer", "Exit"]


def draw(cables):
    out = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="836" viewBox="0 0 1100 836">
<title>Encoder harness, left side and rear cable paths</title>
<rect width="1100" height="836" fill="#f6f4ec"/>
<g font-family="DejaVu Sans,sans-serif" fill="#1f3943" font-size="15">
<text x="40" y="50" font-size="30" font-weight="bold">Roller feedback</text>
<text x="1060" y="48" text-anchor="end" letter-spacing="2">OPENPLOTTER   /   A1    •    ALL LENGTHS IN mm</text>
<path d="M40 74H1060" stroke="#abb7b7"/>
<text x="40" y="112" font-size="18" font-weight="bold">Plan   /   Left half</text>
<text x="404" y="112" text-anchor="end">Wall above</text>
<text x="463" y="112" font-size="18" font-weight="bold">From the left</text>
<text x="1050" y="112" text-anchor="end">Wall to the right</text>"""
    ]

    def rect(x, y, w, h, c):
        out.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>'
        )

    def label(x, y, txt, style=""):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" {style}>{txt}</text>')

    def plan(x, y, z=0):
        return 385 + 1.62 * x, 563 - 1.62 * y

    def side(x, y, z):
        return 595 + 1.72 * y, 407 - 1.72 * z

    wood, pcb, hardware = "#ebe1cb", "#bed6ce", "#b7c4c7"
    rect(*plan(-200, 210), 210 * 1.62, 250 * 1.62, wood)
    for y in (118, 204):
        rect(*plan(-148, y), 155 * 1.62, 12 * 1.62, "#d8c6a0")
    rect(*plan(-204, 210), 215 * 1.62, 4 * 1.62, hardware)
    rect(*plan(-38, 171), 50 * 1.62, 42 * 1.62, pcb)
    rect(*plan(-113, 90), 90 * 1.62, 70 * 1.62, pcb)
    rect(*plan(-202, 109), 42 * 1.62, 42 * 1.62, hardware)
    rect(*plan(-164.5, 166), 12 * 1.62, 42 * 1.62, hardware)
    label(*plan(-87, 52), "Motion")
    label(*plan(-31, 142), "Mux")
    label(*plan(-115, -65), "Front edge")
    rect(*side(0, -40, 0), 250 * 1.72, 12 * 1.72, wood)
    rect(*side(0, 206, 108), 4 * 1.72, 108 * 1.72, hardware)
    rect(*side(0, 67, 69), 42 * 1.72, 40 * 1.72, hardware)
    rect(*side(0, 129, 9.6), 42 * 1.72, 1.6 * 1.72, pcb)
    label(*side(0, 73, 47), "Motor")
    label(*side(0, -48, 104), "Front")
    for i, (name, (points, path)) in enumerate(cables.items()):
        colour = COLOURS[i]
        pts = [v.toTuple() for v in path.positions(j / 500 for j in range(501))]
        if abs(pts[0][0] - points[0][0]) > 0.01:
            raise ValueError("unexpected wire direction")
        for view in [plan, side]:
            coords = " ".join("{:.1f},{:.1f}".format(*view(*p)) for p in pts)
            for stroke, width in [("#f6f4ec", 7), (colour, 4)]:
                out.append(
                    f'<polyline fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" points="{coords}"/>'
                )
            for p in (pts[0], pts[-1]):
                u, v = view(*p)
                out.append(
                    f'<circle cx="{u:.1f}" cy="{v:.1f}" r="5.1" stroke="#fff" stroke-width="1" fill="{colour}"/>'
                )
        u, v = side(*pts[-1])
        label(
            u - 9,
            v - 11,
            NAMES[i],
            f'text-anchor="end" style="fill:{colour};font-weight:bold"',
        )
    label(463, 473, "Mux output", 'font-weight="bold"')
    for x, title in [
        (734, "Route"),
        (838, "Trial lead"),
        (943, "Rise¹"),
        (1046, "Rise²"),
    ]:
        label(x, 473, title, 'text-anchor="end" font-weight="bold"')
    for i, (points, path) in enumerate(cables.values()):
        y = 517 + 42 * i
        rect(463, y - 19, 5, 23, COLOURS[i])
        label(480, y, f"J{i + 2}   {NAMES[i]}")
        length = LENGTHS[i]
        if length < path.Length() + 16:
            raise ValueError("increase allowance")
        for x, txt in [(734, f"{path.Length():.1f}"), (838, length)]:
            label(x, y, txt, 'text-anchor="end"')
        for x, pf in [(943, 100), (1046, 55)]:
            ns = wiring(branch_m=length / 1000, pf_m=pf)["selected_high_1pct_ns"]
            label(
                x,
                y,
                f"{ns:.0f} ns",
                f'text-anchor="end" fill="{"#ab4420" if ns > 120 else "#077572"}"',
            )
    label(
        463,
        691,
        "¹ 100 pF/m     ² 55 pF/m     •     150 mm trunk included in rise time",
    )
    out.extend(
        [
            """<path d="M40 722H1060" stroke="#abb7b7"/>
<text x="40" y="757" font-size="16" font-weight="bold">Fit the two rear wires before installing the feeder. Keep the exit lead under the X motor.</text>
<text x="40" y="789">Paths show nominal centres between plug allowances. Measure bend radii, slack and actual rise times on the bench.</text>
</g></svg>"""
        ]
    )
    (HERE / "routes.svg").write_text("\n".join(out))
