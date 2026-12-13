import tempfile
import unittest
from pathlib import Path

import climate as c

BASE = Path(__file__).parent


class Climate(unittest.TestCase):
    def test_fitted_cycle(self):
        self.assertAlmostEqual(c.moisture(50), 0.05044, places=4)
        self.assertAlmostEqual(
            c.screen(50, 60)["free_mm"]["frame_y_change"], 0.39114249
        )
        self.assertAlmostEqual(
            c.screen(50, 60, "short")["free_mm"]["frame_x_change"], 0.54325346
        )
        self.assertEqual(c.strain(55, 55, "CD"), 0)
        self.assertEqual(c.strain(45, 55, "CD"), -c.strain(55, 45, "CD"))
        for r in (0, 24, 86, float("nan")):
            with self.assertRaises(ValueError):
                c.moisture(r)

    def test_reference(self):
        s = c.screen(50, 60)
        f = s["free_mm"]
        self.assertAlmostEqual(
            s["new_frame_stale_grid_mm"]["y"] * f["grid_y_span"] / 150, 180
        )
        r = c.restore(180 + f["frame_y_change"], 150, f["grid_y_span"], 0.04, 0.02)
        self.assertAlmostEqual(r["estimate_mm"], 180)
        self.assertTrue(r["low_mm"] < 180 < r["high_mm"])
        with self.assertRaises(ValueError):
            c.restore(180, 150, 0, 1, 1)

    def test_anchor(self):
        s = c.screen(50, 60)
        self.assertAlmostEqual(s["witness_if_fixed_at_nip_mm"], -0.312914)
        u = s["travel_change_if_strain_occurs_mm"]
        self.assertAlmostEqual(
            u["after_motion_at_minus27"] - u["before_motion_at_153"],
            s["free_mm"]["frame_y_change"],
        )
        r = c.split(0.1 - 0.001 * 44, 0.1 - 0.001 * 144)
        self.assertAlmostEqual(r["strain"], 0.001)
        self.assertAlmostEqual(r["intercept_mm"], 0.1)

    def test_travel(self):
        p = BASE / "synthetic.csv"
        r = c.travel(p, 0.02)["runs"]
        self.assertEqual(r["opposed"]["left"]["out_error"]["comparison"], "outside")
        self.assertEqual(r["opposed"]["right"]["back_error"]["comparison"], "outside")
        self.assertAlmostEqual(r["common"]["left"]["back_error"]["mm"], 0.28)
        self.assertAlmostEqual(r["common"]["right"]["closure"]["mm"], -0.01)
        self.assertEqual(r["common"]["left"]["closure"]["comparison"], "within")
        self.assertEqual(
            c.travel(p)["runs"]["common"]["left"]["closure"]["comparison"], "unverified"
        )
        self.assertEqual(c.compare(0.20, 0.02), "unresolved")
        self.assertEqual(c.compare(-0.16, 0.02), "within")
        with self.assertRaises(ValueError):
            c.travel(p, 0)

    def test_bad_data(self):
        text = (BASE / "synthetic.csv").read_text()
        for bad in (
            text.replace("out", "back"),
            text.replace("181.30", "nan"),
            text.replace("181.30", "-181"),
            text.replace("opposed", "common"),
            text.replace("1.01", "1.01,0"),
            text.strip().rsplit("\n", 1)[0],
        ):
            with tempfile.TemporaryDirectory() as tmp:
                p = Path(tmp) / "bad.csv"
                p.write_text(bad)
                with self.assertRaises(ValueError):
                    c.travel(p)


if __name__ == "__main__":
    unittest.main()
