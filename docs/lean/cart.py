"""UK parts scenarios in pence. No web requests or purchases."""

import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from docs import lean

# Retain each row once, including both springs. Reprice all other lines.
KEEP = {
    "jig-screws",
    "jig-spring",
    "core-spring",
    "Control-Switches sensors and wiring",
    "Y-Board risers and deck",
}
SWAP = {
    "jig-608",
    "jig-collar",
    "core-collar",
    "jig-pinch",
    "core-pinch",
    "jig-shaft",
    "film",
    "rail",
    "beam",
    "Y-60T shaft pulley",
    "Y-20T motor pulley",
    "Y-220 mm loop",
    "X-GT2 drive",
    "stepper",
    "Z-Servo and floating sleeve",
    "Case-Guard panels feet fasteners",
    "brick24",
    "buck5",
    "tmc",
    "dlc32",
}
BOARD = "Y-Board risers and deck"
OLD_TECH = set(lean.TECHNOBOTS)
EXTRAS = {
    "4255-038",
    "5115-103",
    "silicone",
    "motors",
    "servo",
    "controller",
    "drivers",
    "cover",
    "film",
    "brick24",
    "buck5",
}
BEAM = {"4452-001", "4452-083", "4452-085"}
POSTAGE = {
    "Technobots": lean.gross(595),
    "Pi Hut": 399,
    "Kunkune": 290,
    "Workshop Heaven": 490,
    "CPC handling": lean.gross(375),
}


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def entries(rows, expected):
    result = {}
    for r in rows:
        key = r["id"]
        qty = int(r["qty"])
        total = qty * lean.pence(r["unit_gbp"])
        if (
            key in result
            or qty <= 0
            or total <= 0
            or not r["source"]
            or ("line_gbp" in r and total != lean.pence(r["line_gbp"]))
        ):
            raise ValueError(key)
        result[key] = total
    if expected != set(result):
        raise ValueError(expected ^ set(result))
    return result


def quote(*, beam=False, offcuts=False, own_motors=False, extra=0):
    if type(extra) != int or extra < 0:
        raise ValueError("extra pence")
    old = entries(
        [
            r
            for r in read(HERE.parent / "budget/ledger.csv")
            if r["group"] in {"core", "module", "jig"}
        ],
        KEEP | SWAP,
    )
    rows = read(HERE / "parts.csv")
    parts = entries(rows, OLD_TECH | EXTRAS)
    if not beam:
        for k in BEAM:
            del parts[k]
    if own_motors:
        del parts["motors"]
    costs = {"net": 0, "retail": 0, "variant": 0, "allowance": 0}
    for r in rows:
        costs[r["basis"]] += parts.get(r["id"], 0)
    retained = sum(old[k] for k in KEEP)
    if offcuts:
        retained -= old[BOARD]
    tech = lean.gross(costs["net"])
    listings = tech + costs["retail"]
    goods = listings + retained + costs["variant"] + costs["allowance"]
    return {
        "rail core": sum(old.values()),
        "removed": sum(old[k] for k in SWAP),
        "retained": retained,
        "Tech VAT incl": tech,
        "all listed": listings,
        "variants": costs["variant"],
        "allowances": retained + costs["allowance"],
        "parts": goods,
        "known carriage": sum(POSTAGE.values()),
        "extra": extra,
        "subtotal": goods + sum(POSTAGE.values()) + extra,
    }


def flex(span=325, load=2, fraction=0.5):
    """Analytical rail sensitivity. No guaranteed supplier section or end stiffness."""
    if not 0 < fraction <= 1 or not span > 0 or not load >= 0:
        raise ValueError("invalid stress case")
    e, g = 200000, 77000
    iv = 8 * 12**3 / 12 * fraction
    ih = 12 * 8**3 / 12 * fraction
    j = 12 * 8**3 * (1 / 3 - 0.21 * 8 / 12 * (1 - 8**4 / (12 * 12**4))) * fraction
    w = 8 * 12 * 7.85e-6 * 9.80665
    return {
        "sag": 5 * w * span**4 / (384 * e * iv) + load * span**3 / (48 * e * iv),
        "side_per_newton": span**3 / (48 * e * ih),
        "tip_roll": load * 53 * span / (4 * g * j) * 60,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--extra",
        type=lean.pence,
        default=0,
        help="other delivery, parts and overrun in GBP",
    )
    extra = p.parse_args().extra
    for name, opts in [
        ("Rail ends", {}),
        ("Ends and offcuts", {"offcuts": True}),
        ("Beam", {"beam": True}),
        ("Beam and motors on hand", {"beam": True, "own_motors": True}),
        ("Ends, offcuts and motors on hand", {"offcuts": True, "own_motors": True}),
    ]:
        print(name)
        for k, v in quote(extra=extra, **opts).items():
            print(f"  {k:18} £{lean.gbp(v)}")
    for f in (0.5, 0.25):
        print(f"Section fraction {f}", flex(fraction=f))


if __name__ == "__main__":
    main()
