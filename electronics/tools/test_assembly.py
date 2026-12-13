"""Check the published parts, centroids, and fabrication layers without a CAD GUI."""

import csv
from pathlib import Path
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


class Assembly(unittest.TestCase):
    def test_centres(self):
        for name, expected in {
            "motion": {
                "U1": (40, 7.5, 90),
                "U2": (29.8, 50, 270),
                "U3": (65.5, 50, 270),
                "J1": (14.5, 64.4, 180),
            },
            "transport": {
                "J1": (68.89, 25.68, 90),
                "J2": (51.11, 25.68, 270),
                "J3": (93.2, 79.6, 180),
            },
            "angle": {"U1": (12.7, 8.89, 270)},
            "panel": {"D1": (18, 10, 180), "J1": (3.25, 10, 270)},
        }.items():
            rows = read(ROOT / name / "fab/placements.csv")
            actual = {
                r["Designator"]: tuple(
                    float(r[k].removesuffix("mm"))
                    for k in ("Mid X", "Mid Y", "Rotation")
                )
                for r in rows
            }
            for ref, point in expected.items():
                with self.subTest(name=name, ref=ref):
                    self.assertEqual(actual[ref], point)

    def test_sets(self):
        boards = list(ROOT.rglob("*.kicad_pcb"))
        self.assertGreaterEqual(len(boards), 9)
        for path in boards:
            with self.subTest(name=path.stem):
                fab = path.parent / "fab"
                refs = []
                for row in read(fab / "bom.csv"):
                    self.assertRegex(row["LCSC Part #"], "^C[0-9]+$")
                    refs.extend(r.strip() for r in row["Designator"].split(","))
                placements = read(fab / "placements.csv")
                self.assertCountEqual(refs, [row["Designator"] for row in placements])
                self.assertEqual(len(refs), len(set(refs)))
                self.assertTrue(all(row["Layer"] == "Top" for row in placements))
                with ZipFile(fab / "gerbers.zip") as gerbers:
                    self.assertIsNone(gerbers.testzip())
                    files = set(gerbers.namelist())
                    layers = [
                        "F_Cu",
                        "B_Cu",
                        "F_Mask",
                        "B_Mask",
                        "F_Paste",
                        "F_Silkscreen",
                        "B_Silkscreen",
                        "Edge_Cuts",
                    ]
                    if path.stem in ("motion", "transport"):
                        layers += ["In1_Cu", "In2_Cu"]
                    self.assertEqual(
                        files,
                        {f"{path.stem}-{l}.gbr" for l in layers}
                        | {f"{path.stem}-{s}.drl" for s in ("PTH", "NPTH")},
                    )
                for extra in (
                    "drawing.pdf",
                    "schematic.pdf",
                    "preview.png",
                    "layers.png",
                ):
                    self.assertGreater((path.parent / extra).stat().st_size, 1024)


if __name__ == "__main__":
    unittest.main()
