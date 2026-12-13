"""Build the optical registration comparison from the simulated light field."""

from pathlib import Path

from .edge_light import THRESHOLD, spot


def draw():
    out = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="630" viewBox="0 0 1100 630">
<title>Reflective paper edge, common and differential error</title>
<rect width="1100" height="630" fill="#f7f5ef"/>
<g font-family="DejaVu Sans,sans-serif" fill="#1b3944" font-size="15">
<text x="52" y="53" font-size="27" font-weight="bold">When a skewed sheet looks square</text>
<text x="1047" y="51" text-anchor="end">MODEL   /   20 mm per second</text>
<path d="M52 77H1047" stroke="#98a7a7"/>
<text x="54" y="114" font-size="18" font-weight="bold">Photocurrent as the edge advances</text>
<text x="684" y="114" font-size="18" font-weight="bold">Registration line, viewed from above</text>"""
    ]

    def txt(x, y, s, attr=""):
        out.append(f'<text x="{x}" y="{y}" {attr}>{s}</text>')

    def line(x, y, u, v, colour="#cdd4d1", w=1, attr=""):
        out.append(
            f'<path d="M{x} {y}L{u} {v}" stroke="{colour}" stroke-width="{w}" {attr}/>'
        )

    def xy(x, y):
        return 340 + 123 * x, 463 - y * 0.66

    for y in range(0, 451, 100):
        x0, y0 = xy(-2, y)
        line(x0, y0, 586, y0)
        txt(x0 - 10, y0 + 5, str(y), 'text-anchor="end"')
    for x in range(-2, 3):
        u, v = xy(x, 0)
        line(u, v, u, 150, "#384e57" if x == 0 else "#dce1de")
        txt(u, v + 24, str(x), 'text-anchor="middle"')
    txt(53, 150, "µA")
    txt(339, 520, "Travel past sensor centre (mm)", 'text-anchor="middle"')
    field = spot()
    line(
        94,
        xy(0, THRESHOLD)[1],
        586,
        xy(0, THRESHOLD)[1],
        "#745481",
        1.8,
        'stroke-dasharray="6 5"',
    )
    txt(445, 380, "114.6 µA trip", 'fill="#745481"')
    colours = ["#086f6d", "#c45320"]
    for i, g in enumerate((0.8, 1.2)):
        coords = " ".join(
            "{:.1f},{:.1f}".format(*xy(x, c))
            for x, c in zip(field.travel, field.current * 0.7 * g)
        )
        colour = colours[i]
        x, y = xy(field.trip(gain=g), THRESHOLD)
        out.append(
            f'<polyline points="{coords}" fill="none" stroke="{colour}" stroke-width="3.5"/><circle cx="{x}" cy="{y}" r="6" fill="{colour}"/>'
        )
        line(x, y, x, 463, colour, 1.5, 'stroke-dasharray="3 4"')
        label = ("Left ×0.8", "Right ×1.2")[i]
        txt(480, 260 - 98 * i, label, f'fill="{colour}" font-weight="bold"')
    out.append("""<path d="M690 164H1040V259L690 323Z" fill="#dfdbcf"/>
<path d="M690 323L1040 259" stroke="#183844" stroke-width="3"/>
<path d="M684 290H1046" stroke="#70568b" stroke-width="2" stroke-dasharray="6 5"/>
<rect x="697" y="272" width="44" height="36" rx="4" fill="#086f6d"/>
<rect x="989" y="272" width="44" height="36" rx="4" fill="#c45320"/>
<g fill="#fff" text-anchor="middle" font-weight="bold"><text x="719" y="296">L</text><text x="1011" y="296">R</text></g>
<text x="864" y="201" text-anchor="middle">Paper feeds down</text>
<path d="M865 215V253m-9 -10l9 10 9 -10" fill="none" stroke="#173944" stroke-width="2"/>
<text x="864" y="352" text-anchor="middle">240 mm apart   /   tilt exaggerated</text>""")
    left, right = (field.trip(gain=g) for g in (0.8, 1.2))
    for i, (label, value) in enumerate(
        [
            ("Actual right lag", "+0.320 mm"),
            ("Difference in trip points", f"{right - left:+.3f} mm"),
            ("Apparent right lag", f"{0.32 + right - left:+.3f} mm"),
            ("Apparent timing", f"{(0.32 + right - left) / 0.02:+.1f} ms"),
        ]
    ):
        txt(684, 399 + 36 * i, label)
        txt(1045, 399 + 36 * i, value, 'text-anchor="end" font-weight="bold"')
    line(52, 550, 1047, 550)
    txt(
        52,
        588,
        "The timed signals pass the 8 ms check. Measure both optical offsets against a physical square edge before feeding.",
    )
    out.append("</g></svg>")
    (Path(__file__).resolve().parents[1] / "docs/edge-light.svg").write_text(
        "\n".join(out)
    )


if __name__ == "__main__":
    draw()
