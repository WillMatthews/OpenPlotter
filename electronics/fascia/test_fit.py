"""Fast checks for the panel harness without building the whole machine."""

import unittest

from electronics.fascia import fit


class PanelHarness(unittest.TestCase):
    def test_return_changes_both_legs(self):
        for y in fit.BOWS:
            with self.subTest(y=y):
                _, _, length = fit.loom(y)
                self.assertAlmostEqual(length + fit.FASCIA, 554.03 + 2 * (y - 72), 2)

    def expect_rejection(self, name, obj, reason):
        solid = obj.val()
        with self.assertRaisesRegex(ValueError, reason):
            fit.measure({name: solid}, {name: solid.BoundingBox()}, fit.TRIAL)

    def test_bundle_edge_without_centreline_contact(self):
        self.expect_rejection(
            "intrusion", fit.block(-189, 10, 10.5, 0.1, 1, 1), "intrusion"
        )

    def test_retainer_footprint(self):
        self.expect_rejection(
            "fixture", fit.block(-186, -22, 1, 1, 1, 1), "retainer contact"
        )

    def test_shifted_plug_is_detected(self):
        self.expect_rejection(
            "motion_J7",
            fit.block(-120, 39, 10.5, 10, 9, 3.3),
            "connector discontinuity",
        )


if __name__ == "__main__":
    unittest.main()
