"""Fast calibration checks. Use OPENPLOTTER_CROWN_FULL=1 for CAD export checks."""

import math
import os
import unittest
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

import crown
import jig
import release
import rig


class Crown(unittest.TestCase):
    def test_slot_and_height(self):
        for direct in (False, True):
            for i in range(1620, 1681):
                c = crown.setting(i / 100, direct)
                self.assertAlmostEqual(c["shaft_z"] + i / 200, rig.NIP)
                span = math.hypot(c["shaft_z"] - rig.MOTOR_Z, c["motor_y"])
                self.assertAlmostEqual(
                    2 * span + 40 if direct else rig.belt_length(span),
                    180 if direct else 220,
                )
                self.assertGreater(c["slot_reserve"], 1.1)
                self.assertGreater(c["release_web"], 1.2)
                self.assertLess(abs(c["motor_dy"]), 0.062)

    def test_limits(self):
        for value in (16.1999, 16.801, math.nan, math.inf):
            with self.assertRaises(ValueError):
                crown.setting(value)
        for values, err in [
            ((0.3, 0.1, 0.2, 0.2), 0.02),
            ((0.1, math.nan, 0.1, 0.1), 0),
            ((0.1, 0.2, 0.1, 0.2), -0.01),
        ]:
            with self.assertRaises(ValueError):
                crown.assess(values, err)
        self.assertTrue(crown.assess((0.12, 0.22, 0.18, 0.28), 0.02)[2])
        self.assertFalse(crown.assess((0.12, 0.22, 0.18, 0.28), 0.021)[2])

    def test_pinch_drop(self):
        bounds = (0.18, 0.22, 0.19, 0.21)
        self.assertTrue(crown.assess(bounds, 0.02, 0.04)[2])
        self.assertFalse(crown.assess(bounds, 0.02, 0.07)[2])
        with self.assertRaises(ValueError):
            crown.assess(bounds, 0.02, -0.01)

    def test_bridge(self):
        items = jig.assembly(lift=8)
        del items["scrap"]
        crown.verify(items, crown.gauge(0))
        plain = rig.assembly(lift=4)
        for side in (-rig.TRACK, rig.TRACK):
            crown.verify(plain, crown.gauge(side))

    @unittest.skipUnless(os.getenv("OPENPLOTTER_CROWN_FULL") == "1", "released grip")
    def test_release_bridge(self):
        parts = release.combined(release.frame(), release.TRAVEL)
        del parts["sheet"]
        for x in (-rig.TRACK, rig.TRACK):
            crown.verify(parts, crown.gauge(x))

    def test_zero_change(self):
        for sign in (-1, 1):
            p = rig.side(sign > 0)
            if sign < 0:
                p = p.mirror("YZ")
            fitted = crown.cheek(p, 171 * sign, rig.SHAFT_Z)
            self.assertFalse(p.cut(fitted).solids().vals())
            self.assertAlmostEqual(p.val().Volume(), fitted.val().Volume())

    @unittest.skipUnless(
        os.getenv("OPENPLOTTER_CROWN_FULL") == "1", "full installation"
    )
    def test_critical_poses(self):
        root = Path(__file__).resolve().parents[1]
        build = run_path(str(root / "electronics/installed/build.py"))
        with TemporaryDirectory() as dest:
            for pose in ("draw", "registered", "handoff", "eject"):
                items = build["shelf"].build(**build["integration"].POSES[pose])
                if pose == "eject":
                    del items["sheet"]
                mech, boards, reserved = build["build"](items)
                for prefix, extra in [
                    ("board", build["flat"](boards)),
                    ("reservation", reserved),
                    ("optics", build["PAPER"]["paths"]()),
                ]:
                    mech.update(
                        {prefix + "_" + k: (p, None, None) for k, p in extra.items()}
                    )
                for od in crown.LIMITS:
                    kit = crown.adjust(mech, od)
                    crown.verify(mech, kit)
                    if pose == "draw":
                        crown.export(kit, Path(dest) / str(od))
                    print(f"{pose} {od} mm, {len(mech)} shapes", flush=True)

    @unittest.skipUnless(
        os.getenv("OPENPLOTTER_CROWN_FULL") == "1", "extended jig and M1"
    )
    def test_extremes(self):
        with TemporaryDirectory() as dest:
            for direct in (False, True):
                for lift in (0, 4, 8):
                    items = rig.assembly(lift=lift, economy=direct)
                    items["paper"] = (
                        rig.block(0, 0, rig.NIP + 0.05, 297, 210, 0.1),
                        "white",
                        None,
                    )
                    for od in crown.LIMITS:
                        kit = crown.adjust(items, od)
                        crown.verify(items, kit)
                        if lift == 0:
                            crown.export(kit, Path(dest) / f"drive-{direct}-{od}")
            for gap, lift in [(0, 0), (9, 8)]:
                items = jig.assembly(gap=gap, lift=lift)
                for od in crown.LIMITS:
                    kit = crown.adjust(items, od)
                    centre = crown.setting(od)["shaft_z"]
                    for angle in (0, 90, 180, 270):
                        turned = kit.copy()
                        for name in ("wheel", "clamp", "clamp_head", "clamp_nut"):
                            p, t, b = kit[name]
                            turned[name] = (
                                p.rotate((0, 0, centre), (1, 0, centre), angle),
                                t,
                                b,
                            )
                        crown.verify(items, turned)
                    if lift == 0:
                        crown.export(kit, Path(dest) / f"jig-{od}")


if __name__ == "__main__":
    unittest.main()
