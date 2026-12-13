"""Make the report figures from the model and the two assembly placement files."""

import csv
from html import escape
from pathlib import Path

from . import model

HERE = Path(__file__).resolve().parent
PAPER = "#f7f6ef"
INK = "#123447"
MUTED = "#496674"
LINE = "#cedadc"
OCEAN = "#127a74"
RUST = "#ba4323"
BLUE = "#295db2"
GOLD = "#d49626"
WHITE = "#ffffff"


class Figure:
    def __init__(self, height, title, description):
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="{height}" viewBox="0 0 1320 {height}" role="img">',
            f"<title>{escape(title)}</title><desc>{escape(description)}</desc>",
            '<g font-family="DejaVu Sans,Arial,sans-serif">',
        ]
        self.rect(0, 0, 1320, height, PAPER)
        self.text(
            48,
            48,
            "OPENPLOTTER     /     ELECTRONICS     +     THERMAL STUDY",
            15,
            OCEAN,
            700,
        )
        self.text(1272, 48, "A1      •      SIMULATION", 15, MUTED, 700, "end")
        self.text(48, 100, title, 36, INK, 700)

    def text(self, x, y, content, size=18, color=INK, weight=400, anchor="start"):
        self.svg.append(
            f'<text x="{x:g}" y="{y:g}" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}" fill="{color}">{escape(str(content))}</text>'
        )

    def rect(self, x, y, w, h, color, r=0):
        self.svg.append(
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{color}" rx="{r}"/>'
        )

    def line(self, x1, y1, x2, y2, color=LINE, stroke=1, dash="none"):
        self.svg.append(
            f'<line x1="{x1:g}" x2="{x2:g}" y1="{y1:g}" y2="{y2:g}" stroke="{color}" stroke-width="{stroke}" stroke-dasharray="{dash}"/>'
        )

    def dot(self, x, y, r, color):
        self.svg.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{color}"/>')

    def finish(self):
        return "\n".join(self.svg + ["</g></svg>", ""])


def chart():
    fig = Figure(
        788,
        "Two hours on a warm shelf",
        "A 35 °C room and ten sheets. The voltage regulator heats most under continuous radio transmission. External Pico loads and the motion supply have separate budgets.",
    )
    variants = model.scenarios()
    warm, radio = (
        model.solve(variants[key], every_step=True) for key in ("warm", "radio")
    )
    fig.text(
        48,
        138,
        "35 °C room    /    Ten A4 sheets    /    Passive ventilation    /    0.516 A RMS per phase",
        19,
        MUTED,
    )
    fig.rect(44, 175, 759, 553, WHITE, 15)
    fig.rect(825, 175, 451, 553, WHITE, 15)
    fig.text(75, 222, "Temperature estimates", 24, INK, 700)
    fig.text(766, 222, "Peak °C", 16, MUTED, 700, "end")

    def y(temp):
        return 554 - (temp - 30) * 3.5

    for temp in (40, 60, 80, 100):
        yp = y(temp)
        fig.line(
            122,
            yp,
            768,
            yp,
            RUST if temp == 100 else LINE,
            1.3,
            "7 6" if temp == 100 else "none",
        )
        fig.text(108, yp + 6, temp, 16, MUTED, 400, "end")
    fig.text(760, y(100) + 20, "U4 review level", 14, RUST, 500, "end")
    for minutes in (0, 30, 60, 90, 120):
        x = 122 + 646 * minutes / 120
        fig.line(x, 554, x, 560, MUTED)
        fig.text(x, 581, minutes, 16, MUTED, 400, "middle")
    fig.line(122, 554, 768, 554, MUTED)
    fig.text(445, 605, "Elapsed minutes", 15, MUTED, 400, "middle")
    series = [
        (radio, "regulator", RUST, "U4  /  continuous TX"),
        (warm, "regulator", OCEAN, "U4  /  batch radio use"),
        (warm, "tmc_x", BLUE, "U2  /  X driver"),
        (warm, "y_mount", MUTED, "Y motor bracket"),
    ]
    for index, (case, node, color, title) in enumerate(series):
        pts = " ".join(
            f"{122 + 646 * t / 7200:.1f},{y(values[node]):.1f}"
            for t, values in case["trace"]
        )
        fig.svg.append(
            f'<polyline fill="none" stroke="{color}" stroke-width="2.7" stroke-linejoin="round" points="{pts}"/>'
        )
        xl = 77 + 350 * (index % 2)
        yl = 652 + 43 * (index // 2)
        fig.rect(xl, yl - 12, 22, 5, color, 2)
        fig.text(xl + 33, yl - 4, title, 17, INK, 500)
        fig.text(xl + 320, yl - 4, f"{case['peak_c'][node]:.1f}", 18, color, 700, "end")
    fig.text(853, 222, "Separate 3.3 V rails", 24, INK, 700)
    fig.text(853, 257, "Motion  /  regulator output", 18, MUTED, 700)
    draw = model.motion_rail(0.12)
    for j, (title, value, color) in enumerate(
        [
            ("Drawing average", draw["total_ma"], OCEAN),
            ("Wi-Fi peak", draw["peak_ma"], BLUE),
            ("Source target", draw["provision_ma"], INK),
        ]
    ):
        yt = 294 + 53 * j
        fig.text(853, yt, title, 17)
        fig.text(1246, yt, f"{value:.0f} mA", 17, color, 700, "end")
        fig.rect(853, yt + 8, 393, 9, "#e7efee", 4)
        fig.rect(853, yt + 8, 393 * value / draw["provision_ma"], 9, color, 4)
    fig.line(853, 447, 1246, 447)
    fig.text(853, 485, "Pico WH  /  external loads", 18, MUTED, 700)
    rail = model.transport_rail()
    led = rail["items_ma"]["infrared"]
    for i, (label, n, color) in enumerate(
        [
            ("Eight emitters", led, OCEAN),
            ("Other loads", rail["total_ma"] - led, BLUE),
            ("Room to 300 mA", rail["margin_ma"], "#9a6412"),
        ]
    ):
        fig.dot(860, 558 + 32 * i, 6, color)
        fig.text(878, 564 + 32 * i, label, 17)
        fig.text(1246, 564 + 32 * i, f"{n:.1f} mA", 17, color, 700, "end")
    x = 853
    for n, color in [
        (led, OCEAN),
        (rail["total_ma"] - led, BLUE),
        (rail["margin_ma"], GOLD),
    ]:
        w = 393 * n / 300
        fig.rect(x, 507, w - 2, 18, color)
        x += w
    fig.line(853, 652, 1246, 652)
    fig.text(853, 692, "Stress case", 17, INK, 700)
    fig.text(
        1246,
        692,
        f"{model.transport_rail(True)['total_ma']:.1f} mA",
        18,
        RUST,
        700,
        "end",
    )
    fig.text(
        48,
        765,
        "Unverified model     /     U4 and U2 are junction estimates. The 300 mA guideline depends on Pico activity and supply.",
        16,
        MUTED,
    )
    return fig.finish()


def board(fig, name, x, y, w, h, probes):
    scale = 4.6
    fig.rect(x, y, w * scale, h * scale, INK, 13)

    def point(a, b):
        return x + a * scale, y + (h - b) * scale

    margin = 5 if name == "transport" else 4
    for a in (margin, w - margin):
        for b in (margin, h - margin):
            fig.dot(*point(a, b), 7, PAPER)
    with (HERE.parent / name / "fab/placements.csv").open() as fp:
        centers = {
            r["Designator"]: point(float(r["Mid X"][:-2]), float(r["Mid Y"][:-2]))
            for r in csv.DictReader(fp)
        }
    for ref, (a, b) in centers.items():
        if ref in probes:
            continue
        if ref.startswith("J"):
            fig.rect(a - 9, b - 6, 18, 12, "#8cadaf", 2)
        elif ref[0] in "UQ":
            fig.rect(a - 11, b - 10, 22, 20, "#527685", 3)
        else:
            fig.rect(a - 4, b - 2, 8, 4, "#749596", 1)
    if name == "transport":
        px, py = point(60, 25.68)
        fig.rect(px - 48, py - 117, 96, 234, "#146e64", 5)
        fig.rect(px - 32, py - 52, 64, 72, "#73a097", 3)
        fig.rect(px - 17, py + 95, 34, 27, "#c4dfdc", 2)
        fig.text(px, py - 8, "Pico", 16, INK, 700, "middle")
    for ref, label in probes.items():
        a, b = centers[ref]
        fig.dot(a, b, 19, PAPER)
        fig.dot(a, b, 16, RUST)
        fig.text(a, b + 5, label, 15, WHITE, 700, "middle")


def locations():
    fig = Figure(
        790,
        "Where to place the probes",
        "Component-side diagrams based on assembly placement coordinates. Locate U4 and both stepper drivers on Motion, then D1 and both DRV8833 packages on Transport.",
    )
    fig.text(
        48,
        138,
        "Component side facing up     /     Cabinet front at the bottom     /     Markers use assembly placement coordinates",
        18,
        MUTED,
    )
    fig.text(71, 202, "Motion   ·   90 × 70 mm", 21, INK, 700)
    fig.text(635, 202, "Transport   ·   116 × 85 mm", 21, INK, 700)
    board(fig, "motion", 72, 271, 90, 70, {"U1": 1, "U2": 2, "U3": 3, "U4": 4})
    board(fig, "transport", 636, 226, 116, 85, {"D1": 5, "U2": 6, "U3": 7})
    for i, (key, label) in enumerate(
        [
            ("01", "U1    ESP32 module shield"),
            ("02  /  03", "U2 and U3    Stepper drivers"),
            ("04", "U4    3.3 V regulator"),
            ("05", "D1    Logic input diode"),
            ("06  /  07", "U2 and U3    Motor bridges"),
            ("PICO", "Pico WH    Near the 3.3 V converter"),
        ]
    ):
        x = 72 + 564 * (i // 3)
        y = 657 + (i % 3) * 33
        fig.text(x, y, key, 17, RUST, 700)
        fig.text(x + 95, y, label, 18)
    fig.text(
        72,
        766,
        "Probe package surfaces and adjacent copper separately. Markers show locations only. Surface and die temperatures differ.",
        16,
        MUTED,
    )
    return fig.finish()


if __name__ == "__main__":
    for name, image in [("warm", chart()), ("probes", locations())]:
        (HERE / f"{name}.svg").write_text(image, encoding="utf8")
