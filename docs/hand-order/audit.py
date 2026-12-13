"""Offline cross-check and order ledger. GBP throughout, calculations in pence."""

import argparse
import csv
import sys
from collections import Counter
from decimal import Decimal as D
from io import StringIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DOCS = ROOT / "docs"
CAD = ROOT / "cad"
PACK = CAD / "printset"
LEAN = DOCS / "lean"
sys.path[:0] = [str(ROOT), str(LEAN), str(LEAN / "controller/parts")]
import cart
import cost as socket
from cad.printset import cost as printing
from docs.budget import compare

pence = cart.lean.pence
NAMES = ("Rail", "Lean", "Lean A1", "Lean MKS")


def check(ok, text):
    if not ok:
        raise ValueError(text)


def price(p):
    return f"{p / 100:.2f}"


def sourced(folder, url):
    if url.startswith(("http:", "https:")):
        return url
    path = (folder / url).resolve()
    check(path.exists(), path)
    return "../../" + path.relative_to(ROOT).as_posix()


def rows():
    # Compare to both the underlying original worksheets and the published ledger.
    data = [
        r
        for r in cart.read(DOCS / "budget/ledger.csv")
        if r["group"] in compare.SCENARIOS["Rail core"]
    ]
    check(
        {
            (r["group"], r["id"], int(r["qty"]), pence(r["line_gbp"]), r["basis"])
            for r in data
        }
        == {
            (g, k, n, pence(str(total)), basis)
            for g, k, _, n, _, total, basis, _ in compare.ledger()
            if g in compare.SCENARIOS["Rail core"]
        },
        "Rail ledger is stale",
    )
    result = {key: {} for key in NAMES}
    for r in data:
        code = r["id"]
        for name in NAMES:
            if (
                name == "Rail"
                or code in cart.KEEP
                or (name == "Lean MKS" and code in ("tmc", "dlc32"))
            ):
                result[name][code] = (
                    r["description"],
                    int(r["qty"]),
                    pence(r["line_gbp"]),
                    r["basis"],
                    sourced(DOCS / "budget", r["source"]),
                )
    for name in NAMES[1:]:
        net = 0
        for r in cart.read(LEAN / "parts.csv"):
            code = r["id"]
            if (
                code in cart.BEAM
                or (name != "Lean" and code == "5115-103")
                or (name == "Lean MKS" and code in ("controller", "drivers"))
            ):
                continue
            basis = r["basis"]
            qty = int(r["qty"])
            amount = qty * pence(r["unit_gbp"])
            if basis == "net":
                # Allocate the basket VAT once, including after any substitution.
                old = net
                net += amount
                amount = cart.lean.gross(net) - cart.lean.gross(old)
                basis = "listing incl estimated VAT"
            check(code not in result[name], code)
            result[name][code] = (
                r["description"],
                qty,
                amount,
                basis,
                sourced(LEAN, r["source"]),
            )
    costs = [sum(t[2] for t in inventory.values()) for inventory in result.values()]
    q = cart.quote()
    check(
        costs[:3] == [q["rail core"], q["parts"], socket.total(0)[0]],
        "price source disagreement",
    )
    check(costs == [22218, 15371, 15233, 18436], "update published comparisons")
    check(
        sum(
            t[2]
            for k, t in result["Rail"].items()
            if k.startswith("jig-") or k == "film"
        )
        == 4794,
        "jig reuse",
    )
    for name, items in result.items():

        def qty(key, selected=items):
            return selected[key][1]

        if name == "Rail":
            for key in ("pinch", "collar", "spring"):
                check(
                    qty("jig-" + key) + qty("core-" + key)
                    == (4 if key == "collar" else 2),
                    key,
                )
        else:
            check(
                [qty(k) for k in ("4609-065", "4255-038", "6001-002", "motors")]
                == [4, 4, 2, 2],
                "Lean hardware",
            )
        check(qty("brick24") == qty("buck5") == 1, name)
    bom = cart.read(LEAN / "controller/parts/bom.csv")
    unknown = [r for r in bom if r["accounted"] == "extra"]
    check(
        len(unknown) == 24 and sum(int(r["qty"]) for r in unknown) == 35,
        "A1 BOM changed",
    )
    for r in bom:
        if r not in unknown:
            check(result["Lean A1"][r["accounted"]][1] == int(r["qty"]), r)
    return result, unknown


def variants():
    manual, socketed = [
        {r["id"]: r for r in cart.read(CAD / d / "holes.csv")}
        for d in ("manual", "lean")
    ]
    check(
        len(manual) == len(socketed) == 19 and set(manual) == set(socketed),
        "hole inventory",
    )
    check(
        {k for k in manual if manual[k] != socketed[k]} == {"F1", "F2"},
        "review base differences",
    )
    hardware = cart.read(HERE / "hardware.csv")
    for row in hardware:
        check(None not in row and None not in row.values(), row)
        sourced(HERE, row["source"])
    check(
        {
            r["station"][-1]: int(r["count"])
            for r in hardware
            if r["station"].startswith("base ")
        }
        == Counter(code[0] for code in manual),
        "base fastener count",
    )
    for schedule, expected in (
        (manual, [(62, 87.5), (20, 149)]),
        (socketed, [(92.5, 220), (23.5, 178)]),
    ):
        check(
            [
                (
                    float(schedule[k]["from_left_mm"]),
                    float(schedule[k]["from_front_mm"]),
                )
                for k in ("F1", "F2")
            ]
            == expected,
            "saddle drilling changed",
        )
    for folder, pin in (
        (ROOT / "firmware", "gpio.36:low"),
        (LEAN / "controller", "gpio.34"),
    ):
        signals = [
            s.split(": ", 1)[1].strip()
            for s in (folder / "config.yaml").read_text().splitlines()
            if s.strip().startswith("limit_neg_pin:")
        ]
        check(signals == [pin], folder)
    hand = {r["installed_part"] for r in cart.read(PACK / "hand.csv")}
    changes = cart.read(CAD / "lean/print-changes.csv")
    totals = []
    for name in NAMES:
        packs = (
            ["glazing"]
            + (["lean"] if name != "Rail" else [])
            + (["socket"] if name == "Lean A1" else [])
        )
        installed = hand.copy()
        grams = D(str(printing.read("hand")[1]))
        for kind in packs:
            inventory = cart.read(PACK / (kind + ".csv"))
            keys = {r["installed_part"] for r in inventory}
            overlaps = installed & keys
            check(
                overlaps
                == {"lean": set(), "socket": {"sled"}, "glazing": {"lipL", "lipR"}}[
                    kind
                ],
                kind,
            )
            if kind != "glazing":
                check(
                    keys
                    == {
                        r["installed_part"]
                        for r in changes
                        if r["fit"] == ("both" if kind == "lean" else "socket")
                    },
                    kind,
                )
            installed.update(keys)
            usage = [
                r
                for r in cart.read(PACK / "usage-changes.csv")
                if r["bed"].startswith(kind + "-")
            ]
            check(
                Counter(r["bed"] for r in inventory)
                == {r["bed"]: int(r["parts"]) for r in usage},
                kind,
            )
            grams += sum(D(r["grams"]) for r in usage)
        totals.append((len(installed), grams))
    check([n for n, _ in totals] == [45, 51, 51, 51], totals)
    rail = cart.read(PACK / "rail350.csv")
    usage = cart.read(PACK / "usage-rail350.csv")
    check(
        Counter(r["bed"] for r in rail) == {r["bed"]: int(r["parts"]) for r in usage},
        "matched print beds",
    )
    keys = {r["installed_part"] for r in rail}
    check(
        {"home_carrier", "stopL", "stopR", "moving_seat", "sled"} <= keys
        and len(keys) == len(rail) == 44,
        "matched components",
    )
    grams = sum(D(r["grams"]) for r in usage)
    check(
        grams == D("746.14") and sum(int(r["seconds"]) for r in usage) == 270333,
        "matched print estimate",
    )
    totals[0] = (len(keys), grams)
    return totals


def delivery():
    paid = cart.POSTAGE.copy()
    # docs/lean.py includes the TMC parcel and omits Kunkune and film.
    drivers = cart.lean.quote()["known_post"] - sum(
        paid[k] for k in ("Technobots", "Pi Hut", "CPC handling")
    )
    check(drivers == 890, "driver parcel")
    rail = {k: p for k, p in paid.items() if k != "Kunkune"}
    check(
        "£7.50 UK mainland courier" in (DOCS / "grit-sourcing.md").read_text(),
        "check Emmett",
    )
    rail.update({"3DJake": drivers, "Emmett": 750})
    return [rail, paid, paid, dict(paid, **{"3DJake": drivers})]


def pen_volts(supply, current, extension, resistance):
    from sim.pen_lead import voltage

    # Keep the stock pair's drop in addition to the extension and all contacts.
    return voltage(
        extension,
        current,
        ohm_per_m=resistance,
        contacts=0.08 + 2 * 0.20 * 0.15,
        supply=supply,
    )


def render():
    check(
        [round(pen_volts(5, 0.8, 0.65, r), 3) for r in (0.0544, 0.060)]
        == [4.831, 4.826],
        "right return",
    )
    check(
        [round(pen_volts(5, 0.8, 0.75, r), 3) for r in (0.0544, 0.060, 0.095)]
        == [4.823, 4.816, 4.774],
        "check voltage screen",
    )
    inventory, extra = rows()
    table = StringIO()
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(
        [
            "build",
            "id",
            "item",
            "quoted units",
            "line GBP",
            "basis",
            "source",
            "actual GBP",
            "checked",
        ]
    )
    for (name, basket), freight, (count, grams) in zip(
        inventory.items(), delivery(), variants()
    ):

        def add(*fields, name=name):
            writer.writerow([name, *fields, "", ""])

        for code, (label, qty, amount, basis, url) in basket.items():
            add(code, label, qty, price(amount), basis, url)
        for seller, amount in freight.items():
            link = (
                "../grit-sourcing.md"
                if seller == "Emmett"
                else "../lean.md"
                if seller == "3DJake"
                else "../lean/README.md"
            )
            add(
                "parcel", seller, 1, price(amount), "illustrative separate orders", link
            )
        if name == "Lean A1":
            for row in extra:
                add(
                    row["refs"],
                    row["purchase specification"],
                    row["qty"],
                    "",
                    "quote extra",
                    "../lean/controller/parts/bom.csv",
                )
        else:
            add(
                "control gap",
                "Home switch mounting, wiring, protection and carrier parts as applicable",
                "",
                "",
                "check allowance",
                "README.md",
            )
        plastic = int(compare.money(grams * D("0.020")) * 100)
        guard = 0 if name == "Rail" else 900
        if guard:
            add(
                "glazing",
                "Increase guard allowance from £8 to £17",
                1,
                price(guard),
                "illustration",
                "../lean/README.md",
            )
        add(
            "plastic",
            f"{grams} g whole-bed proxy at £20/kg",
            1,
            price(plastic),
            "illustration",
            "../../cad/printset/README.md",
        )
        goods = sum(row[2] for row in basket.values())
        shipping = sum(freight.values())
        total = goods + shipping + plastic + guard
        expected = f"| {name} | {price(goods)} | {price(shipping)} | {price(guard + plastic)} | **{price(total)}** |"
        check(expected in (HERE / "README.md").read_text(), "update table for " + name)
        print(
            f"{name:9} £{price(goods)} parts + £{price(shipping)} carriage + £{price(guard + plastic)} cover increment and filament = £{price(total)} partial | {count} installed prints"
        )
    return table.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    path = HERE / "orders.csv"
    new = render()
    if args.write:
        path.write_text(new, encoding="utf-8")
    else:
        check(new == path.read_text(encoding="utf-8"), "orders.csv is stale")
