"""Service drawing from the installed STEP. Dimensions in machine coordinates."""

from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import cadquery as cq

HERE = Path(__file__).resolve().parent
INK = "#173342"
LINE = "#a8b9bc"
TEAL = "#0b766d"
GOLD = "#b9581c"
BLUE = "#2269a2"
PAPER = "#f8f7f1"
WHITE = "#ffffff"


def read():
    # The STEP is the source for the displayed bodies, not the KiCad artwork.
    found = {}
    with TemporaryDirectory() as tmp, ZipFile(HERE / "installed.step.zip") as f:
        source = f.extract("installed.step", tmp)
        installed = cq.Assembly.importStep(source)
    for shape, path, location, _ in installed:
        name, ref = path.split("/")[-2:]
        found.setdefault(name.removeprefix("board_"), {})[ref] = shape.moved(
            location
        ).BoundingBox()
    return found


def alignment(data):
    """Independent registration checks on the products read back from STEP."""
    if len(data) != 20 or sum(map(len, data.values())) != 736:
        raise ValueError("Unexpected assembly tree or body count")
    for station in ("pick", "separate", "relay", "exit"):
        magnet = data["Shelf"][station + "_sense_magnet"]
        package = data[station + "_angle"]["U1"]
        if (
            abs(magnet.center.y - package.center.y) > 0.01
            or abs(magnet.center.z - package.center.z) > 0.01
            or magnet.xmin - package.xmax < 1.49
        ):
            raise ValueError(("shaft magnet misalignment", station))
    # Horizontal/vertical spot axes and direction from PCB back to package.
    for site, a, b, axis, sign in [
        ("left", -120, 10, "z", 1),
        ("right", 120, 10, "z", 1),
        ("relay", 0, 162, "z", 1),
        ("pad", 31, 106, "y", 1),
        ("exit", 35, -55, "z", -1),
        ("stock_tx", -136, 306, "y", 1),
        ("stock_rx", -136, 306, "y", -1),
        ("caliper_tx", 40, 181, "z", -1),
        ("caliper_rx", 40, 181, "z", 1),
        ("drop_tx", 0, -166, "y", -1),
        ("drop_rx", 0, -166, "y", 1),
    ]:
        parts = data[site]
        spots = [parts[k].center for k in ("D1", "Q1") if k in parts]
        if any(
            sign * (getattr(p, axis) - getattr(parts["pcb"].center, axis)) <= 0
            for p in spots
        ):
            raise ValueError(("backward sensor", site))
        inline = sum(p.x for p in spots) / len(spots)
        across = sum(p.y if axis == "z" else p.z for p in spots) / len(spots)
        if abs(inline - a) > 0.01 or abs(across - b) > (
            0.12 if site.startswith("drop_") else 0.01
        ):
            raise ValueError(("off-centre sensor", site, inline, across))
    print("Checked 4 shaft axes and 11 paper sensor positions and directions")


def draw(data):
    alignment(data)
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1760" height="1140" viewBox="0 0 1760 1140">',
        "<title>OpenPlotter electronics installation. Under-deck plan and side view.</title>",
        '<g font-family="DejaVu Sans, sans-serif">',
    ]

    def text(x, y, t, size=18, colour=INK, weight=400, anchor="start"):
        lines.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" font-weight="{weight}" text-anchor="{anchor}">{escape(t)}</text>'
        )

    def rect(x, y, w, h, c, stroke="none", r=0, sw=1):
        lines.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'
        )

    def path(points, c=LINE, sw=1, dash=""):
        pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        lines.append(
            f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-dasharray="{dash or "none"}" stroke-linejoin="round"/>'
        )

    def circle(x, y, r, c, stroke="none", sw=1):
        lines.append(
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'
        )

    def tag(x, y, value, c):
        circle(x, y, 15, c, WHITE, 1.5)
        text(x, y + 5, str(value), 15, WHITE, 700, "middle")

    def plan(x, y):
        return 475 + 2 * x, 674 - 2 * y

    def elevation(y, z):
        return 1348 + y, 568 - z

    def part(b, c, stroke="none", side=False, r=0):
        if side:
            x, y = elevation(b.ymin, b.zmax)
            rect(x, y, max(1.8, b.ylen), max(1.8, b.zlen), c, stroke, r)
        else:
            x, y = plan(b.xmin, b.ymax)
            rect(x, y, b.xlen * 2, b.ylen * 2, c, stroke, r)

    rect(0, 0, 1760, 1140, PAPER)
    rect(0, 0, 1760, 115, INK)
    text(50, 45, "OPENPLOTTER    /    SHELF SERIES", 16, "#b2dfd4", 700)
    text(50, 88, "Electronics installation", 38, WHITE, 700)
    text(1710, 52, "19 populated boards   •   9 designs", 23, WHITE, 700, "end")
    text(
        1710,
        84,
        "Hanging receiver    /    Drawing position    /    Units in mm",
        16,
        "#c1d9dc",
        400,
        "end",
    )
    path([(956, 145), (956, 1054)], LINE)
    text(48, 171, "01    Beneath the deck", 26, INK, 700)
    text(
        48,
        201,
        "Plan view with the paper deck, carriage and feed module lifted away.",
        16,
    )
    text(997, 171, "02    Sensing stations", 26, INK, 700)
    text(997, 201, "Side elevation, front at left. Paired devices share a callout.", 16)
    mech = data["Shelf"]
    base = mech["base"]
    part(base, "#f0e5d2", "#a9977d", r=6)
    for k in ("riser_-30", "riser_112", "riser_198"):
        part(mech[k], "#d5c2a0", "#ad9670", r=1.5)
    for k in ("sled", "left_cheek", "right_cheek", "motor", "motor_shaft"):
        part(mech[k], "#d3dadd", "#90a4ab", r=5)
    for k in ("shaft", "left_grit", "right_grit"):
        part(mech[k], "#bcc9cc", "#809198", r=2)
    text(781, 552, "Y motor", 14, INK, 700, "middle")
    for x in (-98.5, -61, 95.2):
        path([plan(x, 89.5), plan(x, 218)], GOLD, 3, "6 4")
        for y in (112, 198):
            circle(*plan(x, y), 5, PAPER, GOLD, 2)
    path(
        [
            plan(x, y)
            for x, y in [(2, 22), (-5, 22), (-10.7, 24.3), (-13, 30), (-13, 129)]
        ],
        BLUE,
        4,
    )
    circle(*plan(-13, 112), 5, PAPER, BLUE, 2)
    for x, t in ((-98.5, "12 V"), (-61, "5 V"), (95.2, "5.1 V")):
        text(plan(x, 0)[0], 231, t, 15, GOLD, 700, "middle")

    def module(n):
        sub = data[n]
        part(sub["pcb"], TEAL, INK, r=5)
        for key, b in sorted(sub.items(), key=lambda x: x[1].zmax):
            if key == "pcb":
                continue
            c = (
                "#fbf9eb"
                if key.startswith("J")
                else "#293e46"
                if key.startswith(("R", "U", "Q"))
                else "#9eaeae"
            )
            if key == "pico":
                c = "#73a780"
            if key.startswith("C") and b.zlen > 6:
                circle(
                    *plan(b.center.x, b.center.y),
                    min(b.xlen, b.ylen),
                    "#b2c7c4",
                    INK,
                    1.5,
                )
            else:
                part(b, c, "#365358", r=1)

    for k in ("motion", "transport", "mux"):
        module(k)
    for k, b in mech.items():
        if k.startswith("board_screw") or (
            k.startswith(("mux_", "transport_")) and k.endswith("_bolt")
        ):
            circle(*plan(b.center.x, b.center.y), 4.6, PAPER, INK, 1)
    for key, cx, cy, title, detail in [
        ("motion", 179, 519, "A   Motion", "90 × 70"),
        ("transport", 752, 628, "B   Transport", "116 × 85"),
        ("mux", 523, 359, "C   Mux", "42 × 50"),
    ]:
        b = data[key]["pcb"]
        x, y = plan(b.xmax if cx > 475 else b.xmin, b.center.y)
        path(
            [
                (x, y),
                (cx - 8 if cx > 475 else cx + 8, y),
                (cx - 8 if cx > 475 else cx + 8, cy - 5),
            ],
            INK,
            1.6,
        )
        a = "start" if cx > 475 else "end"
        text(cx, cy, title, 17, INK, 700, a)
        text(cx, cy + 21, detail, 15, INK, 400, a)
    text(474, 615, "J5", 13, BLUE, 700, "end")
    text(501, 706, "USB elbow", 14, INK, 700)
    path([plan(62, 4), plan(62, -7), plan(-120, -7)], INK, 2, "5 4")
    text(213, 740, "FRONT", 14, INK, 700)
    path([(744, 738), (844, 738)], INK, 2)
    for x in (744, 844):
        path([(x, 732), (x, 744)], INK, 2)
    text(794, 728, "50 mm", 13, INK, 600, "middle")
    path([(72, 795), (115, 795)], GOLD, 3, "6 4")
    text(128, 800, "Rear DC passages", 16)
    path([(327, 795), (367, 795)], BLUE, 4)
    text(379, 800, "Encoder trunk", 16)
    path([(559, 795), (599, 795)], INK, 2, "5 4")
    text(611, 800, "USB service allowance", 16)
    path([(48, 833), (913, 833)], LINE)
    text(48, 874, "D   Front controls", 22, INK, 700)
    text(48, 902, "Enlarged front elevation with the keys and fascia removed.", 16)
    sub = data["panel"]
    for key, b in sorted(sub.items(), key=lambda x: -x[1].ymin):
        c = (
            TEAL
            if key == "pcb"
            else "#ffbd68"
            if key == "D1"
            else WHITE
            if key.startswith("J")
            else INK
        )
        rect(
            85 + 6.6 * (b.xmin - 70),
            932 + 6.6 * (89 - b.zmax),
            6.6 * b.xlen,
            6.6 * b.zlen,
            c,
            "#224651",
            3,
        )
    for k, b in mech.items():
        if k.startswith("panel_bolt"):
            circle(
                85 + 6.6 * (b.center.x - 70),
                932 + 6.6 * (89 - b.center.z),
                7,
                PAPER,
                INK,
            )
    for k, t in (
        ("J1", "J1"),
        ("D1", "LED"),
        ("SW1", "Load"),
        ("SW2", "Pause"),
        ("SW3", "Pen"),
    ):
        text(85 + 6.6 * (sub[k].center.x - 70), 1041, t, 16, WHITE, 700, "middle")
    # Show the arm centre lines, excluding the broad side cheeks to reveal boards.
    for root, key in ((-66, "front_bar"), (-51, "back_bar")):
        tip = mech[key].center
        path(
            [elevation(-10, -14), elevation(root, -7), elevation(tip.y, tip.z)],
            "#becacc",
            9,
        )
        circle(*elevation(tip.y, tip.z), 5, WHITE, "#879a9e", 2)
    win = mech["window"]
    path(
        [
            elevation(-80, 92),
            elevation(win.ymin, win.zmin),
            elevation(win.ymax, win.zmax),
        ],
        LINE,
        4,
    )
    path([elevation(-51, -10), elevation(-51, 52)], "#becacc", 9)
    # Magazine, receiver and printed page indicate the intended flow direction.
    mag = mech["magazineR"]
    path(
        [
            elevation(mag.ymin, 109),
            elevation(mag.ymin, mag.zmax),
            elevation(mag.ymax, mag.zmax),
            elevation(mag.ymax, 0),
            elevation(205, 0),
        ],
        LINE,
        2,
    )
    sheet = mech["sheet"]
    sx, sz = elevation(sheet.ymin, sheet.zmin)
    lines.append(
        f'<path d="M1351 514 H1287 Q{sx:.2f} 514 {sx:.2f} {sz:.2f}" stroke="{TEAL}" stroke-width="2.5" fill="none"/>'
    )
    part(mech["copies"], TEAL, TEAL, True)
    for n in (
        "base",
        "deck",
        "riser_-30",
        "riser_112",
        "riser_198",
        "backR",
        "roofR",
        "fasciaR",
        "stack_back",
        "stack_platen",
        "stack_datum",
        "stock",
        "exit_coverR",
        "beam",
        "barrel",
    ):
        part(mech[n], "#d6dfe0", "#899da4", True)
    for n in ("pick", "separate", "relay", "exit"):
        b = data[n + "_angle"]["pcb"].center
        circle(*elevation(b.y, b.z), 10, WHITE, GOLD, 2)
    for n in ("shaft", "crossrod"):
        b = mech[n]
        circle(*elevation(b.center.y, b.center.z), b.ylen / 2, WHITE, LINE)
    for n in ("motion", "transport", "mux", "panel"):
        part(data[n]["pcb"], TEAL, TEAL, True)
    for n in ("rear_hem", "front_hem", "floor_strip"):
        part(mech[n], "#ccd5d2", LINE, True)
    g = mech["gussetL"]
    path(
        [
            elevation(y, z)
            for y, z in [
                (g.ymin, g.zmax),
                (-100, g.zmin),
                (-71, g.zmin),
                (g.ymax, g.zmax),
            ]
        ],
        "#829799",
        4,
    )
    for name, board in data.items():
        if name not in ("Shelf", "motion", "transport", "panel", "mux"):
            col = GOLD if name.endswith("angle") else BLUE
            part(board["pcb"], col, col, True)

    def mark(num, locations, dx, dy, col=BLUE):
        points = [
            elevation(data[n]["pcb"].center.y, data[n]["pcb"].center.z)
            for n in locations.split()
        ]
        x = points[0][0] + dx
        y = points[0][1] + dy
        for end in points:
            path([end, (x, y)], col, 1.5)
        tag(x, y, num, col)

    mark(1, "pick_angle", 48, -30, GOLD)
    mark(2, "separate_angle", 48, 0, GOLD)
    mark(3, "relay_angle", -30, -53, GOLD)
    mark(4, "exit_angle", -60, -48, GOLD)
    mark(5, "stock_rx stock_tx", 28, -37)
    mark(6, "pad", -39, -28)
    mark(7, "caliper_tx caliper_rx", 43, 25)
    mark(8, "relay", 14, 88)
    mark(9, "left right", 14, 89)
    mark(10, "exit", -66, 28)
    mark(11, "drop_tx drop_rx", -38, 56)
    path([elevation(y, -166) for y in (-180, -55)], BLUE, 1.5, "5 3")
    text(997, 264, "Roller angle", 20, GOLD, 700)
    for i, n in enumerate(("Pickup", "Separator", "Transfer", "Exit"), 1):
        tag(1012, 263 + 39 * i, i, GOLD)
        text(1041, 269 + 39 * i, n, 17)
    text(1360, 670, "Paper detection", 21, BLUE, 700)
    for i, n in enumerate(
        (
            "Stock   × 2",
            "Separator pad",
            "Density   × 2",
            "Transfer",
            "Left and right edge   × 2",
            "Exit",
            "Pocket drop   × 2",
        ),
        5,
    ):
        tag(1374, 708 + 40 * (i - 5), i, BLUE)
        text(1404, 714 + 40 * (i - 5), n, 17)
    text(1360, 1006, "11 optical boards   /   7 callouts", 15, BLUE, 700)
    text(
        997,
        1049,
        "Detector positions use the PCB centres. Rollers and pocket shown schematically.",
        15,
    )
    rect(0, 1090, 1760, 50, INK)
    text(
        50,
        1122,
        "CAD FIT STUDY     /     For location only. Use the drilling template for machining.",
        16,
        WHITE,
    )
    text(1710, 1122, "OPENPLOTTER    •    A1", 16, WHITE, 700, "end")
    lines.append("</g></svg>")
    (HERE / "layout.svg").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    draw(read())
