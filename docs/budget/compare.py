"""Compare the UK trial baskets and quote-sensitive PCB costs. No network."""

import argparse
import csv
import sys
from collections import Counter
from decimal import ROUND_HALF_UP
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from docs import costs, lean
from electronics.assembly import audit

PENNY = D(".01")
FX = D("0.83505") / D("1.0820")  # ECB, 11 December 2026, GBP/USD
SCENARIOS = {
    "Jig": {"jig"},
    "Rail core": {"jig", "core", "module"},
    "Pocket assisted": {"jig", "core", "module", "pocket", "assisted"},
    "Pocket custom": {"jig", "core", "pocket", "custom"},
}


def money(x):
    return x.quantize(PENNY, rounding=ROUND_HALF_UP)


def ledger():
    items = {}

    def add(group, key, desc, n, p, basis, source):
        if key in items or basis not in {"listing", "allowance"} or n <= 0 or D(p) <= 0:
            raise ValueError(key)
        items[key] = (group, key, desc, n, D(p), D(p) * n, basis, source)

    for r in costs.rows("budget/inputs.csv"):
        add(
            r["group"],
            r["id"],
            r["description"],
            int(r["qty"]),
            r["unit_gbp"],
            r["basis"],
            r["source"],
        )

    # Match each original M1 row by name. Move the second nip out of the jig.
    m1 = {r["part"]: r for r in costs.rows("m1-bom.csv")}

    def split(key, part, n):
        r = m1[part]
        total = int(r["quantity"])
        if n > total:
            raise ValueError(part)
        for g, count in (("jig", n), ("core", total - n)):
            if count:
                add(
                    g,
                    g + "-" + key,
                    part,
                    count,
                    r["unit_gbp"],
                    r["price_basis"],
                    r["source"] or "../m1-bom.csv",
                )

    split("shaft", "8 x 400 mm shaft pair", 1)
    split("608", "608-2RS 8 x 22 x 7", 2)
    split("collar", "8 x 16 x 8 shaft collar", 3)
    split("pinch", "4 x 11 x 16 pinch wheel", 1)
    split("spring", "Matched extension springs", 1)
    split("screws", "Fasteners spacers hooks and shims", 1)

    sheet = lean.baseline()
    for r in costs.rows("builds.csv"):
        key = r["group"], r["item"]
        if (
            not sheet[key]
            or key in lean.REPLACE
            and key[1]
            not in {
                "60T shaft pulley",
                "220 mm loop",
                "20T motor pulley",
                "Guide with carriage and beam",
                "GT2 drive",
            }
        ):
            continue
        if key[1] in {"Pinch wheels", "Springs", "Fasteners and shims"}:
            continue
        if key[1] == "Guide with carriage and beam":
            if sheet[key] != 4302:
                raise ValueError("review rail kit and beam price split")
            add(
                "core",
                "rail",
                "350 rail with blocks",
                1,
                "33.02",
                "listing",
                r["source"],
            )
            add("core", "beam", "400 mm beam", 1, "10", "allowance", "../builds.csv")
            continue
        g = "module" if key[0] == "Control" else "core"
        basis = "listing" if key[0] == "Y" and r["source"] else "allowance"
        add(
            g,
            "-".join(key),
            key[1],
            1,
            D(sheet[key]) / 100,
            basis,
            r["source"] or "../builds.csv",
        )

    batch = {r["item"]: r for r in costs.rows("batch-bom.csv")}
    for group, key, qty, desc in [
        (
            "pocket",
            "B and Q drawn 4 mm steel bar 1 m",
            3,
            "Smooth pocket rods and exit cam",
        ),
        ("pocket", "Simply Bearings EPDM 16 mm ID x 2 mm section", 20, ""),
        ("pocket", "Magazine sheet stock and springs", 1, ""),
        (
            "pocket",
            "Feed bushes retainers and mounting hardware",
            1,
            "Pickup and separator hardware only",
        ),
        ("pocket", "RS 582-040 EPDM 12 mm ID x 2 mm section bag of ten", 1, ""),
        ("pocket", "Free pinch wheels 4 x 11 x 16 mm pair", 1, "Free exit wheels pair"),
        ("pocket", "The Pi Hut N20 298 to 1 SKU 102309", 4, ""),
        ("assisted", "Adafruit DRV8833 ADA3297", 2, ""),
        ("assisted", "Pico W SC0918", 1, ""),
        (
            "assisted",
            "Drive adapters and accessory wiring",
            1,
            "Transport wiring and connectors",
        ),
        (
            "custom",
            "The Pi Hut roller lever switch 103574",
            10,
            "Home and index plus eight end switches - price proxy",
        ),
    ]:
        r = batch[key]
        basis = (
            "allowance" if "allowance" in r["basis"] or group == "custom" else "listing"
        )
        add(
            group,
            key,
            desc or key,
            qty,
            r["unit_gbp"],
            basis,
            r["source"] or "../batch-bom.csv",
        )
    return list(items.values())


def pcb():
    cat = audit.keyed(audit.HERE / "catalogue.csv", "code")
    counts, _, _ = audit.audit(cat, False)
    installed = audit.POCKET
    order = {key: max(qty, 2) for key, qty in installed.items()}
    feeders = sum(
        cat[c]["method"] != "manualWeld" and cat[c]["library"] == "expand"
        for b in order
        for c in counts[b]
    )
    return {
        "installed": money(audit.price(audit.total(counts, installed), cat)),
        "order": money(audit.price(audit.total(counts, order), cat)),
        "setup": len(order) * D("9.71"),
        "feeders": feeders * D("3.07"),
    }


def subtotals(lines):
    result = {}
    for name, selection in SCENARIOS.items():
        subtotal = Counter()
        for g, _, _, _, _, amount, basis, _ in lines:
            if g in selection:
                subtotal[basis] += amount
        result[name] = (subtotal["listing"], subtotal["allowance"])
    return result


def manual(column):
    """Classify the original comparisons, leaving allowances with supplier links provisional."""
    old = dict(costs.budgets())[column][0]
    listings = D(0)
    for r in costs.rows("builds.csv"):
        if (
            r["group"] == "Y"
            and r["source"]
            and not r["basis_and_quantity"].startswith("Allowance")
        ):
            listings += D(
                r[
                    "standard_gbp"
                    if column == "Modelled" and r["item"] in costs.MODEL
                    else "economy_gbp"
                ]
            )
    if column == "Modelled":
        listings += D("33.02")
    return listings, old - listings


def chart(subt, board, fx):
    """Chart the UK basket and the two additional PCBA scenarios."""
    rows = {
        "Hand jig": subt["Jig"],
        "Old economy": manual("Economy"),
        "Old rail": manual("Modelled"),
        "Rail core": subt["Rail core"],
        "Assisted pocket": subt["Pocket assisted"],
        "Custom pocket": subt["Pocket custom"],
    }
    colours = ["#0e7476", "#e5ac53", "#58649d", "url(#fees)"]
    start, scale = 218, 1.16
    svg = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="594" viewBox="0 0 1080 594" role="img" aria-labelledby="title desc">
<title id="title">One-machine budget comparison in pounds</title>
<desc id="desc">Separate trial builds. The custom pocket includes minimum assembly quantities, setup and possible feeder charges. The text table lists original currencies.</desc>
<defs><pattern id="fees" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#d9dcec"/><path stroke="#58649d" stroke-width="2" d="M-2 2L2-2M0 8L8 0M6 10L10 6"/></pattern></defs>
<style>
text{font:18px 'DejaVu Sans',sans-serif;fill:#183546}
.sub{font-size:15px}.bold{font-weight:bold}.h{font-size:31px;font-weight:bold}
</style>
<rect width="1080" height="594" fill="#f1f3ef"/>
<rect width="1080" height="90" fill="#183546"/>
<text x="28" y="45" class="h" style="fill:white">From a hand jig to the fabric pocket</text>
<text x="28" y="72" style="fill:white">One machine per row   /   partial estimates in GBP   /   13 December 2026</text>
<rect x="22" y="108" width="1036" height="410" rx="10" fill="white"/>"""
    ]
    for x, c, label in zip(
        (42, 216, 411, 776),
        colours,
        (
            "Listed parts",
            "Allowances",
            "Board order parts + setup + stencil",
            "Possible feeder charges",
        ),
    ):
        svg.append(
            f'<rect x="{x}" y="130" width="25" height="15" rx="2" fill="{c}"/><text class="sub" x="{x + 35}" y="143">{label}</text>'
        )
    for value in range(0, 601, 100):
        x = start + scale * value
        svg.append(
            f'<path d="M{x} 190V472" stroke="#d2dcdd"/><text class="sub" x="{x}" y="182" text-anchor="middle">£{value}</text>'
        )
    for index, (label, values) in enumerate(rows.items()):
        y = 197 + index * 48
        x = start
        svg.append(f'<text x="43" y="{y + 20}" class="bold">{label}</text>')
        if label == "Custom pocket":
            values = (
                *values,
                (board["order"] + board["setup"]) * fx,
                board["feeders"] * fx,
            )
        for cost, c in zip(values, colours):
            width = float(cost) * scale
            svg.append(
                f'<rect x="{x:.2f}" y="{y}" width="{width:.2f}" height="29" fill="{c}"/>'
            )
            x += width
        svg.append(
            f'<text x="{x + 10:.1f}" y="{y + 21}" class="bold">£{money(sum(values))}</text>'
        )
        if label == "Custom pocket":
            x -= float(values[-1]) * scale
            svg.append(
                f'<path d="M{x} {y + 29}v12h-32" stroke="#58649d" fill="none"/><text x="{x - 38:.1f}" y="{y + 47}" text-anchor="end" class="sub">£{money(sum(values[:-1]))} before possible feeder charges</text>'
            )
    svg.append("""<text x="30" y="550" class="bold">Still to price</text>
<text x="179" y="550">Bare PCBs, remaining assembly, delivery, protection, hardware gaps and tests</text>
<text x="30" y="577" class="sub">ECB reference rates, 11 Dec 2026   •   Both pocket options use hand-operated lifts. Automation is a separate trial.</text></svg>""")
    return "\n".join(svg) + "\n"


def run(fx, write=False, quote=None, extra=D(0)):
    old = dict(costs.budgets())
    for key, amount in old.items():
        print(key, "legacy GBP manual", amount[0], "wing stack", amount[-1])
    print("Lean original GBP", lean.gbp(lean.quote()["parts"]))
    lines = ledger()
    subt = subtotals(lines)
    for key, (listings, allow) in (
        {"Economy old": manual("Economy"), "Rail old": manual("Modelled")} | subt
    ).items():
        print(key, "GBP", listings, "+", allow, "=", money(listings + allow))
    board = pcb()
    print("USD", board)
    base = sum(subt["Pocket custom"])
    for key, total in (
        ("installed", board["installed"]),
        ("order+setup", board["order"] + board["setup"]),
        ("plus feeders", board["order"] + board["setup"] + board["feeders"]),
    ):
        print(key, "GBP", base, "+ USD", total, "=> GBP", money(base + total * fx))
    if quote is not None:
        print(
            "Custom with replacement assembly quote and extras, GBP",
            money(base + quote * fx + extra),
        )
    if write:
        (HERE / "baskets.svg").write_text(chart(subt, board, fx), encoding="utf8")
        with (HERE / "ledger.csv").open("w", newline="") as f:
            out = csv.writer(f, lineterminator="\n")
            out.writerow(
                [
                    "group",
                    "id",
                    "description",
                    "qty",
                    "unit_gbp",
                    "line_gbp",
                    "basis",
                    "source",
                ]
            )
            out.writerows(sorted(lines))
    return subt, board


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument(
        "--assembly-usd",
        type=D,
        help="replace PCB components and all service estimates with one complete USD quote",
    )
    parser.add_argument(
        "--extra-gbp",
        type=D,
        default=D(0),
        help="extra costs outside the PCB quote and the GBP basket",
    )

    parser.add_argument("--gbp-per-usd", type=D, default=FX)
    args = parser.parse_args()
    if not args.gbp_per_usd.is_finite() or args.gbp_per_usd <= 0:
        parser.error("expected positive exchange rate")
    if args.write and args.gbp_per_usd != FX:
        parser.error("use the published exchange rate for generated files")
    if args.extra_gbp and args.assembly_usd is None:
        parser.error("--extra-gbp requires a PCB quote")
    if any(
        not d.is_finite() or d < 0
        for d in (args.assembly_usd, args.extra_gbp)
        if d is not None
    ):
        parser.error("expected a finite non-negative quote and extras")
    run(args.gbp_per_usd, args.write, args.assembly_usd, args.extra_gbp)
