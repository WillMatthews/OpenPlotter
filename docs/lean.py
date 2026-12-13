"""Price the hand-fed rail option and optionally check its 400 mm fit. See lean.md."""

import argparse
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

if __package__:
    from .costs import MODEL, budgets, rows
else:
    from costs import MODEL, budgets, rows

# Technobots net unit pence, quantity for one machine, minimum spend quantity.
# The beam and open belt each require one full stock length.
TECHNOBOTS = {
    "4427-084": (775, 1, 1),
    "4255-080": (63, 2, 2),
    "4609-065": (86, 4, 4),
    "6001-002": (148, 2, 2),
    "6001-046": (390, 1, 1),
    "6001-390": (134, 1, 1),
    "6001-596": (161, 1, 1),
    "6001-090": (168, 1, 1),
    "6000-341": (1985, 1, 1),
    "4452-001": (642, 1, 1),
    "4452-083": (6, 16, 20),
    "4452-085": (6, 4, 20),
}
# Keep both axes distinct. The A/B gear alternatives on the sheet include zeroes.
REPLACE = {
    ("Y", "8 x 400 shaft"),
    ("Y", "608 bearings"),
    ("Y", "20T motor pulley"),
    ("Y", "60T shaft pulley"),
    ("Y", "220 mm loop"),
    ("Y", "Collars"),
    ("Y", "Grit surfaces"),
    ("Y", "Motor"),
    ("X", "Guide with carriage and beam"),
    ("X", "GT2 drive"),
    ("X", "Motor"),
    ("Control", "FluidNC ESP32 board"),
    ("Control", "Drivers"),
    ("Control", "Power"),
}


def pence(value):
    cost = Decimal(value) * 100
    if not cost.is_finite() or cost < 0 or cost != cost.to_integral_value():
        raise ValueError(f"Expected non-negative whole pennies in GBP, got {value}")
    return int(cost)


def gbp(amount):
    return f"{Decimal(amount) / 100:.2f}"


def gross(net):
    return int((Decimal(net) * Decimal("1.20")).quantize(1, rounding=ROUND_HALF_UP))


def baseline():
    sheet = {}
    for r in rows("builds.csv"):
        key = (r["group"], r["item"])
        if key in sheet:
            raise ValueError(f"Duplicate worksheet item {key}")
        sheet[key] = pence(r["standard_gbp" if key[1] in MODEL else "economy_gbp"])
    if missing := REPLACE - sheet.keys():
        raise ValueError(f"Check changed worksheet items {missing}")
    if sum(sheet.values()) != pence(dict(budgets())["Modelled"][0]):
        raise ValueError("Scenario and modelled hand-fed worksheet disagree")
    return sheet


def quote(*, grit=350, board=2923, extra=0, donor=False, shared=False):
    """All inputs and outputs in pence. Extra covers unpriced freight and overruns."""
    sheet = baseline()
    kept = sum(amount for key, amount in sheet.items() if key not in REPLACE)
    parts = TECHNOBOTS.copy()
    if donor:
        del parts["4427-084"]
    net = sum(rate * max(used, minimum) for rate, used, minimum in parts.values())
    # Estimate consumption for stock lengths. Never subtract this saving at checkout.
    allocation = sum(rate * used for rate, used, _ in parts.values())
    for code, used_mm in (("4452-001", 400), ("6001-596", 764)):
        allocation -= Decimal(parts[code][0]) * (1000 - used_mm) / 1000
    tech = gross(net)
    motors = 0 if donor else gross(2 * 721)
    drivers = 0 if donor else 2 * 630
    power = gross(827) + 280
    goods = tech + motors + drivers + power + grit + board + kept
    # Four distinct orders. A donor removes the 3DJake order. Motor freight is unknown.
    freight = 0 if shared else gross(595) + (0 if donor else 890) + gross(375) + 399
    total = goods + freight + extra
    return {
        "modelled": sum(sheet.values()),
        "removed": sum(sheet[key] for key in REPLACE),
        "retained": kept,
        "mechanics_used": gross(allocation),
        "mechanics_cart": tech,
        "parts": goods,
        "known_post": freight,
        "extra": extra,
        "total": total,
        "headroom": 20000 - total,
    }


def check_fit():
    """Exercise the existing hand-fed sweep with two longer solids in memory."""
    from unittest.mock import patch

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cad"))
    import sweep

    gantry = sweep.gantry()
    for key in ("beam", "guide"):
        part, colour, print_part = gantry[key]
        box = part.val().BoundingBox()
        if abs(box.xlen - 350) > 0.001:
            raise ValueError(f"Review new {key} length")
        longer = sweep.block(0, box.center.y, box.center.z, 400, box.ylen, box.zlen)
        gantry[key] = (longer, colour, print_part)
    with patch.object(sweep, "gantry", return_value=gantry):
        sweep.main()
    shapes = sweep.solids({**sweep.cabinet_frame(), **gantry})
    for key in ("beam", "guide"):
        for cheek in ("sideL", "sideR"):
            sweep.clear(key + "/" + cheek, shapes[key].distance(shapes[cheek]), 4)
    sweep.clear("beam/motor", shapes["beam"].distance(shapes["x_motor"]), 3)
    print("400 mm guide and beam pass the 4 mm sides and 3 mm beam/motor limits")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grit", type=pence, default=350, help="whole PSA pack GBP")
    parser.add_argument("--board", type=pence, default=2923, help="board only GBP")
    parser.add_argument("--extra", type=pence, default=0, help="unquoted costs GBP")
    parser.add_argument("--fit", action="store_true", help="also run CadQuery sweep")
    args = parser.parse_args()
    print("GBP. Add missing freight and overruns via --extra. See lean.md.")
    for name, options in (
        ("Separate orders", {}),
        ("Combined with existing orders", {"shared": True}),
        ("Existing donor, separate orders", {"donor": True}),
    ):
        costs = quote(grit=args.grit, board=args.board, extra=args.extra, **options)
        print(name)
        for key, value in costs.items():
            print(f"  {key:16} {gbp(value):>8}")
    if args.fit:
        check_fit()


if __name__ == "__main__":
    main()
