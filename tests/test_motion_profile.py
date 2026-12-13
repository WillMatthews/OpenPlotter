"""Regression checks for the custom ESP32 motion board, separate from DLC32."""

import math
import unittest
from pathlib import Path

try:
    import yaml
except ModuleNotFoundError:
    yaml = None


@unittest.skipUnless(yaml, "install PyYAML for the FluidNC profile checks")
class MotionProfile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "firmware/motion.yaml"
        cls.config = yaml.safe_load(path.read_text(encoding="utf8"))
        cls.axes = cls.config["axes"]

    def test_standalone_drivers(self):
        self.assertEqual(self.config["stepping"]["engine"], "RMT")
        self.assertEqual(self.config["stepping"]["idle_ms"], 255)
        self.assertEqual(self.axes["shared_stepper_disable_pin"], "gpio.25")
        for axis, step, direction in [
            ("x", "gpio.26", "gpio.27"),
            ("y", "gpio.14", "gpio.13:low"),
        ]:
            self.assertEqual(
                self.axes[axis]["motor0"]["stepstick"],
                {"step_pin": step, "direction_pin": direction},
            )

    def test_no_automatic_button_motion(self):
        self.assertEqual(
            set(self.config),
            {
                "board",
                "name",
                "kinematics",
                "stepping",
                "control",
                "user_inputs",
                "user_outputs",
                "start",
                "axes",
            },
        )
        self.assertEqual(self.config["control"], {"feed_hold_pin": "gpio.35:low"})
        self.assertEqual(
            self.config["user_inputs"],
            {
                "digital0_pin": "gpio.33:low:pu",
                "digital1_pin": "gpio.16:low:pu",
                "digital2_pin": "gpio.17:low",
            },
        )
        self.assertEqual(self.config["user_outputs"], {"digital0_pin": "gpio.21"})
        self.assertEqual(self.config["start"], {"must_home": True})

    def test_no_pin_aliases_or_reserved_pins(self):
        def pins(section):
            for key, value in section.items():
                if isinstance(value, dict):
                    yield from pins(value)
                elif key.endswith("_pin"):
                    self.assertRegex(value, r"^gpio\.\d+(:low)?(:pu)?$")
                    yield int(value.split(".")[1].partition(":")[0])

        numbers = list(pins(self.config))
        self.assertEqual(len(numbers), 12)
        self.assertEqual(len(set(numbers)), len(numbers))
        # Exclude straps, UART0, flash and erratum-affected GPIO36 and 39.
        self.assertTrue(
            set(numbers).isdisjoint({0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 15, 36, 39})
        )

    def test_referenced_envelope(self):
        for axis, cycle, home, travel in [
            ("x", 2, 2, 260),
            ("y", -1, 0, 195),
            ("z", 1, 4, 4),
        ]:
            section = self.axes[axis]
            self.assertIs(section["soft_limits"], True)
            self.assertEqual(section["homing"]["cycle"], cycle)
            self.assertEqual(section["homing"]["mpos_mm"], home)
            self.assertIs(section["homing"]["positive_direction"], axis == "z")
            self.assertEqual(section["max_travel_mm"], travel)
            self.assertEqual(section["max_rate_mm_per_min"], 2400)
        x = self.axes["x"]["motor0"]
        self.assertEqual(x["limit_neg_pin"], "gpio.34:low")
        self.assertEqual(x["pulloff_mm"], 2)
        self.assertFalse(x["hard_limits"])
        self.assertEqual(set(self.axes["y"]["motor0"]), {"stepstick"})
        self.assertEqual(
            self.axes["z"]["motor0"]["rc_servo"],
            {
                "output_pin": "gpio.32",
                "pwm_hz": 50,
                "min_pulse_us": 1350,
                "max_pulse_us": 1650,
            },
        )

    def test_nominal_drive_ratios(self):
        steps = 200 * 16
        self.assertEqual(self.axes["x"]["steps_per_mm"], steps / (20 * 2))
        self.assertAlmostEqual(
            self.axes["y"]["steps_per_mm"], 3 * steps / (math.pi * 16.6), places=3
        )

    def test_kicad_motion_nets(self):
        """Check the generated board itself using KiCad 9 when available."""
        path = (
            Path(__file__).resolve().parents[1] / "electronics/motion/motion.kicad_pcb"
        )
        if not path.is_file():
            self.skipTest("motion PCB not generated")
        try:
            import pcbnew
        except ModuleNotFoundError:
            self.skipTest("requires KiCad pcbnew bindings")

        board = pcbnew.LoadBoard(str(path))

        def pads(ref, expected):
            part = board.FindFootprintByReference(ref)
            self.assertIsNotNone(part, ref)
            actual = {pad.GetNumber(): pad.GetNetname() for pad in part.Pads()}
            for pin, net in expected.items():
                self.assertEqual(actual[str(pin)], net, f"{ref} pad {pin}")

        # GPIO number to ESP32-WROOM-32E module pad, independent of schematic.
        module = {
            34: 6,
            35: 7,
            32: 8,
            33: 9,
            25: 10,
            26: 11,
            27: 12,
            14: 13,
            13: 16,
            16: 27,
            17: 28,
            21: 33,
        }
        nets = {
            "HOME_N": self.axes["x"]["motor0"]["limit_neg_pin"],
            "PAUSE_N": self.config["control"]["feed_hold_pin"],
            "PEN_PWM": self.axes["z"]["motor0"]["rc_servo"]["output_pin"],
            "ENN": self.axes["shared_stepper_disable_pin"],
            "STATUS": self.config["user_outputs"]["digital0_pin"],
        }
        for i, name in enumerate(("LOAD_N", "PEN_N", "PAPER_N")):
            nets[name] = self.config["user_inputs"][f"digital{i}_pin"]
        for ref, axis in (("U2", "X"), ("U3", "Y")):
            driver = self.axes[axis.lower()]["motor0"]["stepstick"]
            nets[f"{axis}_STEP"] = driver["step_pin"]
            nets[f"{axis}_DIR"] = driver["direction_pin"]
            pads(
                ref,
                {
                    2: "ENN",
                    7: "V3V3",
                    9: "V3V3",
                    10: "V3V3",
                    16: f"{axis}_STEP",
                    19: f"{axis}_DIR",
                },
            )
        pads(
            "U1",
            {
                module[int(pin[5:].partition(":")[0])]: name
                for name, pin in nets.items()
            },
        )
        pads("U1", {34: "RXD", 35: "TXD"})
        pads("U5", {1: "GND", 2: "PEN_PWM", 4: "SERVO_OUT"})
        for ref, names in {
            "J5": "GND HOME_N",
            "J6": "GND V3V3 PAPER_N",
            "J7": "GND V3V3 LOAD_N PAUSE_N PEN_N STATUS",
            "J8": "GND V5 SERVO_OUT",
            "J9": "GND TXD RXD",
        }.items():
            pads(ref, dict(enumerate(names.split(), start=1)))

        # Reset defaults and inactive switch levels with the panel absent.
        for ref, names in {
            "R3": "V3V3 ENN",
            "R4": "X_STEP GND",
            "R5": "Y_STEP GND",
            "R6": "V3V3 HOME_N",
            "R7": "V3V3 PAPER_N",
            "R8": "PEN_PWM GND",
            "R9": "V3V3 PAUSE_N",
        }.items():
            part = board.FindFootprintByReference(ref)
            self.assertIsNotNone(part, ref)
            self.assertEqual(part.GetValue(), "10k", ref)
            self.assertCountEqual(
                [p.GetNetname() for p in part.Pads()], names.split(), ref
            )
