"""Recheck Rail enclosure buy sizes, rectangular nesting and UK price assumptions."""

import csv
import sys
from decimal import ROUND_HALF_UP
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[1] / "cad"
STOCK = CAD / "panels"
PRINT = CAD / "printset"


def read(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def money(value):
    return D(value).quantize(D("0.01"), rounding=ROUND_HALF_UP)


def price(w, h, full_price, W, H):
    return money(D(full_price) * w * h / (W * H))


def usage(name, starts=""):
    rows = [r for r in read(PRINT / f"usage-{name}.csv") if r["bed"].startswith(starts)]
    return (
        sum(int(r["parts"]) for r in rows),
        sum(D(r["grams"]) for r in rows),
        sum(int(r["seconds"]) for r in rows),
    )


def parts():
    sheets = read(STOCK / "rail350/stock.csv")
    (lever,) = read(STOCK / "rail350-handle/stock.csv")
    size = {
        r["part"]: (float(r["width_mm"]), float(r["height_mm"]), int(r["stock_mm"]))
        for r in sheets
    }
    assert size[lever["part"]] == (
        float(lever["width_mm"]),
        float(lever["height_mm"]),
        int(lever["stock_mm"]),
    )
    for variant in (sheets, [r if r["part"] != "sideL" else lever for r in sheets]):
        print(
            variant[3]["internal_cuts"],
            "left holes  | ",
            sum(int(r["internal_cuts"]) for r in variant) + len(variant),
            "contours  | ",
            sum(D(r["length_mm"]) for r in variant),
            "mm",
        )
    size["visor"] = (400.0, 60.0, 5)
    return size


# Finished boxes. A tool path compensated outward by kerf / 2 removes one full
# kerf beyond that box. Allow TWO independent passes and a web, no common cuts.
MARGIN = 7
GAP = 4
KERF = 0.25
WEB = 2
UNDER = 1


def layout(size, W, H, t, rows):
    boxes = []
    y = MARGIN
    for row in rows:
        x = MARGIN
        for key in row:
            w, h, thick = size[key]
            assert thick == t and min(x, y) >= MARGIN
            assert x + w + MARGIN + UNDER <= W and y + h + MARGIN + UNDER <= H, (
                key,
                W,
                H,
            )
            boxes.append((x, y, w, h, key))
            x += w + GAP
        y += max(size[k][1] for k in row) + GAP
    for (x, y, w, h, _), (a, b, c, d, _) in combinations(boxes, 2):
        assert max(a - x - w, x - a - c, b - y - h, y - b - d) >= 2 * KERF + WEB
    return boxes


def drawing(size):
    a = [["front"], ["back"], ["roof"]]
    b = [["sideL", "sideR"]]
    v = [["visor"]]
    layout(size, 600, 400, 4, a)
    layout(size, 600, 300, 5, [b[0] * 2])
    layout(size, 594, 420, 5, [b[0] * 2] + v + v)
    sheets = [(430, 325, 4, a), (270, 270, 5, b), (420, 100, 5, v)]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="990" height="564" viewBox="0 0 990 564" role="img" aria-label="Rail cutting blanks and area prices in millimetres">',
        "<style>text{font-family:DejaVu Sans,sans-serif;font-size:15px;fill:#163c48}.big{font-size:24px;font-weight:bold}.piece{fill:white;text-anchor:middle;font-size:16px}.top{font-size:17px;font-weight:bold}</style>",
        '<rect width="990" height="564" rx="18" fill="#f8f6ee"/>',
        '<text class="big" x="27" y="41">Rail 350   /   One set from three blanks</text>',
        '<text x="964" y="41" text-anchor="end">Finished bounds in mm  •  no shared cuts</text>',
    ]
    labels = [
        "4 mm clear   •   430 × 325",
        "5 mm smoke   •   270 × 270",
        "5 mm smoke   •   420 × 100",
    ]
    for i, (W, H, t, rows) in enumerate(sheets):
        ox, oy = [(28, 103), (515, 103), (515, 421)][i]
        out.append(
            f'<g transform="translate({ox} {oy})"><text class="top" y="-13">{labels[i]}</text><rect width="{W}" height="{H}" fill="#e5decc" stroke="#9d947a"/>'
        )
        for x, y, w, h, k in layout(size, W, H, t, rows):
            color = {"front": "#174459", "roof": "#357774", "back": "#427582"}.get(
                k, "#425363"
            )
            label = {"sideL": "Left", "sideR": "Right"}.get(k, k.capitalize())
            out.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'
            )
            if h > w:
                out.append(
                    f'<text class="piece" x="{x + w / 2}" y="{y + h / 2 - 5}">{label}</text>'
                )
                label = ""
            out.append(
                f'<text class="piece" x="{x + w / 2}" y="{y + h / 2 + (18 if h > w else 5)}">{label}   {w:g} × {h:g}</text>'
            )
        out.append("</g>")
    out.extend(
        [
            '<text class="top" x="807" y="131">Trial spacing</text>',
            '<path d="M811 155h50v61h-50zm82 0h50v61h-50z" fill="#425363"/><path d="M861 155h2v61h-2zm30 0h2v61h-2z" fill="#de7339"/>',
            '<text x="808" y="244">4 mm gap</text><text x="808" y="268">2 × 0.25 kerf</text><text x="808" y="292">3.50 web left</text>',
            '<text class="top" x="28" y="465">7 mm minimum edge reserve</text>',
            '<text x="28" y="491">Exact holes and notches come from the DXFs.</text>',
            '<text x="28" y="516">Replace the left side only for lever loading.</text>',
            '<text x="28" y="548">Stock planning only   •   Confirm tool and clamp space before ordering. The rear window is separate.</text></svg>',
        ]
    )
    return "\n".join(out) + "\n"


def budget():
    full = usage("rail350")
    cut = usage("rail350-cut")
    visor = usage("changes", "visor-")
    assert full == (44, D("746.14"), 270333)
    assert cut == (37, D("251.45"), 92683)
    assert visor == (2, D("23.10"), 7607)
    print("Saved grams, hours", full[1] - cut[1], money(D(full[2] - cut[2]) / 3600))
    front = price(430, 325, "197.69", 2440, 1220)
    sides = price(270, 270, "84.70", 1189, 841)
    screen = price(420, 100, "84.70", 1189, 841)
    print("CPS area proxies", front, sides, screen)
    clear = price(430, 325, "61.24", 1000, 1000)
    brown = price(270, 270, "49.20", 1000, 1000)
    visor_brown = price(420, 100, "49.20", 1000, 1000)
    print("Brissco area proxies", clear, brown, visor_brown)
    print("Optional exact 400 x 60 if accepted", price(400, 60, "49.20", 1000, 1000))
    print("Energy case 100 W / 25p", money(D(full[2] - cut[2]) * D(".025") / 3600))
    standard = money(full[1] * D(".02"))
    screws = money(2 * D(".264"))
    print(
        "Screws",
        screws,
        "leaves for sheets, delivery and cutting",
        standard - money(cut[1] * D(".02")) - screws,
    )
    rows = []
    for label, base, material, show in [
        ("Printed", full, D(0), False),
        ("Printed + warm visor", full, visor_brown, True),
        ("Printed + neutral visor", full, screen, True),
        ("Cut / shared orders", cut, D("4.38") + brown, False),
        ("Cut / Brissco", cut, clear + brown, False),
        ("Cut / Brissco + visor", cut, clear + brown + visor_brown, True),
        ("Cut / offcuts", cut, D(0), False),
        ("Cut / Kitronik", cut, D("4.38") + D("7.80") + D("9.36"), False),
        ("Cut / CPS", cut, front + sides, False),
        ("Cut / CPS + visor", cut, front + sides + screen, True),
    ]:
        cost = money((base[1] + (visor[1] if show else D(0))) * D(".02"))
        hardware = screws if base == cut else D("0.00")
        total = cost + hardware + material
        rows.append(
            f"| {label} | {cost:.2f} | {material:.2f} | {hardware:.2f} | **{total:.2f}** | {total - standard:+.2f} |"
        )
    return "\n".join(rows)


if __name__ == "__main__":
    art = drawing(parts())
    ET.fromstring(art)
    table = budget()
    print(table)
    path = HERE / "nest.svg"
    if "--write" in sys.argv:
        path.write_text(art)
    assert path.read_text() == art
    assert table in (HERE / "README.md").read_text(encoding="utf-8")
