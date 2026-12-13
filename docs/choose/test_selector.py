"""Keep cost cards and exports consistent with the source worksheets."""

import unittest

from docs.choose import build


class Selector(unittest.TestCase):
    def test_options(self):
        data = build.options()
        self.assertEqual(
            [b["cost"] for b in data["options"]], [4794, 17714, 22218, 43227, 58903]
        )
        self.assertEqual(data["feeder"], 8766)
        for b in data["options"]:
            for line in b["rows"]:
                self.assertTrue(line["url"].startswith("https://"))
                self.assertGreater(line["cost"], 0)
                self.assertNotIn(line["label"][0], "=+-@")

    def test_power(self):
        board = build.options()["options"][-1]
        labels = {r["label"] for r in board["rows"]}
        self.assertTrue(
            {"DC supply and distribution", "Manual restart circuit on perfboard"}
            <= labels
        )
        self.assertFalse(any("DFR1025" in x or "GST60" in x for x in labels))

    def test_subset(self):
        for kind in ("hand", "pocket"):
            original = build.cost.read(kind)
            reduced = build.cost.read(kind + "-cut")
            self.assertLess(reduced[0], original[0] - 50)
            self.assertLess(reduced[1], original[1] - 500)

    def test_current(self):
        self.assertEqual(build.render(), (build.HERE / "choose.html").read_text())
