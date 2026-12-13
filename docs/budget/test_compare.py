"""Run from repository root via python3 -m unittest docs.budget.test_compare."""

import csv
import unittest
from decimal import Decimal as D
from xml.etree import ElementTree

from docs.budget import compare as budget


class Basket(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = budget.ledger()
        cls.sub = budget.subtotals(cls.lines)
        cls.pcb = budget.pcb()

    def test_staged_prices(self):
        old = dict(budget.costs.budgets())
        for name in ("Economy", "Modelled"):
            self.assertEqual(sum(budget.manual(name)), old[name][0])
        # Cross-check against the replaced worksheet rows, not a sum of subtotals.
        change = D("5.90") + D("17.30") + D("29.23") + D("12.60") + D("12.72")
        self.assertEqual(
            sum(self.sub["Rail core"]),
            old["Modelled"][0] - D(15 + 24 + 25 + 5 + 19) + change,
        )
        self.assertEqual(sum(self.sub["Jig"]), D("47.94"))
        self.assertEqual(sum(self.sub["Pocket assisted"]), D("432.27"))
        self.assertEqual(sum(self.sub["Pocket custom"]), D("388.50"))

    def test_shared_stock(self):
        for name in ("Rail core", "Pocket assisted", "Pocket custom"):
            basket = {
                key: qty
                for g, key, _, qty, *_ in self.lines
                if g in budget.SCENARIOS[name]
            }
            self.assertEqual(basket["jig-shaft"], 1)
            self.assertEqual(basket["jig-collar"] + basket["core-collar"], 4)
            self.assertEqual(basket["film"], 1)
            if name.startswith("Pocket"):
                self.assertEqual(basket["tube"], 2)
                self.assertEqual(basket["B and Q drawn 4 mm steel bar 1 m"], 3)
                self.assertEqual(basket["magnet"], 1)
                self.assertEqual(basket["The Pi Hut N20 298 to 1 SKU 102309"], 4)
                self.assertEqual("dlc32" in basket, name == "Pocket assisted")
                self.assertEqual("angle" in basket, name == "Pocket assisted")
                self.assertEqual("picoWH" in basket, name == "Pocket custom")

    def test_board_orders(self):
        self.assertEqual(
            self.pcb,
            {
                "installed": D("56.40"),
                "order": D("85.60"),
                "setup": D("87.39"),
                "feeders": D("113.59"),
            },
        )
        base = sum(self.sub["Pocket custom"])
        order = self.pcb["order"] + self.pcb["setup"]
        self.assertEqual(budget.money(base + order * budget.FX), D("522.01"))
        self.assertEqual(
            budget.money(base + (order + self.pcb["feeders"]) * budget.FX), D("609.67")
        )

    def test_outputs(self):
        with (budget.HERE / "ledger.csv").open(newline="") as f:
            self.assertEqual(
                list(csv.reader(f))[1:], [list(map(str, r)) for r in sorted(self.lines)]
            )
        output = budget.chart(self.sub, self.pcb, budget.FX)
        ElementTree.fromstring(output)
        self.assertEqual((budget.HERE / "baskets.svg").read_text(), output)
