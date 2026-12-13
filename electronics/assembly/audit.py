"""Reconcile BOM, CPL, native pad vectors and public catalogue data offline."""

import argparse
import csv
import re
import sys
from collections import Counter
from decimal import Decimal
from math import atan2, degrees
from pathlib import Path

HERE = Path(__file__).resolve().parent
HAND = {"motion": 1, "panel": 1}
POCKET = HAND | {
    "transport": 1,
    "angle": 4,
    "mux": 1,
    "paper-reflect": 5,
    "paper-analog": 1,
    "paper-rx": 2,
    "paper-tx": 3,
}


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def keyed(path, column):
    rows = read(path)
    index = {row[column]: row for row in rows}
    if len(rows) != len(index):
        raise ValueError(f"duplicate {column} in {path}")
    return index


def fmt(value):
    return f"${value:.2f}"


def get_axis(fp):
    pts = {}
    for pad in fp.Pads():
        pt = pad.GetPosition()
        pts.setdefault(pad.GetNumber(), (pt.x, pt.y))
    x1, y1 = pts["1"]
    x2, y2 = pts["2"]
    angle = degrees(atan2(y1 - y2, x2 - x1))
    if abs(angle - round(angle / 90) * 90) > 0.1:
        raise ValueError("unexpected native pin direction")
    return round(angle / 90) * 90 % 360


def audit(catalogue, geometry=True):
    if geometry:
        import pcbnew
    boards = {p.parents[1].name: p.parents[1] for p in HERE.parent.rglob("fab/bom.csv")}
    if boards.keys() != POCKET.keys():
        raise ValueError("Unexpected board list")
    quantities = {}
    report = []
    offsets = {}
    for board in POCKET:
        root = boards[board]
        fab = root / "fab"
        placement = keyed(fab / "placements.csv", "Designator")
        if geometry:
            layout = pcbnew.LoadBoard(str(root / (board + ".kicad_pcb")))
            footprints = {
                fp.GetReference(): fp
                for fp in layout.GetFootprints()
                if not fp.IsExcludedFromBOM()
            }
            if placement.keys() != footprints.keys():
                raise ValueError(board + " unexpected placement references")
        counts = Counter()
        for row in read(fab / "bom.csv"):
            code = row["LCSC Part #"]
            comp = catalogue[code]
            if row["Comment"] != comp["mpn"]:
                raise ValueError(
                    f"{board} {code} MPN mismatch {row['Comment']} and {comp['mpn']}"
                )
            for key in row["Designator"].split(","):
                ref = key.strip()
                p = placement.pop(ref)
                if p["Layer"] != "Top":
                    raise ValueError(board + " unexpected side " + ref)
                counts[code] += 1
                if geometry:
                    fp = footprints[ref]
                    if (
                        fp.IsFlipped()
                        or row["Footprint"] != fp.GetFPIDAsString().split(":")[-1]
                    ):
                        raise ValueError(f"{board} {ref} footprint mismatch")
                    axis = get_axis(fp)
                    kicad = round(fp.GetOrientationDegrees()) % 360
                    placed = int(p["Rotation"]) % 360
                    native = (axis - kicad) % 360
                    correction = (native - int(comp["axis_ccw"])) % 360
                    symmetric = (
                        bool(re.match(r"[RC]_[01]", row["Footprint"]))
                        or code == "C231329"
                    )
                    period = 180 if symmetric else 360
                    if (kicad + correction - placed) % period:
                        raise ValueError(
                            f"{board}/{ref} {code} observed {placed}, expected {(kicad + correction) % 360}"
                        )
                    offset = (placed - kicad) % 360
                    if offsets.setdefault(code, offset) != offset:
                        raise ValueError("inconsistent corrections " + code)
                    report.append(
                        [
                            board,
                            ref,
                            code,
                            comp["mpn"],
                            row["Footprint"],
                            comp["vendor_pins"],
                            comp["axis_ccw"],
                            native,
                            kicad,
                            placed,
                            period,
                        ]
                    )
        if placement:
            raise ValueError(board + " placement without BOM")
        quantities[board] = counts
    if set(catalogue) != set().union(*quantities.values()):
        raise ValueError("stale catalogue entries")
    return quantities, report, offsets


def total(quantities, machines):
    return sum(
        (
            Counter({c: n * factor for c, n in quantities[b].items()})
            for b, factor in machines.items()
        ),
        Counter(),
    )


def price(parts, cat):
    return sum((n * Decimal(cat[c]["usd"]) for c, n in parts.items()), Decimal(0))


def table(quantities, cat, offsets):
    hand = total(quantities, HAND)
    pocket = total(quantities, POCKET)
    lines = [
        "# Board parts at a glance",
        "",
        "Generated by [audit.py](audit.py) from the published BOMs and [catalogue snapshot](catalogue.csv). Compare the [individual placement checks](placements.csv) and [scope and costs](README.md).",
        "",
        "## One machine of each type, priced separately",
        "",
        "| Board | Hand | Pocket | Fitted parts per PCB | Manual parts¹ | Extended codes² | Parts per PCB |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, count in quantities.items():
        manual = sum(n for c, n in count.items() if cat[c]["method"] == "manualWeld")
        extended = sum(cat[c]["library"] == "expand" for c in count)
        dest = ("paper/" if name.startswith("paper-") else "") + name
        lines.append(
            f"| [{name}](../{dest}/fab/) | {HAND.get(name, 0)} | {POCKET[name]} | {sum(count.values())} | {manual} | {extended} | {fmt(price(count, cat))} |"
        )
    lines += [
        "",
        "¹ Components classed as manual assembly, each potentially several pins. ² Distinct extended catalogue IDs per board design, including manual parts.",
        "",
        "| Machine | PCBs | Placements | Codes | Catalogue parts only |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, counts, parts in (("Hand-fed", HAND, hand), ("Pocket", POCKET, pocket)):
        lines.append(
            f"| {name} | {sum(counts.values())} | {sum(parts.values())} | {len(parts)} | {fmt(price(parts, cat))} |"
        )
    lines += [
        "",
        "## Part-by-part cross-check",
        "",
        "Quantities count installed parts. USD is the catalogue initial unit price. Each code opens the supplier page. The angle links to the public land pattern and gives the applied counterclockwise correction from KiCad in degrees. Presale and overseas are separate catalogue counts. Never add them.",
        "",
        "| Code | MPN | Hand | Pocket | USD each | Presale | Overseas | CPL Δ |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for c in sorted(pocket, key=lambda c: -pocket[c] * Decimal(cat[c]["usd"])):
        row = cat[c]
        angle = offsets[c]
        if angle > 180:
            angle -= 360
        lines.append(
            f"| [{c}]({row['jlc']}) | `{row['mpn']}` | {hand[c]} | {pocket[c]} | {row['usd']} | {row['presale']} | {row['overseas']} | [{angle}°]({row['easyeda']}) |"
        )
    return "\n".join(lines) + "\n"


def figure(quantities, cat):
    # Each distinct design is treated as one order for the illustrative setup counts.
    def metrics(machine):
        pairs = {b: max(2, n) for b, n in machine.items()}
        extended = sum(
            cat[c]["method"] == "smtWeld" and cat[c]["library"] == "expand"
            for b in machine
            for c in quantities[b]
        )
        return [
            price(total(quantities, machine), cat),
            price(total(quantities, pairs), cat),
            len(machine) * Decimal("9.71"),
            extended * Decimal("3.07"),
        ]

    hand, pocket = metrics(HAND), metrics(POCKET)
    scale = 680 / float(max(*hand, *pocket))
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 540" width="1180" height="540">',
        "<title>Catalogue parts and indicative assembly fees in US dollars</title>",
        "<desc>Two alternative quantities for the parts, and separate examples of setup and feeder fees.</desc>",
        '<rect width="1180" height="540" rx="12" fill="#f7f5ee"/>',
        "<style>text{font:19px sans-serif;fill:#20394b}.h{font:bold 25px sans-serif}.n{font:bold 19px monospace}.s{font:17px sans-serif}</style>",
        '<text x="38" y="49" class="h">Assembly planning   /   USD</text>',
        '<rect x="728" y="30" width="23" height="18" fill="#188377"/><text x="760" y="47">Hand-fed</text>',
        '<rect x="944" y="30" width="23" height="18" fill="#355774"/><text x="976" y="47">Pocket</text>',
        '<path d="M38 76H1142M38 288H1142" stroke="#9daeb1"/>',
    ]
    for idx, (label, hint) in enumerate(
        [
            ("Installed parts", "Actual machine quantities"),
            ("Parts with spare boards", "At least two of each design"),
            ("Setup and stencils", "One job per design"),
            ("Potential feeder charges", "All extended SMT entries"),
        ]
    ):
        y = [107, 202, 317, 412][idx]
        svg.append(
            f'<text x="38" y="{y + 17}">{label}</text><text x="38" y="{y + 42}" class="s">{hint}</text>'
        )
        for values, colour, dy in ((hand, "#188377", 0), (pocket, "#355774", 29)):
            value = values[idx]
            width = float(value) * scale
            svg.append(
                f'<rect x="325" y="{y + dy}" width="{width:.1f}" height="22" fill="{colour}" rx="3"/><text class="n" x="{336 + width:.1f}" y="{y + dy + 18}">{fmt(value)}</text>'
            )
    svg.append(
        '<text x="38" y="511" class="s">The first two rows are alternative parts scenarios. Fees assume Economic service eligibility. Bare boards and delivery excluded.</text></svg>'
    )
    return "\n".join(svg) + "\n"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--catalogue", type=Path, default=HERE / "catalogue.csv")
    cli.add_argument(
        "--quantities", action="store_true", help="omit KiCad checks and print TSV"
    )
    cli.add_argument(
        "--write",
        action="store_true",
        help="regenerate the markdown and placement reports",
    )
    cli.add_argument("--hand", type=int, default=1)
    cli.add_argument("--pocket", type=int, default=1)
    cli.add_argument(
        "--pairs",
        action="store_true",
        help="plan at least two PCBs of each selected type",
    )
    args = cli.parse_args()
    log = sys.stderr if args.quantities else sys.stdout
    if min(args.hand, args.pocket) < 0 or args.quantities and args.write:
        cli.error("Use non-negative counts. Regeneration needs full native checks.")
    cat = keyed(args.catalogue, "code")
    q, checks, offsets = audit(cat, not args.quantities)
    units = Counter(
        {
            b: args.hand * HAND.get(b, 0) + args.pocket * factor
            for b, factor in POCKET.items()
        }
    )
    if args.pairs:
        units = Counter({b: max(2, n) for b, n in units.items() if n})
    basket = total(q, units)
    if args.quantities:
        print("LCSC\tMPN\tQty\tUSD parts")
        for c, n in sorted(basket.items()):
            print(c, cat[c]["mpn"], n, n * Decimal(cat[c]["usd"]), sep="\t")
    if args.write:
        (HERE / "costs.svg").write_text(figure(q, cat))
        (HERE / "parts.md").write_text(table(q, cat, offsets))
        with (HERE / "placements.csv").open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(
                [
                    "board",
                    "reference",
                    "code",
                    "mpn",
                    "footprint",
                    "vendor_pins",
                    "vendor_axis",
                    "native_axis",
                    "kicad_angle",
                    "cpl_angle",
                    "period",
                ]
            )
            writer.writerows(checks)
    for label, machine in [("Hand-fed", HAND), ("Pocket", POCKET), ("Selected", units)]:
        counts = total(q, machine)
        print(
            f"{label}: {sum(machine.values())} boards, {sum(counts.values())} placements, {len(counts)} codes, {fmt(price(counts, cat))} catalogue parts",
            file=log,
        )
    for c, n in basket.items():
        if (
            n + 1 >= min(int(cat[c]["presale"]), int(cat[c]["overseas"]))
            or cat[c]["availability"] != "InStock"
        ):
            print(
                "Review supply",
                c,
                cat[c]["mpn"],
                "need",
                n,
                "presale",
                cat[c]["presale"],
                "overseas",
                cat[c]["overseas"],
                file=log,
            )
    if checks:
        print(len(checks), "CPL rotations checked")


if __name__ == "__main__":
    main()
