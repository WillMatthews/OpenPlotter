"""Offline, single-threaded fault checks. No controller or serial device."""

import unittest
from copy import deepcopy
from io import StringIO
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory

from sim.feeder_trial import rest

from firmware.transport_control import POCKET_SWITCHES
from firmware.transport_io import POCKET_EXPANDER

from .build_capture import SOURCE, prepare
from .fixtures import BASE, EXAMPLES, PERIOD, PROFILE, snapshot, trial
from .replay import Replay, lines
from .scans import Decoder

START = {"path_clear": True, "tray_free": True}


def plan():
    return {
        "pages": 1,
        "plot_ms": 200,
        "dry_ms": 50,
        "events": [{"us": BASE + 5 * PERIOD, "beat": 1, "start": START}],
    }


def short():
    return list(islice(trial({}), 8))


class TestReplay(unittest.TestCase):
    def held(self, run, why):
        self.assertEqual(run.unit.state, "held")
        self.assertIn(why, run.unit.fault)
        self.assertEqual(run.unit.intents(), {})
        self.assertIsNone(run.unit.request)
        self.assertIsNone(run.unit.confirmation)
        self.assertFalse(run.unit.active)
        if run.host:
            self.assertEqual(run.host.phase, "held")

    def test_pico_capture_only_changes_throttle_and_queue(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "src"
            prepare(dest)
            text = (dest / "main.c").read_text()
            self.assertIn("gpio_put(13, false)", text)
            self.assertEqual(
                text.replace("stamp + 1;", "stamp + 100000;").replace(
                    "Snapshot), 32", "Snapshot), 2"
                ),
                (SOURCE / "main.c").read_text(),
            )

    def test_examples(self):
        for name, error in (
            ("rest", None),
            ("sparse", "missing"),
            ("false-lock", "left cam"),
        ):
            with (EXAMPLES / (name + ".jsonl")).open() as f:
                run = Replay(PROFILE).run(lines(f))
            if error:
                self.held(run, error)
            else:
                self.assertEqual(run.unit.state, "disarmed")
                self.assertEqual(run.inputs, rest("pocket"))
                self.assertEqual(run.unit.last - run.reader.origin, 9000)
                self.assertGreater(run.last_us, 2**32)

    def test_direct_and_both_expander_banks(self):
        self.assertEqual(POCKET_EXPANDER[8:10], ("cam_left_locked", "cam_right_locked"))
        for name in POCKET_SWITCHES:
            if name in ("drive_a_ok", "drive_b_ok", "stop_ok"):
                continue
            values = rest("pocket")
            values[name] = not values[name]
            if name.startswith("cam_"):
                arm = "grit_" + name.split("_")[1]
                values[arm + "_up"] = True
                values[arm + "_down"] = False
            reader = Decoder(PROFILE)
            self.assertEqual(reader.decode(snapshot(0, values, None))[1], values)
        row = short()[0]
        self.assertTrue(Decoder(dict(PROFILE, seat_active=0)).decode(row)[1]["seat"])

    def test_latch_and_report_integrity(self):
        changes = [
            ({"fault": ["sampler_silent"], "frame": None}, "sampler_silent"),
            ({"frame": None}, "missing"),
            ({"contacts_only": True}, "full fast"),
            ({"period_us": 10000}, "full fast"),
            ({"changed": 65536}, "transition"),
            ({"max_gap_us": 2001}, "max_gap"),
            ({"missed": 1}, "missed"),
            ({"dropped": 1}, "dropped"),
            ({"epoch": 2}, "epoch"),
            ({"age_us": 1}, "age_us"),
            ({"age_us": 100001}, "age_us"),
            ({"adc": 0}, "thickness"),
            ({"adc": 510}, "thickness"),
            ({"adc": 4095}, "thickness"),
            ({"adc": False}, "adc"),
            ({"ever": ["magnet"]}, "latched"),
            ({"bad": 1}, "bad"),
            ({"axes_bad": 1}, "axes_bad"),
            ({"scans": True}, "scans"),
            ({"start_us": 0}, "scan start"),
        ]
        for fields, why in changes:
            with self.subTest(fields=fields):
                rows = short()
                rows[6].update(fields)
                run = Replay(PROFILE, plan()).run(rows)
                self.held(run, why)
                self.assertEqual(run.samples, 7)
                self.assertEqual(run.unit.completed, 0)
                with self.assertRaises(ValueError):
                    run.run(short())

    def test_missing_or_repeated_contact_and_head(self):
        for key, value, why in [
            ("counts", None, "counts"),
            ("contacts_changed", 1, "transition"),
            ("counts", [0, 0, 1, 0], "disagreement"),
            ("contacts_us", 1399, "completion"),
            ("heads", [[32, 4095, 285]] * 4, "order"),
        ]:
            rows = short()
            rows[6]["frame"][key] = value
            self.held(Replay(PROFILE, plan()).run(rows), why)
        for bad, reason in [
            ([0, 4095, 285], "magnet"),
            ([32, 17, 285], "implausible"),
            ([32, 4095, 510], "sensor gap"),
        ]:
            rows = short()
            rows[6]["frame"]["heads"][0] = bad
            self.held(Replay(PROFILE, plan()).run(rows), reason)

    def test_raw_limits(self):
        for pin, why in (
            (13, "ENABLE"),
            (14, "drive"),
            (15, "drive"),
            (10, "unexpected pocket"),
        ):
            rows = short()
            rows[6]["gpio"] ^= 1 << pin
            rows[6]["changed"] = 1 << pin
            self.held(Replay(PROFILE, plan()).run(rows), why)
        for bit, why in [
            (7, "stop fault"),
            (5, "pocket missing"),
            (6, "stack obstructed"),
            (8, "left cam"),
            (9, "right cam"),
            (2, "contradictory"),
        ]:
            rows = short()
            rows[6]["frame"]["contacts"] ^= 1 << bit
            rows[6]["frame"]["contacts_changed"] = 1 << bit
            self.held(Replay(PROFILE, plan()).run(rows), why)

    def test_host_alignment(self):
        for delta, reply, why in (
            (1, [1, "idle_centred_pen_up"], "timestamp"),
            (0, [2, "idle_centred_pen_up"], "unexpected host"),
        ):
            p = plan()
            p["events"].append({"us": BASE + 6 * PERIOD + delta, "reply": reply})
            self.held(Replay(PROFILE, p).run(short()), why)
        self.held(Replay(PROFILE, plan()).run(short()), "truncated")
        self.held(Replay(PROFILE, plan()).run(islice(trial({}), 180)), "heartbeat")
        for key, value in (
            ("seat_active", True),
            ("direction", [1, 0, 1, 1]),
            ("single", [451, 750]),
            ("left_um", [0, 81]),
        ):
            with self.assertRaises(ValueError):
                Replay(dict(PROFILE, **{key: value}))
        p = plan()
        p["events"][0]["start"] = {"path_clear": True, "tray_free": False}
        with self.assertRaises(ValueError):
            Replay(PROFILE, p)

    def test_truncated_and_duplicate_json(self):
        for bad in ('{"us":1}', '{"us":1,"us":2}\n', "{\n", "null\n"):
            self.held(Replay(PROFILE).run(lines(StringIO(bad))), "")

    def test_two_pages_and_interrupted_plot(self):
        # Generate compact host events on pass one. Pass two streams one row at a time.
        p = {}
        for _ in trial(p, 2):
            pass
        r = Replay(PROFILE, p)
        stopped = None

        def incoming():
            nonlocal stopped
            for row in trial({}, 2):
                if r.unit.state == "plot" and not stopped:
                    stopped = deepcopy(r)
                    stopped.feed(dict(row, dropped=1))
                yield row

        r.run(incoming())
        self.held(stopped, "dropped")
        self.assertEqual(stopped.unit.completed, 0)
        self.assertEqual(r.unit.state, "disarmed", r.unit.fault)
        self.assertEqual((r.host.completed, r.unit.completed), (2, 2))
        self.assertEqual(r.host.phase, "done")
        self.assertEqual(
            [e["confirm"] for e in r.transitions if e["confirm"]],
            list(r.host.sequence.values()) * 2,
        )
        self.assertFalse(any("wings" in event["mock"] for event in r.transitions))
