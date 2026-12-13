"""Exercise every live phase and the exact deadline/measurement boundaries."""

import unittest
from copy import deepcopy

from sim.feeder_trial import Bench, rest

from firmware.transport_control import COUNTERS, DEADLINES, REPLIES, Transport

from .fixtures import PROFILE
from .replay import Replay
from .test_replay import short

START = {"path_clear": True, "tray_free": True, "dry_ms": 50, "plot_ms": 200}
RESET = {
    "path_clear": True,
    "pen_up": True,
    "homed": True,
    "suspect_sheet_removed": True,
}


def ready():
    u = Transport(receiver="pocket", ticks_per_ms=1000)
    f = rest("pocket")
    for now in (0, 2000, 4000):
        u.tick(now, f, 0)
    u.start(now, **START)
    return u, f


class Invariants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.phases = {}
        for mode in ("wings", "pocket"):
            rig = Bench(receiver=mode)
            rig.start()
            while rig.unit.active:
                key = (mode, rig.unit.state)
                if key not in cls.phases:
                    cls.phases[key] = deepcopy(rig)
                rig.scan()
            if rig.unit.fault or rig.unit.completed != 1:
                raise RuntimeError(rig.unit.fault)

        # A quick gravity drop normally bypasses these two pocket states.
        # Suppress the early pulses to exercise delayed arrival as well.
        rig = deepcopy(cls.phases["pocket", "raise_exit"])
        while rig.unit.state == "raise_exit":
            rig.scan(
                lambda bench, beat, reply: (
                    beat,
                    bench.frame.update(drop=False, seat=False),
                )
            )
        cls.phases["pocket", "fall"] = deepcopy(rig)
        rig.frame["drop"] = True
        rig.until("land")
        cls.phases["pocket", "land"] = deepcopy(rig)

    def held(self, u, reason):
        self.assertEqual(u.state, "held")
        self.assertIn(reason, u.fault)
        self.assertFalse(u.intents())
        self.assertIsNone(u.request)
        self.assertIsNone(u.confirmation)
        self.assertEqual(u.completed, 0)

    def test_every_live_phase_including_handoff(self):
        all_states = set(DEADLINES) | {"plot", "dry"}
        for mode, states in [
            ("wings", all_states),
            ("pocket", all_states - {"open", "close"}),
        ]:
            self.assertEqual({s for m, s in self.phases if m == mode}, states)
        for key, rig in self.phases.items():
            for defect in (
                "duplicate",
                "gap",
                "sample",
                "counter",
                "heartbeat",
                "ticket",
                "drive",
            ):
                with self.subTest(mode=key[0], state=key[1], defect=defect):
                    u = deepcopy(rig.unit)
                    frame = rig.frame.copy()
                    now = u.last + {"duplicate": 0, "gap": 3}.get(defect, 2)
                    sampled = {k: now for k in frame}
                    if defect == "sample":
                        sampled["drop"] = u.last
                    if defect == "counter":
                        frame.pop("exit_count")
                    if defect == "drive":
                        frame["drive_b_ok"] = False
                    u.tick(
                        now,
                        frame,
                        u.beat - int(defect == "heartbeat"),
                        (u.serial - 1, "idle_pen_up_parked")
                        if defect == "ticket"
                        else None,
                        sampled_at=sampled,
                    )
                    self.held(u, "")
                    original = u.fault
                    u.stop("second fault")
                    self.assertEqual(u.fault, original)
                    with self.assertRaises(RuntimeError):
                        u.reset(now, **RESET)

    def test_exit_needs_debounced_tail_before_lowering(self):
        for name in ("at_relay", "thickness"):
            rig = deepcopy(self.phases["pocket", "eject"])
            while rig.now - rig.unit.since < 5998:
                rig.scan()
            rig.frame[name] = 1 if name == "thickness" else True
            rig.unit.tick(
                rig.now + 2,
                rig.frame,
                rig.unit.beat,
                (rig.unit.serial, REPLIES["eject"]),
            )
            self.held(rig.unit, "tail")

    def test_malformed_frame_cannot_supply_recovery_evidence(self):
        u, f = ready()
        u.stop("initial fault")
        bad = dict(f, picker_count=1)
        bad.pop("exit_count")
        u.tick(6000, bad, 1)
        self.assertEqual(u.counts["picker_count"], 0)
        for now in (8000, 10000, 12000):
            u.tick(now, f, 1)
        with self.assertRaises(RuntimeError):
            u.reset(12000, **RESET)
        u.tick(14000, f, 2)
        u.stop("fault while held")
        self.held(u, "initial fault")
        with self.assertRaises(RuntimeError):
            u.reset(14000, **RESET)
        for now in (16000, 18000, 20000):
            u.tick(now, f, 3)
        with self.assertRaises(RuntimeError):
            u.reset(20000.0, **RESET)
        u.reset(20000, **RESET)
        old = u.serial
        u.start(20000, **START)
        u.tick(22000, f, 3, (old, REPLIES["prepare"]))
        self.held(u, "unexpected host")

    def test_late_and_duplicate_cannot_donate_heartbeat(self):
        for stamp in (4000, 6001):
            u, f = ready()
            u.tick(stamp, f, 42)
            for _ in range(4):
                u.tick(u.last + 2000, f, 42)
            with self.assertRaises(RuntimeError):
                u.reset(u.last, **RESET)
            u.tick(u.last + 2000, f, 43)
            u.reset(u.last, **RESET)
            self.assertEqual(u.state, "disarmed")

    def test_rotating_encoder_cannot_be_a_clear_path(self):
        for key in COUNTERS:
            u, f = ready()
            u.stop("jam")
            for now in range(6000, 16000, 2000):
                f[key] += 1
                u.tick(now, f, 1)
            with self.assertRaises(RuntimeError):
                u.reset(14000, **RESET)
            u.tick(16000, f, 1)
            u.tick(18000, f, 1)
            u.reset(18000, **RESET)
            u.start(18000, **START)
            f[key] += 1
            u.tick(20000, f, 1, (u.serial, REPLIES["prepare"]))
            self.held(u, "lost rest")

    def test_negative_beat_and_disarmed_reply(self):
        for beat, reply in ((-1, None), (0, (1, REPLIES["prepare"]))):
            u = Transport()
            u.tick(0, rest(), beat, reply)
            self.held(u, "")


class Boundaries(unittest.TestCase):
    def test_debounce_uses_physical_observation(self):
        u = Transport(ticks_per_ms=1000)
        f = rest()
        # 4,000 µs between frame completions but 3,600 between contact reads.
        for now, stamp in ((1000, 800), (3000, 2600), (5000, 4400)):
            u.tick(now, f, 0, sampled_at={k: stamp for k in f})
        self.assertFalse(u._stable("stock"))
        with self.assertRaises(RuntimeError):
            u.start(now, **START)
        u.tick(6200, f, 0, sampled_at={k: 5600 for k in f})
        self.assertTrue(u._stable("stock"))

    def test_debounce_exactly_four_ms(self):
        for duration in (3999, 4000):
            u = Transport(ticks_per_ms=1000)
            for now in (0, 2000, duration):
                u.tick(now, rest(), 0)
            self.assertEqual(u._stable("stock"), duration == 4000)

    def test_deadline_and_heartbeat_at_last_microsecond(self):
        u, f = ready()
        for _ in range(122):
            u.tick(u.last + 2000, f, 0)
        # A fresh beat at 250 ms is valid. At 250 ms + 1 µs it cannot rescue the page.
        for delta in (2000, 2001):
            c = deepcopy(u)
            c.tick(c.last + 1000, f, 0)
            c.tick(c.last + delta - 1000, f, 1)
            self.assertEqual(c.state, "held" if delta == 2001 else "prepare")
        u, f = ready()
        while u.last - u.since < 5998000:
            u.tick(u.last + 2000, f, u.beat + 1)
        for delta in (2000, 2001):
            c = deepcopy(u)
            c.tick(c.last + 1000, f, c.beat + 1)
            c.tick(c.last + delta - 1000, f, c.beat + 1, (c.serial, REPLIES["prepare"]))
            self.assertEqual(c.state, "held" if delta == 2001 else "support")

    def test_no_early_ejection(self):
        u, f = ready()
        f.update(edge_left=True, edge_right=True)
        u._enter("datum")
        u._enter("dry")
        for _ in range(24):
            u.tick(u.last + 2000, f, 1)
        for gap in (1999, 2000):
            c = deepcopy(u)
            c.tick(c.last + gap, f, 1)
            self.assertEqual(c.state, "dry" if gap < 2000 else "eject")

    def test_debounce_rounding_regression(self):
        # Three physical samples at 1.8, 3.6 and 5.4 ms. Their integer labels
        # used to be 1, 3, 5 and the 3.6 ms interval appeared to be 4 ms.
        u = Transport(ticks_per_ms=1000)
        for t in (0, 1800, 3600, 5400):
            u.tick(t, {**rest(), "stock": t > 0}, 0)
        self.assertFalse(u._stable("stock"))
        u.tick(7200, rest(), 0)
        self.assertTrue(u._stable("stock"))

    def test_replay_detects_inconsistent_history(self):
        for name in (
            "age",
            "clock",
            "bus",
            "peak",
            "gap",
            "head",
            "counts",
            "epoch",
            "reorder",
            "stale",
        ):
            rows = short()
            if name == "age":
                rows[4]["age_us"] = 9000
            if name == "clock":
                rows[4]["us"] = rows[3]["us"]
            if name == "bus":
                rows[4]["hz"] = 390000
            if name == "peak":
                rows[1]["max_us"] = 1500
            if name == "gap":
                rows[4]["max_gap_us"] = 1999
            if name == "head":
                rows[0]["frame"]["heads"][0][2] = 100
            if name == "counts":
                rows[0]["frame"]["counts"][0] = 1
            if name == "epoch":
                rows[4]["epoch"] = 2
            if name == "reorder":
                rows[4], rows[5] = rows[5], rows[4]
            if name == "stale":
                rows.insert(4, rows[3])
            with self.subTest(name=name):
                run = Replay(PROFILE).run(rows)
                self.assertEqual(run.unit.state, "held")
                self.assertFalse(run.feed(short()[0]))
                self.assertFalse(run.unit.intents())


if __name__ == "__main__":
    unittest.main()
