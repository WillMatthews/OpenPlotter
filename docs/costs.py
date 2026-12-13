"""Recalculate parts estimates from the two primary cost worksheets."""

import csv
from decimal import Decimal
from pathlib import Path

DOCS = Path(__file__).resolve().parent
MIX = {
    "20T shaft pulley",
    "180 mm loop",
    "60T shaft pulley",
    "220 mm loop",
    "Grit surfaces",
}
MODEL = MIX | {"Guide with carriage and beam", "Guard panels feet fasteners"}


def rows(filename):
    with (DOCS / filename).open(newline="", encoding="utf8") as f:
        yield from csv.DictReader(f)


def budgets():
    items = list(rows("builds.csv"))
    stages = dict.fromkeys(["Catch", "Hand", "Control", "Sense"], Decimal(0))
    for row in rows("batch-bom.csv"):
        amount = Decimal(row["unit_gbp"]) * int(row["quantity"])
        if amount != Decimal(row["line_gbp"]):
            raise ValueError("Check batch line for " + row["item"])
        stages[row["stage"]] += amount
    if not MODEL.issubset({row["item"] for row in items}):
        raise ValueError("Build selection no longer matches the worksheet")
    for name, upgrades in [
        ("Economy", set()),
        ("Target", MIX),
        ("Modelled", MODEL),
        ("Standard", None),
    ]:
        total = sum(
            Decimal(
                row[
                    "standard_gbp"
                    if upgrades is None or row["item"] in upgrades
                    else "economy_gbp"
                ]
            )
            for row in items
        )
        running = [total]
        for stage in stages.values():
            running.append(running[-1] + stage)
        yield name, running


if __name__ == "__main__":
    print("Cumulative GBP excluding delivery, tools and filament")
    print(
        f"{'Build':12}  {'Core':>9} {'Catcher':>9} {'Magazine':>9} {'Control':>9} {'Sensing':>9}"
    )
    for label, costs in budgets():
        print(f"{label:12}  " + " ".join(f"{value:9.2f}" for value in costs))
