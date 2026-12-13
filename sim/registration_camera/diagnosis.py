"""Paper-plane line placement over the complete measured profiles."""

from math import ceil

import numpy as np

from .optics import CORNERS, NAMES


def draw(info, path, synthetic=False):
    pen = info["pen"]
    ink = "#15384a"
    muted = "#476270"
    cyan = "#147c77"
    amber = "#bb4919"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="708" viewBox="0 0 1280 708">',
        "<title>Frame position relative to the printed grid, including lateral offset and line bow</title>",
        '<rect width="1280" height="708" fill="#f6f5eb"/>',
        '<g font-family="DejaVu Sans,sans-serif">',
    ]

    def text(x, y, s, size=18, colour=ink, bold=False, end=False):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{"end" if end else "start"}" fill="{colour}">{s}</text>'
        )

    def rule(x, y, u, v, col):
        svg.append(
            f'<path d="M{x} {y}L{u} {v}" stroke="{col}" stroke-width="1.4" fill="none"/>'
        )

    text(40, 54, "Where the pen landed", 34, ink, True)
    text(
        1240,
        51,
        "SYNTHETIC SAMPLE" if synthetic else "UNVERIFIED   /   PAPER GRID",
        17,
        amber,
        True,
        True,
    )
    text(
        42,
        91,
        "Offset from nominal in mm. Read the traces from left to right across the paper or from top to bottom.",
        19,
        muted,
    )
    svg.append('<rect x="36" y="122" width="371" height="542" fill="#fff" rx="16"/>')
    text(65, 168, "Measured spans", 23, ink, True)
    for i, (name, pos) in enumerate(
        [
            ("DC", "Top"),
            ("AB", "Bottom"),
            ("AD", "Left"),
            ("BC", "Right"),
            ("AC", "Diagonal"),
            ("BD", "Diagonal"),
        ]
    ):
        y = 219 + i * 44
        text(65, y, name, 19, cyan, True)
        text(123, y, pos, 18, muted)
        text(378, y, f"{pen['length_mm'][name]:.3f}", 21, ink, True, True)
    rule(65, 465, 378, 465, "#cbd9d8")
    text(65, 501, "Diagonal difference", 18)
    text(378, 501, f"{pen['diagonal_difference_mm']:.3f}", 21, amber, True, True)
    text(65, 554, "Grid check RMS", 18)
    text(378, 554, f"{info['check_rms_mm']:.4f}", 21, ink, True, True)
    text(65, 605, "Grid errors alone cannot bound", 17, muted)
    text(65, 629, "the uncertainty of the pen lines.", 17, muted)
    rows = []
    for key, name in [
        ("CD", "Top   D → C"),
        ("AB", "Bottom   A → B"),
        ("DA", "Left   D → A"),
        ("BC", "Right   C → B"),
    ]:
        axis = int(key in ("DA", "BC"))
        line = pen["lines"][key]
        profile = np.array(line["profiles_mm"])
        nominal = CORNERS[NAMES.index(key[0]), 1 - axis]
        rows.append((name, profile[:, 1 - axis] - nominal, axis, line["max_bow_mm"]))
    lim = max(0.10, ceil(10 * max(np.max(abs(a)) for _, a, _, _ in rows)) / 10)
    for i, (label, values, axis, bow) in enumerate(rows):
        top = 122 + 139 * i
        mid = top + 63
        svg.append(
            f'<rect x="432" y="{top}" width="812" height="125" rx="16" fill="#fff"/>'
        )
        colour = cyan if axis else amber
        text(453, top + 38, label, 18, ink, True)
        text(453, top + 69, "Right +" if axis else "Down +", 16, colour, True)
        text(453, top + 99, f"Bow ≤ {ceil(bow * 1000) / 1000:.3f}", 16, muted)
        for sign in (1, 0, -1):
            y = mid - 41 * sign
            rule(696, y, 1214, y, "#9db7bd" if not sign else "#dbe7e9")
            text(681, y + 5, f"{sign * lim:+.1f}" if sign else "0", 15, muted, end=True)
        xy = " ".join(
            f"{x:.2f},{y:.2f}"
            for x, y in zip(
                np.linspace(696, 1214, len(values)), mid - values * 41 / lim
            )
        )
        svg.append(
            f'<polyline stroke="{colour}" stroke-linejoin="round" stroke-width="2.6" fill="none" points="{xy}"/>'
        )
    svg.append("</g></svg>")
    path.write_text("\n".join(svg) + "\n", encoding="utf-8")
