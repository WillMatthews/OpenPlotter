"""Price comparison and plan of the 400 mm rail on the manual shelf."""

from cart import HERE, lean, quote

INK = "#193345"
TEAL = "#16786e"
AMBER = "#d38c24"
LIGHT = "#b8d9d9"
PAPER = "#faf8f1"
MUTED = "#456570"


def draw():
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1340" height="930" viewBox="0 0 1340 930">',
        "<title>Alternative hand-fed parts prices and an end-supported steel X rail</title>",
        '<g font-family="DejaVu Sans,sans-serif">',
    ]

    def text(x, y, msg, size=17, color=INK, weight=400, align="start"):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}" fill="{color}" font-weight="{weight}">{msg}</text>'
        )

    def rect(x, y, w, h, c):
        svg.append(
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{c}"/>'
        )

    def line(x, y, x2, y2, c=MUTED):
        svg.append(
            f'<path d="M{x:g},{y:g} L{x2:g},{y2:g}" stroke="{c}" fill="none" stroke-width="1.5"/>'
        )

    rect(0, 0, 1340, 930, PAPER)
    rect(0, 0, 1340, 96, INK)
    text(48, 60, "One sheet at a time", 34, PAPER, 700)
    text(1292, 56, "A4   /   260 × 195 mm   /   HAND FEED", 19, PAPER, 600, "end")
    text(46, 146, "01   Parts cost before delivery", 24, INK, 700)
    for i, (label, c) in enumerate(
        [("UK listings", TEAL), ("Variants", AMBER), ("Allowances", LIGHT)]
    ):
        x = 770 + i * 181
        rect(x, 128, 22, 18, c)
        text(x + 32, 144, label)
    x0 = 340
    scale = 0.0425
    for i, (name, opt) in enumerate(
        [
            ("400 rail + beam", {"beam": True}),
            ("Printed ends", {}),
            ("Printed ends + offcuts", {"offcuts": True}),
            ("Beam + reused motors", {"beam": True, "own_motors": True}),
        ]
    ):
        costs = quote(**opt)
        y = 198 + i * 54
        text(45, y + 23, name, 19)
        x = x0
        for k, c in zip(
            ("all listed", "variants", "allowances"), (TEAL, AMBER, LIGHT), strict=True
        ):
            w = costs[k] * scale
            rect(x, y, w, 32, c)
            x += w
        text(1160, y + 23, "£" + lean.gbp(costs["parts"]), 21, INK, 700, "end")
    threshold = x0 + 15000 * scale
    line(threshold, 185, threshold, 402, INK)
    text(threshold, 181, "£150", 16, INK, 700, "middle")
    text(
        45,
        442,
        "Known shipping and handling add £23.43 in each example. Silicone delivery and unpriced items still need quotes.",
        18,
        MUTED,
    )
    line(46, 474, 1290, 474)
    text(46, 521, "02   Replace the 2020 beam with two printed ends", 24, INK, 700)
    text(1290, 519, "Plan view    /    rear at top    /    mm", 17, MUTED, 400, "end")

    def x(u):
        return 670 + u * 2.95

    for side in (-1, 1):
        rect(x(side * 206 - 2), 560, 4 * 2.95, 170, INK)
        rect(x(side * 174 - 23), 607, 46 * 2.95, 59, TEAL)
        for u in (157.5, 169):
            svg.append(f'<circle cx="{x(side * u)}" cy="636" r="7" fill="{PAPER}"/>')
    rect(x(-200), 666, 400 * 2.95, 23.6, "#94a8b3")
    for u in (-187.5, -162.5, 162.5, 187.5):
        rect(x(u) - 4, 643, 8, 46, INK)
    rect(x(-22.7), 674, 45.4 * 2.95, 30, INK)
    rect(x(-18), 704, 36 * 2.95, 12, AMBER)
    rect(x(-6), 716, 12 * 2.95, 111, AMBER)
    svg.append(f'<circle cx="670" cy="834" r="17" fill="{AMBER}"/>')
    line(x(-162.5), 579, x(162.5), 579)
    for u in (-162.5, 162.5):
        line(x(u), 574, x(u), 604)
    text(670, 569, "325 between inner screw centres", 17, INK, 600, "middle")
    text(670, 633, "Open span behind the guide", 18, MUTED, 400, "middle")
    text(260, 756, "400 mm steel rail", 18, INK, 700)
    line(284, 732, 267, 688)
    text(260, 785, "Four M3 rail screws", 17, MUTED)
    line(254, 778, x(-162.5), 689)
    text(856, 753, "Original pen carriage", 18, INK, 700)
    line(847, 746, 718, 704)
    text(856, 784, "M5 holes underneath each end", 17, MUTED)
    line(1151, 778, x(169), 640)
    text(
        983,
        834,
        "Pen at Y−9    ·    working X from −130 to +130",
        18,
        INK,
        600,
        "middle",
    )
    rect(0, 866, 1340, 64, INK)
    text(
        47,
        907,
        "Keep the 3:1 paper drive. Test rail twist under load and measure both sheet edges over 200 complete returns.",
        19,
        PAPER,
        600,
    )
    svg.append("</g></svg>")
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    (HERE / "rail.svg").write_text(draw())
