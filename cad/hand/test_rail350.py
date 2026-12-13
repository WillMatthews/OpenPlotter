"""Check the hand machine's interchangeable pieces, fit margins and power budget."""

import csv
import sys
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad"))

from glazing import model as glass
from hand import model, power
from pen_wire import wire
from printset.selection import kit


class Rail(unittest.TestCase):
    def test_sizing(self):
        route = power.leads()
        self.assertAlmostEqual(sum(route.values()), 764.093, places=3)
        self.assertLess(route["return"], 221)
        self.assertLessEqual(sum(route.values()) - route["stock"], 650)
        self.assertAlmostEqual(route["flex"], wire.d.length(-132))
        self.assertAlmostEqual(route["flex"], wire.d.length(130))

    def test_losses(self):
        kw = {"extension_m": 0.65, "extension_resistance": 0.0544, "source": 5}
        self.assertAlmostEqual(wire.supply(**kw), 4.831424)
        self.assertLess(wire.supply(**kw, current=1), 4.8)
        self.assertLess(wire.supply(**kw, contact=0.13), 4.8)
        self.assertLess(wire.supply(**dict(kw, source=4.95)), 4.8)
        self.assertLess(wire.supply(**dict(kw, extension_resistance=0.095)), 4.8)

    def test_right_lip(self):
        part = glass.parts()["lipR"][0]
        tail = wire.wire(power.TAIL, 6, 3.8).val()
        self.assertGreater(tail.intersect(part.val()).Volume(), 30)
        self.assertAlmostEqual(
            part.cut(wire.post(*power.BORE, 87, 101, 4)).val().distance(tail),
            2.1,
            places=4,
        )

    def test_stationary_return(self):
        from case import incline
        from rig import block

        blank = incline(block(89.85, -140.5, -2, 179.3, 11, 4))
        tail = wire.wire(power.TAIL, 6, 3.8).val()
        self.assertGreater(tail.intersect(wire.d.guide(39, 179.5).val()).Volume(), 1)
        part = model.sill("R", blank)
        self.assertEqual(len(part.solids().vals()), 1)
        self.assertAlmostEqual(part.val().distance(tail), 0.25, places=4)

    def test_branch(self):
        branch = wire.wire(power.FEED, 6, 3.8).val()
        self.assertAlmostEqual(branch.BoundingBox().ymin + 36, 0.35, places=4)
        self.assertGreater(
            branch.intersect(wire.box(128, 148, -35, -23, 0, 18).val()).Volume(), 50
        )
        self.assertEqual(
            branch.intersect(wire.box(128, 148, -35, -23, 18, 52).val()).Volume(), 0
        )

    def test_manifest(self):
        pack = ROOT / "cad/printset"
        source = kit("rail350")
        self.assertEqual(len(source), 44)
        with (pack / "rail350.csv").open() as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows), len(source))
        self.assertEqual(
            {r["installed_part"]: r["source_stl"] for r in rows},
            {k: v + ".stl" for k, v in source.items()},
        )
        self.assertEqual(source["adapter"], "motion/collar_10")
        for key in ("carriage", "key0", "key1", "key2", "fasciaR", "apronL", "bridge"):
            self.assertNotIn(key, source)
        with ZipFile(pack / "rail350.zip") as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.read("rail350.csv"), (pack / "rail350.csv").read_bytes())
            beds = {r["bed"] for r in rows}
            self.assertEqual(beds | {"rail350.csv"}, set(z.namelist()))
        with (pack / "usage-rail350.csv").open() as fh:
            self.assertEqual({r["bed"] for r in csv.DictReader(fh)}, beds)
