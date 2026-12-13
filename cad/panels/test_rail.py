"""Cross-check cut files and print manifests for one cabinet."""

import csv
import unittest
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PRINT = HERE.parent / "printset"


def rows(file):
    with file.open() as f:
        return list(csv.DictReader(f))


class Rail(unittest.TestCase):
    def test_stock(self):
        stock = rows(HERE / "rail350/stock.csv")
        self.assertEqual(
            {r["part"]: int(r["stock_mm"]) for r in stock},
            {"front": 4, "roof": 4, "back": 4, "sideL": 5, "sideR": 5},
        )
        cuts = {r["part"]: int(r["internal_cuts"]) for r in stock}
        self.assertEqual(cuts["sideR"], 5)
        self.assertEqual(
            int(rows(HERE / "rail350-handle/stock.csv")[0]["internal_cuts"]),
            cuts["sideL"] + 2,
        )

    def test_archive(self):
        files = {r["part"] + ".dxf" for r in rows(HERE / "rail350/stock.csv")} | {
            "stock.csv"
        }
        with ZipFile(HERE / "rail350.zip") as z:
            self.assertCountEqual(z.namelist(), files | {"lever-option/sideL.dxf"})
            for f in files:
                self.assertEqual(z.read(f), (HERE / "rail350" / f).read_bytes())
            self.assertEqual(
                z.read("lever-option/sideL.dxf"),
                (HERE / "rail350-handle/sideL.dxf").read_bytes(),
            )

    def test_prints(self):
        def meshes(kind):
            return {
                r["installed_part"]: r["source_stl"]
                for r in rows(PRINT / (kind + ".csv"))
            }

        parts = meshes("rail350")
        for name in ("front", "roof", "side", "back"):
            for end in "LR":
                parts.pop(name + end)
        parts["buck_tab"] = "../panels/buck_tab.stl"
        self.assertEqual(parts, meshes("rail350-cut"))
        self.assertEqual(len(parts), 37)

    def test_estimates(self):
        def totals(kind, column):
            return sum(
                float(r[column]) for r in rows(PRINT / ("usage-" + kind + ".csv"))
            )

        for column, target in [("seconds", 177650), ("grams", 494.69)]:
            self.assertAlmostEqual(
                totals("rail350", column) - totals("rail350-cut", column), target
            )
