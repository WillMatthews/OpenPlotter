"""Plot selected ngspice traces from the same decks that generated the table."""

import json
import subprocess
from html import escape
from pathlib import Path


def samples(folder, case, node):
    deck = (folder / (case + ".cir")).read_text().split(".meas")[0]
    script = folder / "plot.cir"
    script.write_text(
        deck
        + f""".control
run
wrdata {case}.dat v({node})
quit
.endc
.end
"""
    )
    subprocess.run(
        ["ngspice", "-n", "-b", script.name],
        cwd=folder,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    with (folder / (case + ".dat")).open() as stream:
        for line in stream:
            t, v = map(float, line.split())
            yield t * 1e6, v


def draw(folder):
    data = json.loads(Path(__file__).with_name("results.json").read_text())
    rails = data["rails"]
    trip = data["controls"]["pilot_B"]["high"]

    out = [
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 1060" width="1120" height="1060">
<title>Servo, restart monitor and motor bus transients simulated with ngspice</title>
<rect width="1120" height="1060" fill="#f7f6ef"/>
<g font-family="DejaVu Sans,sans-serif" fill="#173946">"""
    ]

    def label(x, y, msg, size=16, colour="#173946", bold=False):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{colour}">{escape(msg)}</text>'
        )

    label(42, 50, "OpenPlotter    /    Electrical transients", 31, bold=True)
    label(
        42,
        83,
        "ngspice  •  imposed loads and component estimates  •  time in µs  •  no bench data",
        18,
    )

    def panel(top, title, node, span, step, limits, lines, gate=None):
        x0, x1 = span
        lo, hi = limits

        def x(t):
            return 105 + 620 * (t - x0) / (x1 - x0)

        def y(v):
            return top + 216 - 164 * (v - lo) / (hi - lo)

        label(42, top + 20, title, 21, bold=True)
        for i in range(5):
            v = lo + i * (hi - lo) / 4
            out.append(f'<path d="M105 {y(v)}H725" stroke="#ccd5d2"/>')
            label(28, y(v) + 5, f"{v:.2f} V", 14)
        for t in range(x0, x1 + 1, step):
            label(x(t) - 10, top + 242, str(t), 14)
        if gate:
            out.append(
                f'<path d="M105 {y(gate[0])}H725" stroke="#b4452c" stroke-width="2" stroke-dasharray="6 5"/>'
            )
            label(763, top + 212, gate[1], 16, "#b4452c", True)
        for i, (case, name, detail) in enumerate(lines):
            colour = ["#155f9b", "#078070", "#814f91"][i]
            label(763, top + 60 + 55 * i, name, 17, colour, True)
            label(763, top + 82 + 55 * i, detail, 15)
            pts = []
            last = -100
            for t, v in samples(folder, case, node):
                if x0 <= t <= x1 and x(t) - last >= 0.65:
                    pts.append(f"{x(t):.1f},{y(v):.1f}")
                    last = x(t)
            if len(pts) < 100:
                raise ValueError(case)
            out.append(
                f'<polyline points="{" ".join(pts)}" fill="none" stroke="{colour}" stroke-width="2.6" stroke-linejoin="round"/>'
            )

    panel(
        122,
        "01    Pen connector  /  0.8 A in 10 µs",
        "load",
        (95, 135),
        5,
        (4.76, 5.04),
        [
            (
                "hand",
                f"Hand feed   ·   {rails['hand']['min_v']:.3f} V min",
                "5 V fixed, 0.218 Ω loop",
            ),
            (
                "lean",
                f"Lean A1   ·   {rails['lean']['min_v']:.3f} V min",
                "Same lead plus board losses",
            ),
        ],
        (4.8, "4.800 V   /   pen target"),
    )
    panel(
        425,
        "02    Transport J3  /  two roller starts",
        "tap",
        (50, 450),
        50,
        (4.6, 5.08),
        [
            (
                "roller_2_dip350",
                f"350 mV dip   ·   {rails['roller_2_dip350']['tap_v']:.3f} V min",
                f"{rails['roller_2_dip350']['below_s'] * 1e6:.0f} µs below high trip estimate",
            ),
            (
                "roller_2_dip200",
                f"200 mV dip   ·   {rails['roller_2_dip200']['tap_v']:.3f} V min",
                "Above high trip estimate",
            ),
        ],
        (trip, f"{trip:.3f} V   /   high trip estimate"),
    )
    panel(
        728,
        "03    Motion VM  /  disconnected supply, no clamp",
        "bus",
        (0, 1200),
        200,
        (12, 17.2),
        [
            ("motion_300_loss", "Both rotors at 300 rpm", "Full rotor energy returned"),
            ("motion_0_loss", "Both rotors stationary", "Winding energy only"),
        ],
    )
    label(
        42,
        1025,
        "The three panels have different scales. The trip line shows the equivalent voltage at the tap.",
        16,
    )
    return "\n".join([*out, "</g></svg>", ""])


if __name__ == "__main__":
    import sys

    Path(__file__).with_name("traces.svg").write_text(draw(Path(sys.argv[1])))
