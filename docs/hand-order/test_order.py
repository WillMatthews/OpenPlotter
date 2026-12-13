"""The allowance card must still match the shared source baskets and print packs."""

import unittest

import audit


class Order(unittest.TestCase):
    def test_current(self):
        self.assertEqual(
            audit.render(), (audit.HERE / "orders.csv").read_text(encoding="utf8")
        )
