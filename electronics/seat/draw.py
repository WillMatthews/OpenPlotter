"""Standalone mechanical section and timing figure for the pocket trial."""

from html import escape
from pathlib import Path

INK, TEAL, CORAL, GOLD = "#13384a", "#00746e", "#bf4629", "#cc9a4d"
LIGHT, WHITE, SKY, MUTED = "#f5f4ee", "#ffffff", "#cae5e3", "#506a77"


def drawing():
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="1010" viewBox="0 0 1400 1010" role="img">',
        "<title>Bench stand for measuring one A4 sheet</title>",
        "<desc>The entire fabric receiver rests on a single-point scale. Left, centre and right optical paths must clear before the scale can signal one additional sheet.</desc>",
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def txt(x, y, s, sz=18, c=INK, b=400, align="start"):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{b}" fill="{c}" text-anchor="{align}">{escape(str(s))}</text>'
        )

    def line(x, y, a, b, c=INK, w=2, dash="none"):
        out.append(
            f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>'
        )

    def rect(x, y, w, h, c=WHITE, r=0):
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
        )

    def dot(x, y, r, c):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')

    rect(0, 0, 1400, 1010, LIGHT)
    txt(46, 43, "OPENPLOTTER    /    RECEIVER TRIAL", 16, TEAL, 700)
    txt(1354, 43, "LOW BENCH    •    DIMENSIONS IN mm", 16, MUTED, 700, "end")
    txt(46, 95, "One scale under both rods", 38, INK, 700)
    txt(
        46,
        133,
        "Test the complete hanging pocket away from the machine. Keep every cable slack and both sides clear.",
        21,
        MUTED,
    )
    rect(40, 162, 620, 548, WHITE, 18)
    rect(680, 162, 680, 548, WHITE, 18)
    txt(70, 203, "01    Front elevation", 22, INK, 700)
    txt(710, 203, "02    Side section", 22, INK, 700)
    # 1 px per mm, moving deck is 46 mm above the clamped base.
    a, b = 343, 632

    def front(x, z, w, h, c):
        rect(a + x, b - z - h, w, h, c)

    front(-220, -18, 440, 18, INK)
    for x in (-180, 180):
        front(x - 15, -30, 30, 12, INK)
    front(-170, 46, 340, 9, GOLD)
    for x in (-167, 167):
        front(x - 3, 55, 6, 340, GOLD)
        front(x - 18 if x > 0 else x + 3, 55, 15, 15, GOLD)
    for x in (-130, 130):
        front(x - 3, 0, 6, 66, MUTED)
        for z in (42, 58):
            front(x - 12, z, 24, 2, MUTED)
    front(-40, 0, 80, 6, MUTED)
    front(-15, 6, 30, 34, TEAL)
    front(-40, 40, 80, 6, MUTED)
    front(-174, 373, 348, 4, INK)
    front(-159, 87, 318, 284, SKY)
    front(-148.5, 87, 297, 210, "#fdfcf6")
    line(a - 159, b - 87, a + 159, b - 87, TEAL, 5)
    for x in (-135, 0, 135):
        dot(a + x, b - 311, 8, WHITE)
        dot(a + x, b - 311, 5, CORAL)
        txt(a + x, b - 326, str(x).replace("-", "−"), 15, CORAL, 700, "middle")
    txt(a, b - 245, "Three light paths", 19, CORAL, 700, "middle")
    txt(a, b - 216, "64 below the rods", 16, MUTED, 400, "middle")
    txt(a, b - 157, "A4   /   297 × 210", 21, TEAL, 700, "middle")
    txt(a, b - 129, "One dry sheet adds 4.99 g", 16, MUTED, 400, "middle")
    line(a + 184, b - 375, a + 184, b - 87, MUTED, 1.5)
    for z in (375, 87):
        line(a + 178, b - z, a + 190, b - z, MUTED)
    txt(a + 195, b - 227, "288", 17, MUTED, 700)
    txt(350, 690, "Moving deck    340 × 190 × 9", 18, INK, 700, "middle")
    # Side view. Rear to right. Show the fixed and moving metal pads separately.
    a = 898
    front(-150, -18, 300, 18, INK)
    front(-95, 46, 190, 9, GOLD)
    front(81, 0, 50, 6, MUTED)
    front(94, 6, 24, 6, MUTED)
    front(-12, 12, 130, 22, TEAL)
    front(-12, 34, 24, 6, MUTED)
    front(-25, 40, 50, 6, MUTED)
    for x in (-75.5, 75.5):
        dot(a + x, b - 375, 5, INK)
    out.append(
        f'<path d="M{a - 75.5} {b - 371} L{a + 26.5} {b - 87} H{a + 55.5} L{a + 75.5} {b - 371}" stroke="{TEAL}" stroke-width="5" fill="{SKY}"/>'
    )
    line(a - 52, b - 311, a + 71, b - 311, CORAL, 3, "6 5")
    line(a + 42, b - 87, a + 42, b - 297, INK, 3)
    line(a - 75.5, 235, a + 75.5, 235, MUTED, 1.5)
    for x in (-75.5, 75.5):
        line(a + x, 230, a + x, 242, MUTED, 1.5)
    rect(a - 25, 223, 50, 23, WHITE)
    txt(a, 241, "151", 16, INK, 700, "middle")
    for y, x, t, detail in [
        (257, a + 85, "Rod centre", "320 above deck"),
        (321, a + 81, "Optical axis", "Run across the pocket"),
        (447, a + 62, "Sheet edge", "Inspect both ends"),
        (545, a + 65, "Cloth floor", "32 above deck"),
        (609, a + 125, "Single-point cell", "Fixed at the rear"),
    ]:
        line(x, y, 1080, y, MUTED, 1.5)
        txt(1092, y + 3, t, 18, INK, 700)
        txt(1092, y + 27, detail, 16, MUTED)
    txt(754, 683, "FRONT", 15, MUTED, 700)
    txt(1048, 683, "REAR", 15, MUTED, 700, "end")
    rect(40, 730, 1320, 238, WHITE, 18)
    txt(70, 773, "03    Synthetic trial at 80 samples per second", 22, INK, 700)
    txt(1326, 771, "Milliseconds after centre clearance", 17, MUTED, 400, "end")
    for start, end, col, label in [
        (0, 14, MUTED, ""),
        (14, 184, TEAL, "Quiet + guard"),
        (184, 280, INK, "8 conversions"),
        (280, 300, CORAL, ""),
        (300, 500, "#dfe9e7", "Clearance margin"),
    ]:
        x = 82 + start * 2.46
        width = (end - start) * 2.46
        rect(x, 820, width - 2, 46, col, 2)
        txt(
            x + width / 2, 849, label, 17, INK if start == 300 else WHITE, 700, "middle"
        )
    for t in (0, 184, 280, 300, 500):
        txt(82 + t * 2.46, 893, t, 16, INK, 700, "middle")
    txt(
        82,
        935,
        "All three beams clear before weighing. Orange marks the 20 ms pulse. The controller still requires a 500 ms dwell.",
        17,
        MUTED,
        500,
    )
    return "\n".join(out + ["</g></svg>", ""])


if __name__ == "__main__":
    Path(__file__).with_name("trial.svg").write_text(drawing(), encoding="utf8")
