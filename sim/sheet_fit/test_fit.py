"""Independent contact geometry, adverse loading and sampling checks."""

from dataclasses import replace
from math import atan, cos, sin
from unittest import TestCase, mock

import numpy as np

from sim import mechanics as m
from sim.sheet_fit.model import Load, inspect, margins

IDEAL = m.CASES["reference"]


def stroke(*steps):
    rows = np.zeros((10, len(steps)))
    rows[0] = np.arange(len(steps))
    rows[1] = 132
    rows[2] = steps
    return rows


class Coverage(TestCase):
    def test_nominal_endpoints(self):
        samples = stroke(0, 195, 0)
        r = inspect(samples, IDEAL, np.ones(3, bool))
        self.assertTrue(r["clear"])
        self.assertAlmostEqual(r["minima"]["ink_front"]["mm"], 2.75)
        self.assertAlmostEqual(r["minima"]["right_rear"]["mm"], 3, delta=0.003)
        self.assertEqual(r["minima"]["left_side"]["mm"], 1.5)

    def test_return_and_traction_do_not_imply_coverage(self):
        samples = stroke(0, 195, 0)
        # Effective wheel diameter 16.8 with a hypothetical 2 mm contact depth.
        cfg = replace(IDEAL, diameter_error=0.2)
        self.assertTrue(m.shuttles(cfg)["tracking_ok"])
        report, positions = m.trace(samples, cfg)
        self.assertTrue(report["valid_grip"])
        result = inspect(samples, cfg, positions[-1], Load(patch_depth=2))
        self.assertFalse(result["clear"])
        self.assertEqual(result["first_touch"]["feed_mm"], 195)
        self.assertTrue(
            inspect(samples, cfg, positions[-1], Load(patch_depth=2))["minima"][
                "left_rear"
            ]["mm"]
            < 0
        )
        self.assertTrue(inspect(samples, cfg, positions[-1])["clear"])

    def test_rigid_corner_projection(self):
        load = Load(left=197.7, right=198.1, offset=0.22, patch_depth=1.2)
        pose = m.pose(np.array([2, 47]), np.array([0, 165]), m.CASES["mismatch"])
        _, _, cx, cy, angle, *_ = pose
        phi = atan(0.4 / 240)
        values = margins(pose, load)
        for label, sign in (("left", -1), ("right", 1)):
            corners = []
            for x in (sign * 143 - 4, sign * 143 + 4):
                for y in (-0.6, 0.6):
                    a = angle[-1]
                    u = cx[-1] + x * cos(a) - y * sin(a)
                    v = cy[-1] + x * sin(a) + y * cos(a)
                    corners.append(
                        (
                            (u - 0.22) * cos(phi) + v * sin(phi),
                            (197.9 - v) * cos(phi) + u * sin(phi),
                        )
                    )
            self.assertAlmostEqual(
                values[label + "_side"][-1], 148.5 - max(abs(x) for x, _ in corners)
            )
            self.assertAlmostEqual(
                values[label + "_rear"][-1], min(y for _, y in corners)
            )
            self.assertAlmostEqual(
                values[label + "_front"][-1], 210 - max(y for _, y in corners)
            )

    def test_offset_sign_and_contact(self):
        for offset, key in ((0.5, "left_side"), (-0.5, "right_side")):
            r = inspect(
                stroke(0), IDEAL, np.array([False]), Load(width=295, offset=offset)
            )
            self.assertEqual(r["first_touch"]["edge"], key)
            self.assertEqual(r["minima"][key]["mm"], 0)
            self.assertNotIn("ink_front", r["minima"])

    def test_only_mark_with_pen_down(self):
        cfg = Load(length=208, pen_radius=1.1)
        r = inspect(stroke(0, 5), IDEAL, np.array([False, True]), cfg)
        self.assertTrue(r["clear"])
        r = inspect(stroke(0, 5), IDEAL, np.array([True, False]), cfg)
        self.assertEqual(r["first_touch"]["edge"], "ink_front")

    def test_invalid_data(self):
        for opts in (
            {"width": 0},
            {"length": float("nan")},
            {"offset": float("inf")},
            {"patch_depth": -1},
            {"pen_radius": -1},
        ):
            with self.assertRaises(ValueError):
                Load(**opts)
        with self.assertRaises(ValueError):
            inspect(stroke(0), IDEAL, np.array([1.0]))

    def test_short_slip_at_cycle_43(self):
        real = m.sheet

        def slip(x, y, cfg):
            tx, ty, skew, centre = real(x, y, cfg)
            # Left moves by 0.32 for exactly four returns, then recovers.
            centre[86:94] += 0.16
            skew[86:94] -= 0.32
            return tx, ty, skew, centre

        with mock.patch.object(m, "sheet", slip):
            result = m.shuttles(IDEAL)
        self.assertFalse(result["tracking_ok"])
        self.assertEqual(result["left_spread_mm"], 0.32)
        self.assertEqual(result["right_spread_mm"], 0)


class GuideSweep(TestCase):
    @classmethod
    def setUpClass(cls):
        from sim.sheet_fit import study

        cls.study = study
        cls.poses = study.profiles()

    def test_stress_rows(self):
        import csv

        rows = self.study.sweep(self.poses)
        self.assertEqual(
            self.study.figure(rows), (self.study.HERE / "guide.svg").read_text()
        )
        with (self.study.HERE / "guide.csv").open() as stream:
            self.assertEqual(
                list(csv.DictReader(stream)),
                [{k: str(v) for k, v in r.items()} for r in rows],
            )

    def test_sorting_stock(self):
        screen = self.study.screen
        self.assertFalse(screen(self.poses, 296, 297)["clear"])
        self.assertTrue(screen(self.poses, 296, 296)["clear"])
        self.assertFalse(screen(self.poses, 296, 296, extra=0.4)["clear"])
        for args in ((297, 296), (294, 297), (297, 297, -0.5)):
            with self.assertRaises(ValueError):
                screen(self.poses, *args)

    def test_convergence(self):
        coarse = self.study.sweep(self.poses)
        fine = self.study.sweep(self.study.profiles(0.005))
        for a, b in zip(coarse, fine):
            self.assertLess(abs(a["margin"] - b["margin"]), 0.001)
            self.assertEqual(a["clear"], b["clear"])

    def test_offline_calculator(self):
        import json
        import shutil
        import subprocess

        page = self.study.calculator(self.poses)
        self.assertEqual(page, (self.study.HERE / "fit.html").read_text())
        if not shutil.which("node"):
            self.skipTest("Node required for the browser calculation")
        script = page.split("<script id=math>")[1].split("</script>")[0]
        script += """
const assert=require("node:assert/strict");
for(const args of [[297,296,0,0],[295,296,.1,0],[296,297,0,-1],[296,299,.1,0],[NaN,296,0,0]]){
 assert.equal(evaluate(...args,"all"),null);
}
let rows=[];
for(const profile of ["reference","trial","mismatch","all"]){
 for(const [lo,hi,u,x] of [[295,295,0,0],[296,297,0,0],[297,297,0,0],[296.7,297.1,.05,.16]]){
   const r=evaluate(lo,hi,u,x,profile);
   assert.equal(r.gap>0,r.limit>r.shift);
   rows.push([profile,lo-u,hi+u,x,r]);
 }
}
console.log(JSON.stringify(rows));
"""
        rows = json.loads(subprocess.check_output(["node", "-e", script]))
        for profile, lo, hi, extra, result in rows:
            poses = self.poses if profile == "all" else {profile: self.poses[profile]}
            full = self.study.screen(poses, lo, hi, extra)
            self.assertEqual(result["size"], full["guide"])
            self.assertAlmostEqual(result["gap"], full["margin"], delta=0.0000051)
