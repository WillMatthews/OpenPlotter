"""Price a delivered set of the extra parts rows in the lean basket."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cart import HERE, lean, quote, read


def total(extras, **opts):
    if type(extras) != int or extras < 0:
        raise ValueError("Enter board and extras in pence")
    row = next(r for r in read(HERE / "parts.csv") if r["id"] == "5115-103")
    credit = lean.gross(lean.pence(row["unit_gbp"]) * int(row["qty"]))
    q = quote(**opts)
    return q["parts"] - credit + extras, q["subtotal"] - credit + extras


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "extras", type=lean.pence, help="Total GBP incl VAT and incremental carriage"
    )
    args = p.parse_args()
    for name, options in [
        ("ends", {}),
        ("offcuts", {"offcuts": True}),
        ("offcuts and motors", {"offcuts": True, "own_motors": True}),
        ("beam and motors", {"beam": True, "own_motors": True}),
    ]:
        goods, delivered = total(args.extras, **options)
        print(
            f"{name}: £{lean.gbp(goods)} + existing carriage = £{lean.gbp(delivered)}"
        )
