"""Released X2 jobs plus deliberately damaged miniature layouts."""

import unittest

import shapely as sh

from electronics.copper.bypass import inspect, path
from electronics.copper.readback import HERE, Feature, audit, features, islands, read


def pad(x, label, net="A"):
    return Feature(net, label, sh.Point(x, 0).buffer(1), "flash")


class Copper(unittest.TestCase):
    def test_archives(self):
        jobs = sorted(HERE.parent.rglob("fab/gerbers.zip"))
        self.assertEqual(len(jobs), 9)
        for job in jobs:
            with self.subTest(job=job):
                layers, plated, plain = read(job)
                groups = islands(layers, plated, plain)
                _, pads, unused = audit(groups)
                self.assertGreater(pads, 0)
                self.assertEqual(unused, 0)
                if job.parents[1].name == "motion":
                    top = layers["motion-F_Cu.gbr"]
                    self.assertEqual(len(list(inspect(top, plated))), 2)
                    ret = next(f for f in top if f.pad == "C22.2")
                    bad = Feature("GND", "", ret.shape.buffer(0.1), "zone")
                    with self.assertRaisesRegex(ValueError, "branch"):
                        list(inspect(top + [bad], plated))

    def test_open_after_drilling(self):
        a, b = pad(0, "J1.1"), pad(1.95, "J2.2")
        layers = {"F": [a, b]}
        self.assertEqual(audit(islands(layers, [], []))[0], 1)
        with self.assertRaisesRegex(ValueError, "split"):
            audit(islands(layers, [], [sh.Point(0.975, 0).buffer(0.4)]))

    def test_hole_plating(self):
        bore = sh.Point(0, 0).buffer(0.2)
        layers = {"F": [pad(0, "U1.1")], "B": [pad(0, "U2.1")]}
        self.assertEqual(audit(islands(layers, [bore], [])), (1, 2, 0))
        with self.assertRaisesRegex(ValueError, "split"):
            audit(islands(layers, [], [bore]))
        layers["B"] = [pad(0, "U2.1", "B")]
        with self.assertRaisesRegex(ValueError, "short"):
            audit(islands(layers, [bore], []))

    def test_unconnected_mounts_and_short(self):
        layers = {"F": [pad(0, "J1.MP", "N/C"), pad(4, "J1.MP", "N/C")]}
        self.assertEqual(len(islands(layers, [], [])), 2)
        layers["F"].append(pad(1, "J1.1"))
        with self.assertRaisesRegex(ValueError, "short"):
            audit(islands(layers, [], []))

    def test_disallow_zone_only_bypass(self):
        a, b = pad(0, "C1.2"), pad(3, "U1.29")
        fill = Feature("A", "", sh.box(0, 0, 3, 0.2), "zone")
        with self.assertRaisesRegex(ValueError, "direct"):
            path([a, b, fill], a.pad, b.pad, "A")

    def test_units_and_negative_image(self):
        with self.assertRaises(ValueError):
            list(features("%MOIN*%"))
        text = (
            "%FSLAX46Y46*%\n%MOMM*%\n%LPD*%\n%TF.FilePolarity,Positive*%\n%LPC*%\nM02*"
        )
        with self.assertRaisesRegex(ValueError, "LPC"):
            list(features(text))
