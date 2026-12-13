"""Run python3 -m unittest discover -s docs/lean from the repository root."""

import unittest
from xml.etree import ElementTree

import cart
import draw


class Basket(unittest.TestCase):
    def test_reconcile(self):
        q = cart.quote()
        self.assertEqual(q["rail core"], 22218)
        self.assertEqual(q["rail core"] - q["removed"], q["retained"])
        self.assertEqual(q["all listed"] + q["allowances"] + q["variants"], q["parts"])
        self.assertEqual(q["parts"], 15371)
        self.assertEqual(q["subtotal"], 17714)

    def test_pack_sizes_and_sources(self):
        rows = cart.read(cart.HERE / "parts.csv")
        values = cart.entries(rows, cart.OLD_TECH | cart.EXTRAS)
        for code, (p, q, minimum) in cart.lean.TECHNOBOTS.items():
            self.assertEqual(values[code], p * max(q, minimum))
        for code, count in {
            "4609-065": 4,
            "4255-038": 4,
            "6001-002": 2,
            "drivers": 2,
            "motors": 2,
        }.items():
            self.assertEqual([int(r["qty"]) for r in rows if r["id"] == code], [count])
        for wrong in [rows[:-1], rows + rows[:1]]:
            with self.assertRaises(ValueError):
                cart.entries(wrong, cart.OLD_TECH | cart.EXTRAS)

    def test_no_delivery_credit(self):
        self.assertEqual(cart.quote(beam=True)["parts"], 16429)
        self.assertEqual(cart.quote(beam=True, own_motors=True)["parts"], 14029)
        self.assertEqual(cart.quote(offcuts=True)["parts"], 14771)
        self.assertEqual(cart.quote(offcuts=True, extra=123)["subtotal"], 17237)
        self.assertEqual(cart.quote(offcuts=True, own_motors=True)["subtotal"], 14714)
        with self.assertRaises(ValueError):
            cart.quote(extra=-1)

    def test_illustration(self):
        svg = draw.draw()
        ElementTree.fromstring(svg)
        self.assertEqual((cart.HERE / "rail.svg").read_text(), svg)

    def test_bending(self):
        estimate = cart.flex()
        self.assertAlmostEqual(estimate["sag"], 0.02174, 4)
        self.assertAlmostEqual(estimate["tip_roll"], 0.01117, 4)
        self.assertAlmostEqual(cart.flex(fraction=0.25)["sag"], 2 * estimate["sag"])
        with self.assertRaises(ValueError):
            cart.flex(fraction=0)
