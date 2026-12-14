from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from sim.run import simulate, write_dashboard


class EndToEnd(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.series = simulate(Path("examples/batch.json"))

    def test_agreement(self):
        r = self.report
        self.assertEqual(r["completed"], 3)
        self.assertAlmostEqual(
            r["events"][-1]["t_s"], r["thermal"]["duration_s"], places=4
        )
        self.assertAlmostEqual(self.series["heat"][-1][0], r["seconds"], places=4)
        self.assertEqual(len(r["failures"]), 22)
        self.assertTrue(all(f["confirmed"] == 1 for f in r["failures"]))

    def test_trace(self):
        for job, rows in zip(self.report["jobs"], self.series["traces"]):
            self.assertAlmostEqual(rows[-1][0], job["motion"]["seconds"], places=4)
            self.assertEqual(rows[-1][1:4], [2.0, 0.0, 4.0])
            self.assertTrue(any(r[-1] for r in rows))
            self.assertGreater(job["duty"]["x"], 0)
            self.assertTrue(job["sheet_fit"]["clear"])
            self.assertIn("ink_front", job["sheet_fit"]["minima"])
            self.assertLess(job["duty"]["x"], 1)

    def test_page_filename_is_data(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.html"
            write_dashboard(
                path, dict(self.report, probe="</script><div>"), self.series
            )
            html = path.read_text()
            self.assertEqual(html.count("</script>"), 1)
            self.assertNotIn("/*DATA*/", html)
            self.assertIn(r"\u003c/script>", html)
