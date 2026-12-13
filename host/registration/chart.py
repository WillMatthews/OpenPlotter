"""Render an offline interpretation sheet from the measured row data."""

from math import ceil

from sim.registration_camera.optics import GRID


def chart(info, path, *, example=False):
    ink = "#15334a"
    sub = "#445f6f"
    teal = "#007e78"
    orange = "#bc4a1d"
    pale = "#c6d6d6"
    width = 1280
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="744" viewBox="0 0 {width} 744">',
        "<title>Registration at each edge. Return minus outward placement by machine Y.</title>",
        '<rect width="1280" height="744" fill="#f3f4ef"/>',
        '<g font-family="DejaVu Sans, sans-serif">',
    ]

    def text(x, y, label, size=16, color=ink, anchor="start", bold=False):
        parts.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-weight="{700 if bold else 400}" font-size="{size}" text-anchor="{anchor}">{label}</text>'
        )

    def line(x, y, u, v, color=ink, weight=1):
        parts.append(
            f'<path d="M{x},{y} L{u},{v}" fill="none" stroke="{color}" stroke-width="{weight}"/>'
        )

    def dot(x, y, r, color):
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    text(36, 52, "What changed on the return?", 34, ink, bold=True)
    text(
        1243,
        48,
        "SYNTHETIC PHONE PHOTO" if example else "DIAGNOSTIC ONLY",
        16,
        orange,
        "end",
        True,
    )
    text(
        36,
        87,
        "The two outer strokes mark the first approach. The middle stroke records the return at the same Y.",
        19,
        sub,
    )
    parts.append(
        '<rect x="36" y="145" width="534.6" height="378" rx="2" fill="white" stroke="#c6d6d6"/>'
    )
    text(36, 130, "A4   /   Rear edge at top", 16, ink, bold=True)
    text(571, 130, "Mark positions", 15, sub, "end")
    for x, y in GRID:
        dot(303 + 1.8 * x, 334 + 1.8 * y, 2.65, ink)
    line(297, 170, 309, 170, teal, 3)
    for x in (94, 512):
        text(x, 280, "L" if x < 300 else "R", 17, ink, "middle", True)
    for r in info["rows"]:
        y = 334 + 1.8 * (102 - r["command_y"])
        for x in (94, 512):
            for k in (-1, 0, 1):
                u = x + k * 14.4
                line(u - 5.4, y, u + 5.4, y, teal if k else orange, 3)
    text(303, 271, "OUT", 17, teal, "middle", True)
    text(303, 401, "RETURN", 17, orange, "middle", True)
    for x, y, v, c in [(215, 402, 268, teal), (391, 268, 402, orange)]:
        line(x, y, x, v, c, 3)
        for k in (-1, 1):
            line(x, v, x + k * 7, v + (10 if v < y else -10), c, 3)
    text(303, 496, "FRONT", 14, sub, "middle", True)

    text(608, 130, "Return − outward   /   mm", 16, ink, bold=True)
    for x, label, color in [
        (920, "Left", teal),
        (1017, "Right", orange),
        (1124, "Mean", ink),
        (1237, "R − L", ink),
    ]:
        text(x, 130, label, 16, color, "end", True)
    text(650, 162, "Y", 14, sub, "end")
    bound = info["conditional_allowance_mm"]
    half = bound["change_common_or_span"] if bound else 0
    limit = max(0.1, ceil(10 * (info["max_abs_change_mm"] + half)) / 10)
    scale = 76 / limit
    for x, label in [(676, f"−{limit:g}"), (752, "0"), (828, f"+{limit:g}")]:
        line(x, 171, x, 523, sub if x == 752 else pale)
        text(x, 162, label, 13, sub, "middle")
    for j, row in enumerate(reversed(info["rows"])):
        y = 181 + 54 * j
        line(606, y + 25, 1240, y + 25, pale)
        text(650, y + 6, f"{row['command_y']:.1f}", 15, sub, "end")
        for key, x, color in [
            ("left_change", 920, teal),
            ("right_change", 1017, orange),
            ("common", 1124, ink),
            ("differential", 1237, ink),
        ]:
            text(x, y + 6, f"{row[key]:+.3f}", 16, color, "end", True)
        for k, key, c in [(-1, "left_change", teal), (1, "right_change", orange)]:
            u = 752 + scale * row[key]
            v = y + k * 6
            line(752, v, u, v, c, 3)
            if bound:
                line(u - scale * half, v, u + scale * half, v, c, 1)
                for a in (-1, 1):
                    line(u + a * scale * half, v - 4, u + a * scale * half, v + 4, c)
            dot(u, v, 4, c)
    text(36, 565, "Read one group   /   offset exaggerated", 17, ink, bold=True)
    for x, y, label in [(110, 630, "Out 1"), (300, 600, "Return"), (490, 630, "Out 2")]:
        c = orange if x == 300 else teal
        line(x - 65, y, x + 65, y, c, 7)
        text(x, 675, label, 16, c, "middle", True)
    line(175, 630, 425, 630, sub)
    text(300, 651, "+ towards rear", 14, sub, "middle")
    text(605, 565, "180 mm span error   /   left and right", 17, ink, bold=True)
    for j, (name, key) in enumerate(
        [("Outward", "span_error_out_mm"), ("Return", "span_error_back_mm")]
    ):
        a, b = info[key]
        text(
            605, 600 + j * 30, f"{name:<10}   {a:+.3f} mm    /    {b:+.3f} mm", 17, ink
        )
    text(605, 671, f"Grid check RMS   {info['check_rms_mm']:.3f} mm", 16, sub)
    text(915, 671, f"Max outer split   {info['max_abs_bracket_mm']:.3f} mm", 16, sub)
    line(36, 690, 1240, 690, pale)
    text(
        36,
        723,
        f"Conditional allowance per edge ±{half:g} mm. Allow ±{2 * half:g} mm on R − L."
        if bound
        else "Uncertainty unknown. Grid residuals alone cannot establish measurement accuracy.",
        17,
        sub,
    )
    parts.append("</g></svg>")
    path.write_text("\n".join(parts) + "\n", encoding="utf8")
