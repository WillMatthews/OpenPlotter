"""Bundle local pictures and validated purchasing rows in a single offline file."""

import base64
import json
import sys
from decimal import Decimal as D
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent
ROOT = DOCS.parent
sys.path.insert(0, str(ROOT))
from docs.budget import compare as c

sys.path.insert(0, str(DOCS / "lean"))
import cart

from cad.printset import cost
from electronics.power import power

WEB = "https://github.com/WillMatthews/OpenPlotter/blob/main/"


def link(base, name):
    if name.startswith(("https://", "http://")):
        return name
    path = (base / name).resolve()
    if path.is_dir():
        path = path / "README.md"
    if not path.exists():
        raise ValueError(path)
    return WEB + quote(path.relative_to(ROOT).as_posix())


def picture(name):
    path = DOCS / name
    return (
        "data:image/"
        + ("jpeg" if path.suffix == ".jpg" else "svg+xml")
        + ";base64,"
        + base64.b64encode(path.read_bytes()).decode()
    )


def row(label, qty, amount, basis, url):
    return {
        "label": label,
        "qty": qty,
        "cost": int(c.money(D(str(amount))) * 100),
        "basis": basis,
        "url": url,
    }


def options():
    prices = cart.read(DOCS / "budget/ledger.csv")
    if {x["id"]: D(x["line_gbp"]) for x in prices} != {
        item[1]: item[5] for item in c.ledger()
    }:
        raise ValueError("ledger outdated")

    def original(groups, keep=None, omit=()):
        return [
            row(
                r["description"],
                r["qty"],
                r["line_gbp"],
                r["basis"],
                link(DOCS / "budget", r["source"]),
            )
            for r in prices
            if r["group"] in groups
            and (keep is None or r["id"] in keep)
            and r["id"] not in omit
        ]

    compact = original(c.SCENARIOS["Rail core"], cart.KEEP)
    net = 0
    for r in cart.read(DOCS / "lean/parts.csv"):
        if r["id"] in cart.BEAM:
            continue
        amount = int(r["qty"]) * cart.lean.pence(r["unit_gbp"])
        key = r["basis"]
        if key == "net":
            # Split the basket VAT to the penny without rounding each item twice.
            net += amount
            amount = cart.lean.gross(net) - cart.lean.gross(net - amount)
            key = "incl. VAT"
        compact.append(
            row(
                r["description"],
                r["qty"],
                D(amount) / 100,
                key,
                link(DOCS / "lean", r["source"]),
            )
        )
    if sum(r["cost"] for r in compact) != cart.quote()["parts"]:
        raise ValueError("lean subtotal")
    compact.append(
        row(
            "Known carriage and handling",
            1,
            D(cart.quote()["known carriage"]) / 100,
            "partial",
            link(DOCS, "lean"),
        )
    )
    custom = original(
        c.SCENARIOS["Pocket custom"], omit=("brick12", "c13", "regulator")
    )
    for k, title in (
        ("distribution", "DC supply and distribution"),
        ("supervisor", "Manual restart circuit on perfboard"),
    ):
        custom.append(
            row(
                title,
                1,
                power.cost(True, k)["estimate_GBP"],
                "estimate",
                link(ROOT, "electronics/power"),
            )
        )
    quote = c.pcb()
    base = quote["order"] + quote["setup"]
    custom.append(
        row(
            f"Nine assembly jobs · ${base} parts and setup",
            1,
            c.money(c.FX * base),
            "partial",
            link(ROOT, "electronics/order"),
        )
    )
    items = []

    def add(name, photo, desc, folder, rows, expected, pack=""):
        cost = sum(r["cost"] for r in rows)
        if cost != expected:
            raise ValueError((name, cost))
        items.append(
            {
                "name": name,
                "photo": picture(photo),
                "desc": desc,
                "url": link(DOCS, folder),
                "rows": rows,
                "cost": cost,
                "pack": pack,
            }
        )

    add(
        "Grip jig",
        "hardware/grit.jpg",
        "Test one wheel before buying a machine. Includes a reusable shaft.",
        "jig.md",
        original({"jig"}),
        4794,
    )
    add(
        "Lean",
        "lean/rail.svg",
        "Hand feed with a 400 mm rail, printed ends and prototype board. Includes £23.43 known carriage.",
        "lean",
        compact,
        17714,
    )
    add(
        "Rail",
        "hardware/rail.jpg",
        "Hand feed with a 350 mm guide, 3:1 drive, MKS controller and smoked window.",
        "../cad/manual",
        original(c.SCENARIOS["Rail core"]),
        22218,
        "hand",
    )
    add(
        "Pocket",
        "hardware/feed.jpg",
        "Top feed and sewn pocket with bought modules. The three lifts still need an operator.",
        "fabric.md",
        original(c.SCENARIOS["Pocket assisted"]),
        43227,
        "pocket",
    )
    add(
        "Custom",
        "hardware/feedback.jpg",
        "Pocket with 19 boards and revised external power. Includes setup. PCB fabrication and further assembly fees are open.",
        "../electronics/installed",
        custom,
        58916,
    )
    return {
        "options": items,
        "feeder": int(
            (c.money((base + quote["feeders"]) * c.FX) - c.money(base * c.FX)) * 100
        ),
    }


def render():
    data = options()
    data["print"] = {
        n: cost.read(n) for n in ("hand", "hand-cut", "pocket", "pocket-cut")
    }
    return (
        (HERE / "template.html")
        .read_text()
        .replace(
            "__BASKETS__", json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
        )
    )


if __name__ == "__main__":
    (HERE / "choose.html").write_text(render())
