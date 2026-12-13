from unittest import TestCase
from unittest.mock import patch

import shapely as sh

from electronics.stencil import audit


class Gerber(TestCase):
    def setUp(self):
        p = sh.box(0, 0, 1, 1)
        self.mask = [("U1", p), ("U1", sh.box(2, 0, 3, 1))]
        self.drills = [sh.Point(1.5, 0.5).buffer(0.15)]

    def measure(self, paste):
        with patch.object(
            audit, "read", return_value=("example", self.mask, paste, self.drills)
        ):
            return audit.measure(None)

    def test_hole(self):
        self.assertAlmostEqual(self.measure(self.mask)[6], 0.35)
        self.drills.append(sh.Point(0.95, 0.5).buffer(0.15))
        with self.assertRaises(ValueError):
            self.measure(self.mask)

    def test_mask(self):
        for p in [sh.box(0, 0, 1.01, 1), sh.box(0.2, 0.2, 0.22, 0.22), self.mask[1][1]]:
            with self.assertRaises(ValueError):
                self.measure([("U1", p), self.mask[1]])

    def test_reject_draw(self):
        header = "%FSLAX46Y46*%\n%MOMM*%\n%LPD*%\n%ADD10R,0.5X1.0*%\nD10*\n%TO.C,U2*%\n"
        for line in ["X0Y0D01*", "%LPC*%", "G36*"]:
            with self.assertRaises(ValueError):
                list(audit.flashes(header + line + "\nM02*"))
        ref, p = next(audit.flashes(header + "X250000Y1000000D03*\nM02*"))
        self.assertEqual((ref, p.bounds), ("U2", (0, 0.5, 0.5, 1.5)))

    def test_current_archives(self):
        self.assertEqual(audit.report(), (audit.HERE / "clearances.csv").read_text())
