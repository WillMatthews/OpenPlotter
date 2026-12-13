from dataclasses import replace
from math import nan
from unittest import TestCase

from motion import vertical
from pens import Measurement, check_setter, nose_gap
from rig import assembly


class PenFit(TestCase):
    sample = Measurement(130, 1, 7.8, 8.3, 10, 27, 10)

    def test_stepped(self):
        self.assertTrue(check_setter(self.sample).val().isValid())

    def test_reject(self):
        for opts in [
            {"length": 150},
            {"rear_max": 13},
            {"tip_max": 2},
            {"nose_max": 9},
            {"lower": 11},
            {"step": 17},
            {"round_grip": False},
            {"upper": nan},
        ]:
            with self.assertRaises(ValueError):
                replace(self.sample, **opts).part()

    def test_pinch(self):
        roller = assembly()["left_pinch"][0].val()
        for d in [8, 9.6, 10.5, 11, 12]:
            barrel = vertical(-132, -9, 54.9, 15.5, d).val()
            self.assertAlmostEqual(max(0, nose_gap(d)), roller.distance(barrel))
            self.assertEqual(nose_gap(d) < 0, barrel.intersect(roller).Volume() > 0)
