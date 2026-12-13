"""Pure Python checks independent of the CAD and host dependencies."""

import unittest
from copy import deepcopy

from firmware.transport_control import (
    COUNTERS,
    DEADLINES,
    MINIMUM,
    MOTORS,
    REPLIES,
    SWITCHES,
    Transport,
)
from firmware.transport_io import EXPANDER, GPIO, AngleCounter
from sim.feeder_trial import Bench, rest

CHECKS = {
    "path_clear": True,
    "homed": True,
    "pen_up": True,
    "suspect_sheet_removed": True,
}
START = {"path_clear": True, "tray_free": True, "dry_ms": 50, "plot_ms": 200}


class Inputs(unittest.TestCase):
    def test_io_budget(self):
        self.assertEqual(set(GPIO), set(range(23)) | {26, 27, 28})
        expanded = [name for name in EXPANDER if name]
        self.assertLessEqual(len(EXPANDER), 16)
        self.assertEqual(len(set(expanded)), 14)
        self.assertFalse(set(expanded).intersection(GPIO.values()))
        self.assertEqual(set(rest()), set(SWITCHES) | set(COUNTERS) | {"thickness"})
        self.assertEqual(
            set(GPIO.values()) | set(expanded),
            set(rest())
            | set(MOTORS)
            | {
                "bridge_enable",
                "relay_lift",
                "exit_lift",
                "grit_cam",
                "left_wing",
                "right_wing",
                "sda",
                "scl",
            },
        )
        self.assertEqual(GPIO[26], "thickness")
        self.assertEqual((GPIO[20], GPIO[21]), ("sda", "scl"))
        self.assertEqual(tuple(GPIO[i] for i in (1, 3, 5, 7)), COUNTERS)
        self.assertEqual(tuple(GPIO[i] for i in (0, 2, 4, 6)), MOTORS)
        motor_slices = {(n // 2) % 8 for n in (0, 2, 4, 6)}
        servo_slices = {(n // 2) % 8 for n in range(8, 13)}
        self.assertTrue(motor_slices.isdisjoint(servo_slices))

    def test_angle_wraparound_jitter_and_stale_magnet(self):
        for sign in (1, -1):
            counter = AngleCounter(sign)
            for n in range(0, 8193, 2):
                self.assertEqual(counter.sample(0x20, (11 + n * sign) % 4096), n)
            peak = 8192
            for d in (1, -2, 2, -1):
                peak = max(peak, 8192 + d * sign)
                self.assertEqual(counter.sample(0x20, 11 + d), peak)
            for status, value in (
                (0, 0),
                (0x30, 0),
                (0x28, 0),
                (0x20, 4096),
                (0x20, 100),
            ):
                with self.assertRaises(ValueError):
                    counter.sample(status, value)
            with self.assertRaises(ValueError):
                for i in range(1, 12):
                    counter.sample(0x20, 11 - sign * i)

    def test_raw_angle_thresholds(self):
        b = Bench(4096)
        b.start()
        b.until("load_grip")
        self.assertIn(b.frame["relay_count"] - b.unit.edge_count, range(1424, 1428))
        b.until("raise_exit")
        self.assertIn(b.frame["exit_count"] - b.unit.runout_count, range(448, 452))
        b.until("disarmed")
        for n in (0, True, 1024):
            with self.assertRaises(ValueError):
                Transport(n)

    def test_start_inhibits(self):
        unit = Transport()
        self.assertEqual(unit.intents(), {})
        with self.assertRaises(RuntimeError):
            unit.start(0, **START)
        for stock, path, tray in (
            (False, True, True),
            (True, False, True),
            (True, True, False),
        ):
            b = Bench()
            b.unit.tick(10, {**rest(), "stock": stock}, 1)
            with self.assertRaises(RuntimeError):
                b.unit.start(10, **{**START, "path_clear": path, "tray_free": tray})
        for bad in (
            {"index": False},
            {"drop": True},
            {"exit_up": False},
            {"edge_left": True},
            {"at_relay": True},
        ):
            b = Bench()
            b.unit.tick(10, {**rest(), **bad}, 1)
            with self.assertRaises(RuntimeError):
                b.unit.start(10, **START)


class Cycle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = Bench()
        b.start()
        cls.saved = {}
        cls.confirmations = []
        while b.unit.active:
            if b.unit.state not in cls.saved:
                cls.saved[b.unit.state] = deepcopy(b)
            c = b.scan()
            if c:
                cls.confirmations.append(c)
        cls.done = b

    def stage(self, name):
        return deepcopy(self.saved[name])

    def held(self, b, reason=None):
        self.assertEqual(b.unit.state, "held")
        self.assertEqual(b.unit.intents(), {})
        self.assertIsNone(b.unit.request)
        self.assertEqual(b.unit.completed, 0)
        if reason:
            self.assertIn(reason, b.unit.fault)

    def test_phases_and_two_sheets(self):
        self.assertEqual(set(self.saved), set(DEADLINES) | {"plot", "dry"})
        self.assertEqual(
            self.confirmations,
            [
                "input_ready_path_clear_tray_free",
                "supports_closed",
                "single_sheet",
                "registered",
                "idle_pen_up_parked",
                "dwell_elapsed",
                "exit_occupied",
                "exit_clear",
                "supports_open",
                "stack_settled",
                "supports_closed",
            ],
        )
        b = deepcopy(self.done)
        self.assertEqual(b.unit.completed, 1)
        self.assertEqual(b.unit.intents(), {})
        b.start(dry_ms=0)
        b.until("disarmed")
        self.assertEqual(b.unit.completed, 2)
        for state in REPLIES:
            unit = self.saved[state].unit
            self.assertEqual(unit.request[1], state)
            self.assertFalse(unit.intents().get("forward"))
            self.assertTrue(unit.raw["grit_left_down"] and unit.raw["grit_right_down"])
        self.assertEqual(self.saved["register"].unit.intents()["grit"], "up")
        self.assertEqual(self.saved["outfeed"].unit.intents()["grit"], "up")
        self.assertEqual(self.saved["open"].unit.intents()["exit"], "up")

    def test_debounce_and_edge_window(self):
        b = self.stage("pad")
        b.scan(lambda rig, beat, reply: (beat, rig.frame.update(pad=True)))
        b.scan()
        self.assertEqual(b.unit.state, "pad")
        b = self.stage("register")
        for _ in range(8):
            b.scan(lambda rig, beat, reply: (beat, rig.frame.update(edge_right=False)))
            if b.unit.fault:
                break
        self.held(b, "missing edge")
        b = self.stage("dry")
        for _ in range(24):
            self.assertIsNone(b.scan())
        self.assertEqual(b.scan(), "dwell_elapsed")

    def test_throw_time_and_coast(self):
        for state, minimum in MINIMUM.items():
            b = self.stage(state)
            with self.subTest(state=state):
                # Assert the target contacts immediately, well before a
                # plausible actuator could finish. Still wait for the throw.
                for _ in range(minimum // 2 - 1):
                    b.scan()
                    for name, (position, _) in b.actuators.items():
                        b.actuators[name] = (position, 0)
                self.assertEqual(b.unit.state, state)
                b.scan()
                self.assertNotEqual(b.unit.state, state)
                self.assertIsNone(b.unit.fault)
        for state, counter in (
            ("load_grip", "relay_count"),
            ("raise_exit", "exit_count"),
        ):
            b = self.stage(state)
            for _ in range(2):
                b.frame[counter] += 1
                b.scan()
            self.held(b, "overrun")

    def test_fault_matrix(self):
        for state, bad in (
            ("load_release", {"stock": False}),
            ("unindex", {"index": True}),
            ("pad", {"pad": False}),
            ("index", {"index": False}),
            ("single", {"thickness": 2}),
            ("single", {"thickness": 0}),
            ("transfer", {"at_relay": False}),
            ("lower_relay", {"relay_down": False}),
            ("pad_clear", {"pad": True}),
            ("edges", {"edge_left": False, "edge_right": False}),
            ("load_grip", {"grit_left_down": False}),
            ("raise_relay", {"relay_up": False}),
            ("plot", {"left_closed": False}),
            ("plot", {"relay_up": False}),
            ("plot", {"index": False}),
            ("plot", {"grit_right_down": False}),
            ("dry", {"exit_beam": True}),
            ("eject", {"exit_beam": False}),
            ("lower_exit", {"exit_down": False}),
            ("release", {"grit_right_up": False}),
            ("outfeed", {"exit_beam": True}),
            ("raise_exit", {"exit_up": False}),
            ("open", {"left_open": False}),
            ("fall", {"drop": False}),
            ("land", {"drop": True}),
            ("settle", {"drop": True}),
            ("close", {"right_closed": False}),
            ("grip", {"grit_left_down": False}),
        ):
            with self.subTest(state=state, bad=bad):
                b = self.stage(state)

                def inject(rig, beat, reply, changes=bad):
                    rig.frame.update(changes)
                    return beat, reply

                for _ in range(7000):
                    if not b.unit.active:
                        break
                    b.scan(inject)
                self.held(b)

    def test_sensor_loss_and_driver_faults(self):
        for bad in (
            {"drive_a_ok": False},
            {"drive_b_ok": False},
            {"stop_ok": False},
            {"index": None},
            {"left_open": True},
            {"thickness": -1},
            {"relay_count": -1},
            {"exit_count": 90},
        ):
            b = self.stage("plot")
            b.unit.tick(b.now + 1, {**b.frame, **bad}, b.unit.beat)
            self.held(b)
        for state, channel in (
            ("unindex", "picker"),
            ("single", "separator"),
            ("edges", "relay"),
            ("outfeed", "exit"),
        ):
            b = self.stage(state)
            key = channel + "_count"
            count = b.frame[key]
            while b.unit.active:
                b.scan(
                    lambda rig, beat, reply, k=key, n=count: (
                        beat,
                        rig.frame.update({k: n}),
                    )
                )
            self.held(b, channel + " speed")

    def test_communications(self):
        b = self.stage("plot")
        b.unit.tick(b.now + 3, b.frame, b.unit.beat + 1)
        self.held(b, "scan timeout")
        b = self.stage("prepare")
        for _ in range(130):
            if b.unit.fault:
                break
            b.scan(lambda rig, beat, reply: (rig.unit.beat, None))
        self.held(b, "heartbeat timeout")
        for state in REPLIES:
            b = self.stage(state)
            b.unit.tick(
                b.now + 2, b.frame, b.unit.beat, (b.unit.serial - 1, REPLIES[state])
            )
            self.held(b, "unexpected host response")
        b = self.stage("plot")
        while b.unit.active:
            b.scan(lambda rig, beat, reply: (beat, None))
        self.held(b, "timeout")

    def test_manual_reset(self):
        b = self.stage("close")
        b.unit.stop("jam")
        b.unit.stop("another")
        self.held(b, "jam")
        with self.assertRaises(RuntimeError):
            b.unit.reset(b.now, **CHECKS)
        for _ in range(6):
            b.now += 2
            b.unit.tick(b.now, {**rest(), **b.unit.counts}, b.unit.beat + 1)
        self.held(b, "jam")
        for check in CHECKS:
            with self.assertRaises(RuntimeError):
                b.unit.reset(b.now, **{**CHECKS, check: False})
        b.unit.reset(b.now, **CHECKS)
        self.assertEqual(b.unit.intents(), {})
        self.assertEqual(b.unit.state, "disarmed")
        b.unit.start(b.now, **START)
        self.assertEqual(b.unit.state, "prepare")
        self.assertGreater(b.unit.serial, 1)
