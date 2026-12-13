"""Independent audits of the saved KiCad board, firmware map and assembly data."""

import csv
import os
import sys
import unittest
from pathlib import Path
from zipfile import ZipFile

import pcbnew as k

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parents[1]))
from firmware.transport_io import EXPANDER, GPIO, POCKET_EXPANDER, POCKET_GPIO


class Hardware(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board = k.LoadBoard(str(BASE / "transport.kicad_pcb"))
        cls.items = {f.GetReference(): f for f in cls.board.GetFootprints()}
        cls.pads = {
            (ref, p.GetNumber()): p for ref, f in cls.items.items() for p in f.Pads()
        }

    def net(self, ref, num):
        return self.pads[ref, str(num)].GetNetname().lstrip("/")

    def row(self, ref, expected):
        for i, n in enumerate(expected.split(), 1):
            if n == "NC":
                self.assertTrue(self.net(ref, i).startswith("unconnected-"), (ref, i))
            else:
                self.assertEqual(self.net(ref, i), n, (ref, i))

    def test_pico(self):
        # Physical pins 1..40, in order, USB towards board front.
        self.row(
            "J1",
            "PICK NC GND SEPARATE NC RELAY NC GND EXIT NC LIFT_R LIFT_E GND WING_L WING_R GRIP ENABLE GND FLT_A FLT_B",
        )
        self.row(
            "J2",
            "EDGE_L EDGE_R GND EXIT_BEAM DROP SDA SCL GND INDEX NC THICK PAD GND AT_RELAY NC V3V3 NC GND VSYS NC",
        )
        self.assertEqual(
            [GPIO[n] for n in (0, 2, 4, 6)], ["picker", "separator", "relay", "exit"]
        )
        self.assertEqual(
            [GPIO[n] for n in range(8, 16)],
            [
                "relay_lift",
                "exit_lift",
                "left_wing",
                "right_wing",
                "grit_cam",
                "bridge_enable",
                "drive_a_ok",
                "drive_b_ok",
            ],
        )
        self.assertEqual(
            [GPIO[n] for n in (16, 17, 18, 19, 20, 21, 22, 26, 27, 28)],
            [
                "edge_left",
                "edge_right",
                "exit_beam",
                "drop",
                "sda",
                "scl",
                "index",
                "thickness",
                "pad",
                "at_relay",
            ],
        )
        self.assertEqual(POCKET_GPIO[10], "seat")
        self.row("J7", "GND V3V3 SEAT_DT SEAT_CLK")
        self.row("R4", "SEAT_DT WING_L")
        self.row("R5", "SEAT_CLK WING_R")
        self.assertAlmostEqual(
            k.ToMM(
                self.pads["J1", "1"].GetPosition().x
                - self.pads["J2", "20"].GetPosition().x
            ),
            17.78,
        )

    def test_switches_and_sensors(self):
        self.row(
            "U1",
            "NC GND GND STOCK R_UP R_DOWN E_UP E_DOWN LEFT_OP LEFT_CL STOP_OK GND RIGHT_OP RIGHT_CL GL_UP GL_DOWN GR_UP GR_DOWN SPARE16 SPARE17 GND SCL SDA V3V3",
        )
        for ref, signal in (("R50", "SPARE16"), ("R51", "SPARE17")):
            self.row(ref, signal + " V3V3")
            self.assertEqual(self.items[ref].GetValue(), "10k")
        self.assertEqual(
            EXPANDER[:14],
            (
                "stock",
                "relay_up",
                "relay_down",
                "exit_up",
                "exit_down",
                "left_open",
                "left_closed",
                "stop_ok",
                "right_open",
                "right_closed",
                "grit_left_up",
                "grit_left_down",
                "grit_right_up",
                "grit_right_down",
            ),
        )
        self.assertEqual(POCKET_EXPANDER[5:7], ("pocket_fitted", "stack_clear"))
        self.row("J5", "GND V3V3 SDA SCL")
        self.row("J6", "GND V3V3 ADC_IN")
        self.row("R3", "ADC_IN THICK")
        self.row("C6", "THICK GND")
        self.row("J10", "GND LEFT_OP LEFT_CL")
        self.row("J14", "GND STOP_OK")
        for j in range(8, 23):
            self.assertEqual(self.net("J" + str(j), 1), "GND")
        signals = ["STOCK", "EDGE_L", "EDGE_R", "EXIT_BEAM", "DROP", "PAD", "AT_RELAY"]
        for j, n in enumerate(signals, 16):
            self.row("J" + str(j), "GND V3V3 " + n)
        biased = {
            self.net(ref, 2)
            for ref, p in self.items.items()
            if ref.startswith("R")
            and p.GetValue() == "10k"
            and self.net(ref, 1) == "V3V3"
        }
        self.assertEqual(
            biased,
            set(
                signals
                + [
                    "INDEX",
                    "R_UP",
                    "R_DOWN",
                    "E_UP",
                    "E_DOWN",
                    "LEFT_OP",
                    "LEFT_CL",
                    "RIGHT_OP",
                    "RIGHT_CL",
                    "GL_UP",
                    "GL_DOWN",
                    "GR_UP",
                    "GR_DOWN",
                    "STOP_OK",
                ]
            ),
        )
        for j in (23, 24, 25):
            self.row(f"J{j}", "GND V3V3")

    def test_power_and_servo(self):
        self.row("J3", "RAW_5V1 GND")
        self.row("J4", "GND LOGIC_IN")
        self.row("Q1", "ACT_5V1 ACT_5V1 ACT_5V1 GND RAW_5V1 RAW_5V1 RAW_5V1 RAW_5V1")
        self.row("D1", "VSYS LOGIC_IN")
        self.row("Q2", "ENABLE GND DISABLE")
        self.row("R38", "ACT_5V1 DISABLE")
        self.row("R39", "ENABLE GND")
        self.row(
            "U4",
            "DISABLE LIFT_R LIFT_E WING_L WING_R GRIP GND GND GND GND NC NC NC GRIP_5 WING_R_5 WING_L_5 LIFT_E_5 LIFT_R_5 DISABLE ACT_5V1",
        )
        for n, label in enumerate(("LIFT_R", "LIFT_E", "WING_L", "WING_R", "GRIP")):
            self.row(f"J{n + 30}", f"GND ACT_5V1 {label}_OUT")
            self.row(f"R{n + 45}", f"{label}_5 {label}_OUT")
        for c in (1, 2, 18, 19):
            self.row(f"C{c}", "ACT_5V1 GND")
            self.assertEqual(self.items[f"C{c}"].GetValue(), "470u")

    def test_motor_paths(self):
        winds = set()
        for i, (a, b) in enumerate((("PICK", "SEPARATE"), ("RELAY", "EXIT"))):
            u = f"U{i + 2}"
            self.row(
                u,
                f"ENABLE {a}_A {a}_S {a}_B {b}_B {b}_S {b}_A FLT_{'AB'[i]} {b} GND VCP{i} ACT_5V1 GND VINT{i} GND {a} GND",
            )
            self.row(f"C{10 + i * 3}", f"ACT_5V1 VCP{i}")
            self.row(f"C{11 + i * 3}", f"VINT{i} GND")
            for j, name in enumerate((a, b)):
                self.row(f"J{26 + i * 2 + j}", f"{name}_A {name}_B")
                ref = f"R{32 + i * 2 + j}"
                self.row(ref, f"{name}_S GND")
                self.assertEqual(self.items[ref].GetValue(), "0R20")
                winds.update([name + "_" + v for v in "ABS"])
        seen = set()
        for t in self.board.GetTracks():
            n = t.GetNetname().lstrip("/")
            if n in winds:
                seen.add(n)
                self.assertNotIsInstance(t, k.PCB_VIA)
                self.assertGreaterEqual(k.ToMM(t.GetWidth()), 0.4)
                self.assertEqual(t.GetLayer(), k.F_Cu)
        self.assertEqual(seen, winds)

    def test_planes_and_clearance(self):
        self.assertEqual(self.board.GetCopperLayerCount(), 4)
        zones = self.board.Zones()
        self.assertEqual(
            {z.GetLayer() for z in zones if z.GetIsRuleArea()},
            {k.F_Cu, k.B_Cu, k.In1_Cu, k.In2_Cu},
        )
        self.assertEqual(
            {(z.GetLayer(), z.GetNetname()) for z in zones if not z.GetIsRuleArea()},
            {(k.In1_Cu, "/GND"), (k.In2_Cu, "/ACT_5V1"), (k.In2_Cu, "/V3V3")},
        )
        for h in ("H1", "H2", "H3", "H4"):
            self.assertAlmostEqual(k.ToMM(self.pads[h, ""].GetDrillSize().x), 3.4)
        models = os.environ.get("KICAD9_3DMODEL_DIR")
        if models:
            for ref, item in self.items.items():
                if ref.startswith("H"):
                    continue
                self.assertTrue(len(item.Models()), ref)
                for m in item.Models():
                    self.assertTrue(
                        Path(os.path.expandvars(m.m_Filename)).exists(), ref
                    )

    def test_a2_assembly(self):
        """No via drill breaks into an A2 resistor's front stencil aperture."""
        vias = [t for t in self.board.GetTracks() if isinstance(t, k.PCB_VIA)]
        for ref in ("R50", "R51", "R32", "R33", "R34", "R35"):
            for p in self.items[ref].Pads():
                self.assertTrue(p.IsOnLayer(k.F_Paste), ref)
                self.assertTrue(p.IsOnLayer(k.F_Mask), ref)
                self.assertEqual(tuple(p.GetSolderPasteMargin(k.F_Paste)), (0, 0))
                for via in vias:
                    pos = via.GetPosition()
                    self.assertFalse(p.HitTest(pos, via.GetDrillValue() // 2), ref)

    def test_release_if_present(self):
        fab = BASE / "fab"
        if not fab.exists():
            self.skipTest("publish the release to audit placements")
        with (fab / "placements.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 104)
        with (fab / "bom.csv").open() as f:
            codes = {
                ref.strip(): line["LCSC Part #"]
                for line in csv.DictReader(f)
                for ref in line["Designator"].split(",")
            }
        for ref in ("R50", "R51"):
            self.assertEqual(codes[ref], "C25804")
        for ref in ("R32", "R33", "R34", "R35"):
            self.assertEqual(codes[ref], "C136988")
        # Max VTRIP on the minimum 1% shunt, steady threshold proxy.
        self.assertLess(0.240**2 / (0.2 * 0.99), 0.5)
        byref = {r["Designator"]: r for r in rows}
        self.assertEqual(
            set(byref), {ref for ref in self.items if not ref.startswith("H")}
        )
        with ZipFile(fab / "gerbers.zip") as archive:
            self.assertIsNone(archive.testzip())
            (layer,) = (n for n in archive.namelist() if n.endswith("-F_Paste.gbr"))
            paste = archive.read(layer).decode()
        origin = self.board.GetDesignSettings().GetAuxOrigin()
        for ref in ("R50", "R51", "R32", "R33", "R34", "R35"):
            flashes = paste.split(f"%TO.C,{ref}*%", 1)[1].split("%TD*%", 1)[0]
            self.assertEqual(flashes.count("D03*"), 2, ref)
            for pad in self.items[ref].Pads():
                pos = pad.GetPosition()
                self.assertIn(
                    f"X{pos.x - origin.x}Y{origin.y - pos.y}D03*", flashes, ref
                )
        for ref in ("R50", "R51"):
            pos = self.items[ref].GetPosition()
            row = byref[ref]
            self.assertAlmostEqual(
                float(row["Mid X"].removesuffix("mm")), k.ToMM(pos.x - origin.x)
            )
            self.assertAlmostEqual(
                float(row["Mid Y"].removesuffix("mm")), k.ToMM(origin.y - pos.y)
            )
        for ref, angle in {
            "R50": 180,
            "R51": 180,
            "U1": 270,
            "U2": 90,
            "U3": 90,
            "U4": 270,
            "Q1": 0,
            "Q2": 180,
            "J1": 90,
            "J2": 270,
            "J3": 180,
            "J4": 180,
            "J5": 270,
            "J7": 180,
            "J30": 270,
        }.items():
            self.assertEqual(float(byref[ref]["Rotation"]) % 360, angle, ref)
        self.assertAlmostEqual(float(byref["J1"]["Mid Y"].removesuffix("mm")), 25.68)
        self.assertAlmostEqual(float(byref["J2"]["Mid Y"].removesuffix("mm")), 25.68)


if __name__ == "__main__":
    unittest.main()
