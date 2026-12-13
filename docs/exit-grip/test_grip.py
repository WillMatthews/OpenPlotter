import csv
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import grip as g


class Grip(unittest.TestCase):
    def test_known_mass(self):
        self.assertAlmostEqual(3.25 * g.G, 31.8716125)
        low, high = g.runner(53, 34)
        self.assertAlmostEqual(low, 322.246519)
        self.assertAlmostEqual(high, 343.036617)
        for values in ((0, 34), (10, 97), (10, 99, 3), (40, -2)):
            with self.assertRaises(ValueError):
                g.runner(*values)

    def test_drag_reverses(self):
        r = g.assess(12, 0.4, 2.4, 0.2, 60, 0.6)
        self.assertAlmostEqual(r[0] - r[2], 2 * r[1])
        self.assertAlmostEqual(r[3], 36.598752)
        self.assertAlmostEqual(r[4], 22.2, delta=0.1)
        self.assertEqual(r[5], "candidate")
        self.assertEqual(g.assess(0.5, 0.4, 2.4, 0.2, 60, 0.6)[5], "no contrast")
        self.assertEqual(g.assess(15, 0.4, 6.5, 0.2, 60, 0.6)[5], "reject")

    def test_working_range(self):
        self.assertAlmostEqual(g.runner(46, 40)[0], 252.62, places=2)
        self.assertAlmostEqual(g.runner(60, 40)[1], 353.04, places=2)

    def test_uncertainty(self):
        ref = (12, 0.4, 2.4, 0.2, 60, 0.6)
        for i, value in enumerate((11, 0.6, 3, 1, 150, 1)):
            changed = list(ref)
            changed[i] = value
            self.assertLess(g.assess(*changed)[4], g.assess(*ref)[4])
        for i, value in enumerate((float("nan"), -1, 0, 0, -1, 0.3)):
            changed = list(ref)
            changed[i] = value
            with self.assertRaises(ValueError):
                g.assess(*changed)

    def test_pairs(self):
        with (g.HERE / "examples.csv").open() as stream:
            rows = list(csv.reader(stream))
        with TemporaryDirectory() as d, redirect_stdout(StringIO()) as out:
            path = Path(d) / "test.csv"

            def run(entries):
                with path.open("w") as stream:
                    csv.writer(stream).writerows(entries)
                g.report(path)

            with self.assertRaises(ValueError):
                run(rows[:2])
            with self.assertRaises(ValueError):
                run(rows[:1])
            run(rows)
            self.assertEqual(out.getvalue().count("both candidate"), 1)
            self.assertEqual(out.getvalue().count("reject pair"), 4)
            poor = rows[1][:]
            poor[2] = "0.1"
            run(rows[:3] + [poor])
            self.assertEqual(out.getvalue().count("reject pair"), 5)
            # Both passes in isolation, yet a sticky phase can coincide with
            # the earlier weak tread. Pool adverse observations.
            heavy = rows[1][:]
            heavy[2], heavy[4] = "15", "3.5"
            run(rows[:3] + [heavy])
            self.assertEqual(out.getvalue().count("reject pair"), 6)


if __name__ == "__main__":
    unittest.main()
