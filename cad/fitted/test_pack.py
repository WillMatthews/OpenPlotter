import csv
import unittest
from hashlib import sha256
from zipfile import ZipFile

from cad.fitted import pack


class Pack(unittest.TestCase):
    def test_downloads(self):
        for cut, name in [(False, "printed"), (True, "panels")]:
            with self.subTest(name=name), ZipFile(pack.HERE / (name + ".zip")) as z:
                entries = pack.files(cut)
                self.assertCountEqual(z.namelist(), [*entries, "SHA256SUMS"])
                paths = {}
                for s in z.read("SHA256SUMS").decode().splitlines():
                    digest, path = s.split("  ", 1)
                    paths[path] = digest
                self.assertEqual(set(paths), set(entries))
                for path, data in entries.items():
                    self.assertEqual(z.read(path), data, path)
                    self.assertEqual(sha256(data).hexdigest(), paths[path])

    def test_cut(self):
        data = pack.files(True)
        self.assertEqual(sum(n.endswith(".dxf") for n in data), 5)
        self.assertEqual(
            data["cut/sideL.dxf"],
            (pack.CAD / "panels/rail350-handle/sideL.dxf").read_bytes(),
        )
        rows = list(csv.DictReader(data["cut/stock.csv"].decode().splitlines()))
        self.assertEqual(
            next(r for r in rows if r["part"] == "sideL")["internal_cuts"], "8"
        )
        self.assertFalse(any(k.startswith("cut/") for k in pack.files(False)))

    def test_replacements(self):
        for name, n in [("fitted", 52), ("fitted-cut", 45)]:
            rows = pack.read(pack.PRINT / (name + ".csv"))
            parts = {r["installed_part"]: r["source_stl"] for r in rows}
            self.assertEqual(len(parts), n)
            self.assertEqual(len(rows), n)
            for side in "LR":
                self.assertNotIn("turn" + side + "2", parts)
                self.assertIn("socket" + side, parts)
            for label in ("left_cheek", "right_cheek", "lever"):
                self.assertEqual(parts[label], "release/" + label + ".stl")
            if name == "fitted":
                self.assertEqual(parts["sideL"], "release/sideL.stl")
            else:
                self.assertNotIn("sideL", parts)
                self.assertIn("buck_tab", parts)

    def test_costs(self):
        for cut, price in [(False, "285.16"), (True, "275.27")]:
            data = pack.files(cut)
            self.assertIn("£" + price, data["START.txt"].decode())
            for row in csv.DictReader(data["hardware.csv"].decode().splitlines()):
                self.assertFalse(row["applies"].startswith(("Lean", "Jig")))
            self.assertNotIn("357 × 28", data["hardware.csv"].decode())
            self.assertIn("400 × 60 × 5", data["hardware.csv"].decode())
