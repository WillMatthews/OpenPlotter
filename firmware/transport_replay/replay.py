"""Run the pocket transport state machine against a recorded USB log. Never transmits."""

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

from firmware.diagnostic.view import describe
from firmware.transport_control import HEARTBEAT, Transport

from .scans import Decoder, integer, require, vector


def distinct(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), "duplicate JSON field")
    return data


def lines(stream):
    for i, row in enumerate(stream, 1):
        require(
            len(row) <= 4096 and row.endswith("\n"),
            f"incomplete or oversize record {i}",
        )
        yield json.loads(row, object_pairs_hook=distinct)


@dataclass(frozen=True)
class Plan:
    """Timing only. No artwork, plot program, device address or live command."""

    size: int
    dry_seconds: float
    seconds: float

    def page(self, index):
        require(1 <= index <= self.size, "sheet limit")
        return self


def coordinator(plan):
    from openplotter.batch import Coordinator

    class WithDatum(Coordinator):
        @property
        def duration(self):
            return 25.0 if self.phase == "register" else super().duration

    return WithDatum(plan, receiver="pocket")


def schedule(data):
    require(
        type(data) is dict and set(data) == {"pages", "plot_ms", "dry_ms", "events"},
        "timing plan keys",
    )
    plan = Plan(
        integer(data["pages"], "pages", 1, 10),
        integer(data["dry_ms"], "dry_ms", 0, 86400000) / 1000,
        integer(data["plot_ms"], "plot_ms", 1, 86400000) / 1000,
    )
    events = {}
    last = -1
    require(type(data["events"]) is list and data["events"], "expected host events")
    for e in data["events"]:
        require(
            type(e) is dict
            and not set(e) - {"us", "start", "reply", "beat"}
            and len(e) >= 2,
            "unexpected host fields",
        )
        last = integer(e["us"], "host timestamp", last + 1)
        if "start" in e:
            require(
                e["start"] == {"path_clear": True, "tray_free": True}
                and all(v is True for v in e["start"].values()),
                "manual clearances required",
            )
            require(
                "beat" in e and "reply" not in e,
                "explicit fresh heartbeat required at start",
            )
        if "beat" in e:
            integer(e["beat"], "beat", 1)
        if "reply" in e:
            ticket, name = vector(e["reply"], 2, "reply")
            integer(ticket, "ticket", 1)
            require(type(name) is str, "reply name")
        events[last] = e
    return plan, events


class Replay:
    """One trace, one timebase. First error latches permanently."""

    def __init__(self, profile, plan=None):
        self.reader = Decoder(profile)
        self.unit = Transport(
            4096, receiver="pocket", edge_bounds=self.reader.edges, ticks_per_ms=1000
        )
        self.events = {}
        self.host = None
        if plan is not None:
            queue, self.events = schedule(plan)
            self.host = coordinator(queue)
            self.dry = plan["dry_ms"]
            self.plot = plan["plot_ms"]
        self.beat = 0
        self.beat_us = None
        self.samples = 0
        self.transitions = []
        self.last_us = None
        self.inputs = {}

    def record(self, now):
        u = self.unit
        self.transitions.append(
            {
                "us": self.last_us,
                "ms": None if now is None else (now - self.reader.origin) / 1000,
                "state": u.state,
                "confirm": u.confirmation,
                "request": u.request,
                "mock": u.intents(),
                "fault": u.fault,
            }
        )

    def halt(self, reason):
        u = self.unit
        u.stop(reason)
        if self.host and self.host.phase not in ("held", "done"):
            self.host.confirm("transport held", 0)
        self.record(u.last)

    def feed(self, row):
        u = self.unit
        if u.state == "held":
            return False
        self.samples += 1
        try:
            self.last_us = row.get("us") if type(row) is dict else None
            now, self.inputs = self.reader.decode(row)
            e = self.events.pop(self.last_us, {})
            if self.events:
                require(
                    next(iter(self.events)) > self.last_us,
                    "host timestamp does not match scan",
                )
            if u.active:
                require(
                    self.beat_us is not None
                    and self.last_us - self.beat_us <= HEARTBEAT * 1000,
                    "heartbeat timeout",
                )
            if "beat" in e:
                self.beat_us = self.last_us
                require(e["beat"] > self.beat, "replayed heartbeat")
                self.beat = e["beat"]
            before = u.state
            reply = tuple(e["reply"]) if "reply" in e else None
            require(reply is None or u.active, "reply without active page")
            if before in ("edges", "register") and len(self.reader.edges_us) == 2:
                edge = self.reader.edges_us
                diff = edge["edge_right"] - edge["edge_left"]
                # Never round a partial millisecond of measured skew towards zero.
                bound = ((abs(diff) + 999) // 1000) * (1 if diff >= 0 else -1)
                require(
                    abs(diff) <= 8000 and self.reader.edges.accepts(bound),
                    "uncertain registration",
                )
            u.tick(
                now, self.inputs, self.beat, reply, sampled_at=self.reader.sampled_at
            )
            if u.fault:
                raise ValueError(u.fault)
            if "start" in e:
                require(
                    before == "disarmed" and self.host.phase == "inspect",
                    "unexpected start",
                )
                u.start(now, **e["start"], plot_ms=self.plot, dry_ms=self.dry)
                self.at = now
            if u.confirmation:
                self.host.confirm(u.confirmation, (now - self.at) / 1_000_000)
                require(not self.host.fault, self.host.fault)
                self.at = now
            if before != u.state or self.samples == 1 or u.confirmation:
                self.record(now)
        except (ValueError, TypeError, KeyError, RuntimeError, IndexError) as exc:
            self.halt(str(exc))
        return u.state != "held"

    def run(self, rows):
        require(
            not self.samples and self.unit.state == "disarmed", "create a fresh replay"
        )
        try:
            for r in rows:
                if not self.feed(r):
                    return self
            require(self.samples >= 4, "too few scans")
            require(not self.events, "missing host event scan")
            require(self.unit.state == "disarmed", "truncated active page")
            if self.host:
                require(
                    self.host.phase == "done"
                    and self.host.completed == self.unit.completed,
                    "incomplete host plan",
                )
        except (ValueError, TypeError, OSError, RecursionError) as exc:
            self.halt(str(exc))
        return self


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--inspect",
        action="store_true",
        help="decode sparse records only, no state machine",
    )
    mode.add_argument("--profile", type=Path, help="calibrated pocket inputs")
    parser.add_argument(
        "--plan", type=Path, help="optional recorded or synthetic host event sidecar"
    )
    args = parser.parse_args()

    def read(path):
        return json.loads(path.read_text(), object_pairs_hook=distinct)

    try:
        with args.trace.open(encoding="utf8") as f:
            if args.inspect:
                require(not args.plan, "inspection does not accept a plan")
                print("Inspection only. Events between records unknown.")
                for row in lines(f):
                    print(describe(row))
                return 0
            run = Replay(
                read(args.profile), read(args.plan) if args.plan else None
            ).run(lines(f))
        for event in run.transitions:
            print(json.dumps(event))
        print(
            json.dumps(
                {
                    "scans": run.samples,
                    "peak_gap_us": run.reader.max_gap,
                    "peak_age_us": run.reader.max_age,
                    "completed": run.unit.completed,
                    "state": run.unit.state,
                    "fault": run.unit.fault,
                    "last_valid_inputs": run.inputs,
                }
            )
        )
        return int(run.unit.state == "held")
    except (
        ValueError,
        TypeError,
        KeyError,
        OSError,
        RuntimeError,
        IndexError,
        RecursionError,
    ) as exc:
        print("Replay rejected:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
