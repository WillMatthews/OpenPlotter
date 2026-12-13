"""Exercise the actual C qualifier on Linux, then feed its output into Transport."""

import ctypes as ct
import subprocess
import tempfile
import unittest
from pathlib import Path

from sim.feeder_trial import Bench
from sim.pocket_sensors import PAGE, top_at

from .calibrate import calibrate

ROOT = Path(__file__).resolve().parent
WRAPPER = """
#include "scale.h"
static Scale unit;
void trial_reset(int gain) { unit=(Scale){.counts_per_g=gain}; }
const char *trial_tick(uint64_t us, int ok, unsigned beams, uint32_t seq, int32_t raw) {
    observe(&unit,us,ok,beams,seq,raw);
    return unit.fault;
}
int trial_phase(void){ return unit.phase; }
"""
BASELINE, ARMED, TRANSIT, QUIET, PULSE, DWELL, DONE, FAILED = range(8)


class Trial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        so = Path(cls.tmp.name) / "seat.so"
        subprocess.run(
            [
                "cc",
                "-std=c11",
                "-pedantic",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-fPIC",
                "-shared",
                "-O2",
                "-I",
                str(ROOT),
                str(ROOT / "scale.c"),
                "-xc",
                "-",
                "-o",
                str(so),
            ],
            input=WRAPPER,
            text=True,
            check=True,
        )
        cls.api = ct.CDLL(str(so))
        cls.api.trial_tick.argtypes = [
            ct.c_uint64,
            ct.c_int,
            ct.c_uint,
            ct.c_uint32,
            ct.c_int32,
        ]
        cls.api.trial_tick.restype = ct.c_char_p

    def trace(
        self,
        gain=1665,
        mass=PAGE,
        existing=0,
        interval=12500,
        offset=0,
        inject=None,
        duration=2000,
    ):
        self.api.trial_reset(gain)
        next_read = offset
        data = []
        seq = 0
        for ms in range(duration):
            t = ms * 1000
            fresh = t >= next_read
            if fresh:
                seq += 1
                next_read += interval
            # Centre obstruction matches sim.feeder_trial, 120..220 ms after lift.
            mask = (
                int(620 <= ms < 720)
                + 2 * int(614 <= ms < 714)
                + 4 * int(628 <= ms < 728)
            )
            level = existing * PAGE + (mass if ms >= 700 else 0)
            raw = 2100000 + round(gain * level) + (17 if seq % 2 else -17)
            obs = [t, 1, mask, seq if fresh else 0, raw]
            if inject:
                inject(ms, obs)
            fault = self.api.trial_tick(*obs)
            data.append((obs[2], self.api.trial_phase(), fault))
        return data

    def test_passage_and_rearm(self):
        for sign in (-1, 1):
            for existing in (0, 9):
                for period in (9000, 12500, 18000):
                    for phase in (0, 8500):
                        trace = self.trace(
                            gain=sign * 1665,
                            existing=existing,
                            interval=period,
                            offset=phase,
                        )
                        pulses = [i for i, (_, p, _) in enumerate(trace) if p == PULSE]
                        self.assertEqual(len(pulses), 20)
                        self.assertGreater(pulses[0], 728 + 170)
                        self.assertLess(pulses[-1] + 6, 720 + 500)
                        self.assertEqual(trace[-1][1:], (DONE, None))

    def rejected(self, error, **kwargs):
        data = self.trace(**kwargs)
        self.assertEqual(data[-1][2], error.encode())
        self.assertFalse(any(p == PULSE for _, p, _ in data))
        self.assertEqual(data[-1][1], FAILED)

    def test_mass(self):
        for g in (0, 2.5, 3.98, -PAGE, 6, 2 * PAGE):
            self.rejected("wrong_mass", mass=g)
        self.rejected("calibration", gain=0)

        def sticky(ms, o):
            if ms > 800:
                o[4] = 2108308

        self.rejected("frozen_adc", inject=sticky)

        def drift(ms, o):
            if ms > 880:
                o[4] += 6 * (ms - 880)

        self.rejected("load_noisy", inject=drift)

        def bounce(ms, o):
            if 910 <= ms < 940:
                o[4] += 1000

        self.rejected("load_noisy", inject=bounce)

        def early(ms, o):
            if ms >= 450:
                o[4] += 8500

        self.rejected("baseline_changed", inject=early)
        self.rejected("frozen_adc", inject=lambda ms, o: o.__setitem__(4, 100))

    def test_clock_and_sensor_failures(self):
        self.rejected("stale_adc", interval=100000)
        self.rejected("conversion_order", interval=8000)
        for index, value, reason in [
            (0, 0, "scan_gap"),
            (0, 908000, "scan_gap"),
            (1, 0, "permit"),
            (3, 1, "conversion_order"),
            (3, 1000, "conversion_order"),
            (4, 8388607, "adc_rail"),
            (4, -8388608, "adc_rail"),
        ]:
            self.rejected(
                reason,
                inject=lambda ms, o, index=index, value=value: (
                    o.__setitem__(index, value) if ms == 900 else None
                ),
            )
        self.rejected(
            "stale_adc",
            inject=lambda ms, o: o.__setitem__(3, 0) if 850 <= ms <= 895 else None,
        )

    def test_optics(self):
        for start, end, mask, reason in [
            (5, 50, 1, "early_drop"),
            (614, 730, 1, "missing_beam"),
            (614, 620, 7, "short_drop"),
            (614, 1250, 7, "blocked"),
            (728, 820, 4, "late_corner"),
            (800, 805, 1, "out_of_order"),
            (614, 1900, 0, "no_sheet"),
            (722, 725, 7, "second_drop"),
        ]:
            self.rejected(
                reason,
                duration=5100,
                mass=0 if reason == "no_sheet" else PAGE,
                inject=lambda ms, o, mask=mask, start=start, end=end: (
                    o.__setitem__(2, mask) if start <= ms < end else None
                ),
            )
        # The real tilted-page example clears the centre but obscures one side.
        self.assertLess(top_at(0), -166)
        self.assertGreater(top_at(135), -166)
        self.rejected(
            "late_corner",
            inject=lambda ms, o: o.__setitem__(2, 4) if ms >= 728 else None,
        )

    def test_late_loss_is_latched(self):
        trace = self.trace(
            inject=lambda ms, o: o.__setitem__(4, 2100000) if ms >= 1050 else None
        )
        self.assertEqual(trace[1050][1:], (FAILED, b"lost_load"))
        self.assertTrue(any(p == PULSE for _, p, _ in trace))
        self.assertEqual(trace[-1][1:], (FAILED, b"lost_load"))

    def test_controller_contract(self):
        for case, expected in (("single", 1), ("two", 0), ("loss", 0), ("no_wire", 0)):

            def inject(ms, o, case=case):
                if case == "loss" and ms >= 1050:
                    o[4] = 2100000

            data = self.trace(mass=2 * PAGE if case == "two" else PAGE, inject=inject)
            b = Bench(4096, receiver="pocket")
            b.start()
            b.until("raise_exit")
            origin = b.now
            while b.unit.active:
                age = b.now + 2 - origin
                mask, phase, fault = data[min(len(data) - 1, 500 + age)]
                if fault:
                    b.unit.stop("adapter invalid")
                    break

                def replace_event(rig, beat, reply, mask=mask, phase=phase, case=case):
                    rig.frame.update(
                        drop=bool(mask & 1), seat=phase == PULSE and case != "no_wire"
                    )
                    return beat, reply

                b.scan(replace_event)
            self.assertEqual(b.unit.completed, expected)
            if not expected:
                self.assertEqual(b.unit.state, "held")
                self.assertFalse(b.unit.intents())
            if case == "no_wire":
                self.assertIn("seat missing", b.unit.fault)


class Calibration(unittest.TestCase):
    def test_calibration_and_faults(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder) / f"{i}.csv" for i in range(3)]

            def fill(path, value):
                path.write_text(
                    "".join(
                        f"{500000 + n * 12500},{n + 1},{value + n % 3},0,1,0,0,-\n"
                        for n in range(90)
                    ),
                    encoding="ascii",
                )

            for i, base in enumerate((2100000, 2016750, 2100005)):
                fill(paths[i], base)
            self.assertEqual(calibrate(*paths, 50), -1665)
            fill(paths[2], 2100600)
            with self.assertRaises(ValueError):
                calibrate(*paths, 50)
            paths[2].write_text("0,1,0,0,1,0,0,-\n", encoding="ascii")
            with self.assertRaises(ValueError):
                calibrate(*paths, 50)
