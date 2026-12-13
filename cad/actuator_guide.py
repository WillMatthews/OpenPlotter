"""A4 bench layout. Every geometric unit is one mm."""

from actuators import DEST, MOUNTS, anchors


def draw():
    out = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">
<title>Printed actuator feet on a low bench, left front datum</title>
<rect width="210" height="297" fill="#faf8f2"/>
<g font-family="DejaVu Sans,sans-serif" fill="#183941" font-size="3.3">
<text x="12" y="10" font-size="5.6" font-weight="bold">Actuator stands   /   Left bench edge</text>
<text x="12" y="17">A4 portrait at 100%   •   Plan from above   •   Dimensions in mm   •   600 × 300 test board</text>
<path d="M14 20V249H105V20" fill="#eee1ca" stroke="#685d50" stroke-width=".3"/>
<path d="M105 20V249H110V20" fill="#294850"/>
<text x="74" y="27" text-anchor="middle">Rear</text>
<text x="114" y="215" transform="rotate(-90 114 215)">Outside of left cabinet wall  /  X −209</text>
<text x="13" y="260" transform="rotate(-90 13 260)"></text>
<path stroke="#0d6963" d="M9 249H111M14 254V243" stroke-width=".6"/>
<text x="53" y="257">Align at front left</text>"""
    ]

    def text(x, y, t, size=3.3, bold=False):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}">{t}</text>'
        )

    for name, (x, y, z) in MOUNTS.items():
        bottom = 209 - (y - 23)
        top = 209 - (9 if name == "exit" else y + 43)
        u = 314 + x - 40
        out.append(
            f'<rect x="{u}" y="{top}" width="40" height="{bottom - top}" fill="#378a83" fill-opacity=".13" stroke="#267874" stroke-width=".35"/>'
        )
        out.append(
            f'<path d="M{u + 34} {top}V{bottom}" stroke="#478c8b" stroke-width=".25"/>'
        )
        text(u + 3, top + 5.8, name.title(), 3.6, True)
        for a, b in anchors(name):
            px, py = 314 + a, 209 - b
            out.append(
                f'<circle cx="{px}" cy="{py}" r="2.3" fill="#fff" stroke="#bd5421" stroke-width=".3"/><path d="M{px - 3.5} {py}h7M{px} {py - 3.5}v7" stroke="#283f49" stroke-width=".16"/>'
            )
        text(u + 3, bottom - 6, f"Axis height {z + 17:g}")
    text(123, 37, "Locate the machine", 4.2, True)
    lines = [
        "Clamp on a flat test board.",
        "Base front flush with board front.",
        "Machine centre 300 from left edge.",
        "Underside of base 5 above board.",
        "Confirm wall and shaft centres.",
        "Check hole spacings on the print.",
    ]
    for j, t in enumerate(lines):
        text(123, 46 + 6 * j, t)
    text(123, 91, "Hole centres", 4.2, True)
    text(123, 99, "Across from left   /   Back from front")
    for i, name in enumerate(["transfer", "grip", "exit"]):
        pts = anchors(name)
        xs, ys = [sorted(set(k)) for k in zip(*pts)]
        text(123, 110 + i * 16, name.title(), 3.4, True)
        text(
            123,
            116 + i * 16,
            f"{xs[0] + 300:g},  {xs[1] + 300:g}     /     {ys[0] + 40:g},  {ys[1] + 40:g}",
        )
    text(123, 165, "Before drilling", 4.2, True)
    for j, t in enumerate(
        [
            "Use all four centres per stand.",
            "Each foot has Ø4.6 clearances.",
            "Trial-fit a single servo first.",
            "Align by shaft with the drives off.",
            "Move the entire pattern if needed.",
            "Mark through the fitted foot.",
            "Check below before drilling.",
            "Use a supported test fixture only.",
        ]
    ):
        text(123, 174 + j * 6, t)
    text(123, 235, "Front overhang", 4.2, True)
    for j, t in enumerate(
        [
            "The exit foot projects 44 forward.",
            "Keep all four fixings on the bench.",
            "Support the exit roller separately.",
            "Do not rely on the drive for support.",
        ]
    ):
        text(123, 244 + j * 6, t)
    out.append("""<path d="M125 280h50m-50 -2v4m50 -4v4" stroke="#183941" stroke-width=".45"/>
<text x="150" y="276" text-anchor="middle">50 mm check</text>
</g></svg>""")
    (DEST / "guide.svg").write_text("\n".join(out))


if __name__ == "__main__":
    draw()
