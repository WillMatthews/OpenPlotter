import unittest
from decimal import Decimal
from io import StringIO

from firmware.tracking import evaluate


def sample(last):
    return StringIO(
        "cycle,left_mm,right_mm\n"
        + "".join(f"{n},0.1,-0.1\n" for n in range(0, 200, 20))
        + last
    )


class TestTracking(unittest.TestCase):
    def test_opposing_drift(self):
        self.assertEqual(
            evaluate(sample("200,-0.1,0.1")),
            (Decimal("0.2"), Decimal("0.2"), Decimal("0.4")),
        )

    def test_incomplete_log(self):
        for last in ["", "180,0,0", "200,,0", "200,NaN,0", "200,0,Inf"]:
            with self.assertRaises(ValueError):
                evaluate(sample(last))
