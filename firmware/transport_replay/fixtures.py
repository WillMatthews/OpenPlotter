"""Synthetic diagnostics for exercising the replay. No real sensor data."""

import json
from argparse import ArgumentParser
from pathlib import Path

from sim.feeder_trial import Bench

from firmware.transport_control import COUNTERS, Transport
from firmware.transport_io import POCKET_EXPANDER, POCKET_GPIO

from .scans import HIGH, LOW, PERIOD

EXAMPLES = Path(__file__).with_name("examples")
PROFILE = json.loads((EXAMPLES / "profile.json").read_text())
BASE = 4294967000


def snapshot(i, values, previous):
    us = BASE + i * PERIOD
    contacts = sum(1 << n for n, k in enumerate(POCKET_EXPANDER) if k and values[k])
    gpio = sum(
        1 << n for n in LOW + HIGH + (10,) if values[POCKET_GPIO[n]] == (n not in LOW)
    )
    counts = [
        values[k] * sign for k, sign in zip(COUNTERS, PROFILE["direction"], strict=True)
    ]
    heads = [[32, (4095 + v) % 4096, (n + 1) * 285] for n, v in enumerate(counts)]
    return {
        "us": us,
        "age_us": 1440,
        "hz": 400000,
        "period_us": PERIOD,
        "gpio": gpio,
        "changed": gpio ^ previous["gpio"] if previous else 0,
        "adc": 780 if values["thickness"] else 400,
        "dropped": 0,
        "scans": i + 2,
        "bad": 0,
        "scan_us": 1400,
        "max_us": 1400,
        "max_gap_us": PERIOD if i else 0,
        "late_us": 4,
        "fault": [],
        "start_us": us + 4,
        "missed": 0,
        "ever": [],
        "axes_bad": 0,
        "ever_axes": 0,
        "epoch": 1,
        "halted": False,
        "contacts_only": False,
        "frame": {
            "contacts": contacts,
            "contacts_changed": contacts ^ previous["frame"]["contacts"]
            if previous
            else 0,
            "contacts_us": 1400,
            "heads": heads,
            "counts": counts,
        },
    }


class PlantClock:
    """The synthetic plant consumes deadlines in ms, even on a µs controller."""

    def __init__(self, unit):
        self.control = unit

    @property
    def since(self):
        return self.control.since // 1000

    def __getattr__(self, name):
        return getattr(self.control, name)


def trial(plan, pages=1):
    """Reschedule the 2 ms plant's motor timers on the logger's 1.8 ms grid."""
    b = Bench(4096, receiver="pocket")
    unit = Transport(4096, receiver="pocket", ticks_per_ms=1000)
    b.unit = PlantClock(unit)
    plan.update(pages=pages, plot_ms=200, dry_ms=50, events=[])
    previous = None
    i = beat = 0
    while b.unit.completed < pages:
        us = BASE + i * PERIOD
        now = i * PERIOD // 1000
        e = {"us": us}
        tick = i * PERIOD
        if i < 5:
            unit.tick(tick, b.frame, beat)
        else:
            if not b.unit.active:
                beat += 1
                e.update(start={"path_clear": True, "tray_free": True}, beat=beat)
                b.now = now
                unit.tick(tick, b.frame, beat)
                b.plot_ms = plan["plot_ms"]
                b.pick = None
                unit.start(tick, **e["start"], dry_ms=plan["dry_ms"], plot_ms=b.plot_ms)
            else:
                if i % 50 == 0:
                    beat += 1
                    e.update(beat=beat)
                adjustment = now - b.now - 2
                for motor in b.unit.intents().get("forward", ()):
                    b.motor_time[motor] += adjustment
                b.now += adjustment
                reply = b.advance()
                if reply:
                    e.update(reply=list(reply))
                unit.tick(tick, b.frame, beat, reply)
            if b.unit.fault:
                raise RuntimeError(b.unit.fault)
        if len(e) > 1:
            plan["events"].append(e)
        previous = snapshot(i, b.frame, previous)
        yield previous
        i += 1


def encode(row):
    return json.dumps(row, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--pages", type=int, choices=range(1, 11), default=1)
    args = parser.parse_args()
    args.directory.mkdir(exist_ok=False)
    plan = {}
    with (args.directory / "scans.jsonl").open("w") as out:
        for row in trial(plan, args.pages):
            out.write(encode(row))
    (args.directory / "host.json").write_text(json.dumps(plan, indent=2) + "\n")
