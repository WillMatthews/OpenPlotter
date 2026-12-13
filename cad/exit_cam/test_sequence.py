from unittest import TestCase

from cad.exit_cam.sequence import trial


class ExitTiming(TestCase):
    def test_complete(self):
        for span in (560, 1020):
            result = trial(span)
            self.assertEqual(result["complete"], 1)
            self.assertEqual(result["feed_mm"], 0)

    def test_early_contact(self):
        result = trial(1240)
        self.assertLess(result["up_ms"], 1200)
        self.assertLess(result["end_mm"], 5)
        self.assertIn("timeout", trial(1500)["hold"])

    def test_drop_interlocks(self):
        self.assertIn("drop before release", trial(1020, delay=-20)["hold"])
        self.assertIn("lower_exit: timeout", trial(1020, stuck=True)["hold"])

    def test_far_end(self):
        bad = trial(1020, weak_end=60)
        self.assertEqual(bad["complete"], 1)
        self.assertLess(bad["end_mm"], 1.2)
        fixed = trial(1020, weak_end=60, series=True)
        self.assertIn("raise_exit: timeout", fixed["hold"])
        self.assertEqual(trial(1020, series=True)["complete"], 1)
        self.assertEqual(
            trial(1020, weak_end=60, series=True, short=True)["complete"], 1
        )

    def test_contact_cannot_prove_load(self):
        result = trial(1020, jam=0.2, series=True)
        self.assertEqual(result["feed_mm"], 0.2)
        self.assertEqual(result["complete"], 1)
