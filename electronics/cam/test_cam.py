"""Nominal geometry, uncertainty and adversarial switch logs."""

import math
import unittest
from io import StringIO

from . import calibrate as c
from . import fit as f


def sweep(offset_l=0, offset_r=0, hysteresis=0.20):
    yield ",".join(c.FIELDS)
    for i in range(1201):
        a = (600 - abs(600 - i)) / 20
        trigger = 7.75 + (hysteresis if i > 600 else 0)
        row = (
            i * 20,
            a,
            int(f.height(a, offset_l) <= trigger),
            a,
            int(f.height(a, offset_r) <= trigger),
        )
        yield ",".join(map(str, row))


class Detector(unittest.TestCase):
    def test_model(self):
        for n in range(601):
            a = n / 20
            y, z = f.release.toe(a)
            self.assertAlmostEqual(c.angle(y - f.release.Y, z - f.release.Z), a)
            self.assertGreater(f.height(a, -f.TRIM), 6.8)
            if a < 24.9:
                self.assertEqual(f.height(a), 8.5)
            self.assertEqual(a >= 28.5, f.height(a) <= 7.75)
        self.assertAlmostEqual(f.height(28.5), 7.75)
        self.assertGreater(f.height(26), 8.30)
        self.assertLess(f.height(30), 7.4)
        self.assertFalse(f.release.release_state(18, 30)["clearance_screen"])
        self.assertEqual((f.height(18) <= 7.75, f.height(30) <= 7.75), (False, True))
        # A stop can be too short for the new contact even past the crest.
        self.assertTrue(f.release.release_state(27, 30)["clearance_screen"])
        self.assertGreater(f.height(27), 7.75)
        self.assertGreater(f.height(30, f.TRIM), 7.75)

    def test_clocking(self):
        values = c.check(c.read(sweep(0.03, -0.03)), 0.12)
        self.assertLess(values["left"][1][0], 28)
        self.assertGreater(values["left"][0][0], values["right"][0][0])
        for l, r, h in ((0.2, 0, 0.1), (0, -0.25, 0.1), (0, 0, 0.65)):
            with self.assertRaises(ValueError):
                c.check(c.read(sweep(l, r, h)))

    def test_bad_log(self):
        for t, col, value in [
            (599, 2, "0"),
            (620, 4, "0"),
            (600, 1, "30.7"),
            (555, 1, "nan"),
            (508, 0, "20000"),
            (550, 2, "True"),
        ]:
            log = list(sweep())
            row = log[t].split(",")
            row[col] = value
            log[t] = ",".join(row)
            with self.assertRaises(ValueError):
                c.check(c.read(StringIO("\n".join(log))))
        with self.assertRaises(ValueError):
            c.check(c.read([]))
        with self.assertRaises(ValueError):
            c.angle(8, 22)

    def test_hysteresis_and_torque(self):
        # 0.08 mm late/early setting, 0.35 mm measured return differential.
        self.assertGreater(f.height(26.5, -0.08), 7.75 + 0.35)
        self.assertGreater(f.height(28.1, -0.08), 7.75)
        self.assertLess(f.height(28.9, 0.08), 7.75)
        d = math.radians(30 - f.MAKE)
        torque = 0.35 * (14 + 4 * math.sin(d)) / math.cos(d) ** 2
        self.assertLess(torque, 5)

    def test_local_contact_history(self):
        from electronics.limits.check import simulate
        from firmware.transport_io import POCKET_EXPANDER

        self.assertEqual(POCKET_EXPANDER[8:10], ("cam_left_locked", "cam_right_locked"))
        for jam in ("", "left", "right"):
            closed = {"left": False, "right": False}

            def physical(rig, jam=jam, closed=closed):
                if "grit" not in rig.actuators:
                    return
                target, since = rig.actuators["grit"]
                a = min(30, 30 * (rig.now - since) / 1600)
                if target == "down":
                    a = 0 if rig.unit.state == "support" else 30 - a
                for side, offset in [("left", 0.035), ("right", -0.025)]:
                    local = min(a, 27) if side == jam else a
                    closed[side] = f.height(local, offset) <= (
                        7.95 if closed[side] else 7.75
                    )
                    rig.frame[f"cam_{side}_locked"] = closed[side]

            result = simulate(inject=physical, durations={"grit": 1600})
            states = {s: t for t, s in result.transitions}
            if jam:
                self.assertNotIn("unindex", states)
                self.assertEqual(result.unit.state, "held")
                self.assertFalse(result.unit.intents())
            else:
                self.assertEqual(result.unit.completed, 1)
                self.assertGreater(states["unindex"] - states["load_release"], 1524)
