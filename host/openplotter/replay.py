"""Replay CAD sheet transport and the real batch sequence on an isolated virtual link."""

import argparse
import json
from math import isfinite
from pathlib import Path

from .batch import Coordinator, load
from .job import program
from .stream import Controller, require_park
from .virtual import FAULTS, VirtualLink

# Each tuple ends with the evidence for one coordinator transition. Every
# intermediate event matters, e.g. the grit must release before exit clearance.
EVENTS = {
    "inspect": ("path clear",),
    "support": ("supports closed",),
    "pickup": ("picker touches", "separator engaged", "picker parked", "single sheet"),
    "register": (
        "relay entry",
        "relay engaged",
        "separator clear",
        "first edge",
        "both edges",
        "register command",
        "grit engaged",
        "relay raised",
        "registered",
    ),
    "dry": ("dry complete",),
    "eject": ("exit occupied",),
    "clear": ("exit engaged", "grit raised", "exit clear"),
    "drop": ("exit raised", "wings open"),
    "settle": ("drop confirmed",),
    "close": ("wings closed",),
}


POCKET_EVENTS = {
    **EVENTS,
    "support": ("pocket fitted", "stack clear"),
    "drop": ("exit raised", "drop beam broken", "drop beam clear"),
    "settle": ("sheet seated",),
    "close": ("pocket ready",),
}


class MissingEvidence(Exception):
    pass


class Transport:
    """Single-use cursor over CAD events. Stop at the first missing confirmation."""

    def __init__(self, report, remaining):
        if not isinstance(report, dict) or not isinstance(report.get("inputs"), dict):
            raise TypeError("expected a transport report")
        inputs = report["inputs"]
        self.report = report
        self.cycles = inputs.get("cycles")
        self.events = report.get("events")
        self.count = inputs.get("sheets")
        if not (
            type(self.count) is int
            and self.count == remaining <= 10
            and type(self.cycles) is int
            and 1 <= self.cycles <= 200
            and isinstance(self.events, list)
        ):
            raise ValueError("expected CAD events for each remaining sheet, up to ten")
        self.index = 0
        self.time = 0.0

    def take(self, sheet, expected, cycle=None):
        if self.index >= len(self.events):
            raise MissingEvidence(f"missing {expected}")
        item = self.events[self.index]
        self.index += 1
        if (
            not isinstance(item, dict)
            or type(item.get("sheet")) is not int
            or item["sheet"] != sheet
        ):
            raise MissingEvidence(f"wrong sheet at {expected}")
        t = item.get("t_s")
        if type(t) not in (int, float) or not isfinite(t) or t < self.time:
            raise MissingEvidence(f"invalid clock at {expected}")
        self.time = t
        name = item.get("event")
        if name == "hold":
            raise MissingEvidence(item.get("reason") or "transport hold")
        if name == "thickness check" and item.get("sheets_seen") == 2:
            raise MissingEvidence("double sheet")
        if name != expected or cycle is not None and item.get("cycle") != cycle:
            raise MissingEvidence(f"expected {expected}, got {name}")
        return item

    def check_shuttle(self, sheet):
        for cycle in range(1, self.cycles + 1):
            self.take(sheet, "turnaround", cycle)
            back = self.take(sheet, "return", cycle)
            error = back.get("error_mm")
            if type(error) not in (int, float) or not abs(error) <= 0.2:
                raise MissingEvidence("return drift")

    def check_count(self, sheet):
        report = self.report
        count = report.get("completed")
        if type(count) is not int or not sheet <= count <= self.count:
            raise MissingEvidence("inconsistent transport count")
        if sheet == self.count and (
            self.index != len(self.events)
            or report.get("ok") is not True
            or report.get("fault") is not None
            or report.get("elapsed_s") != self.time
        ):
            raise MissingEvidence("inconsistent end of transport report")


class Replay(Coordinator):
    def __init__(self, queue, *, receiver="wings"):
        super().__init__(queue, receiver=receiver)
        self.required = POCKET_EVENTS if receiver == "pocket" else EVENTS
        self.timeline = []

    def play(
        self,
        report,
        *,
        stream_fault=None,
        fault_sheet=1,
        fault_at=1,
        stock=10,
        space=10,
    ):
        """Consume one fresh CAD report, numbered from 1 for the remaining pages."""
        if self.phase != "inspect":
            raise RuntimeError(f"queue is {self.phase}")
        offset = self.completed
        remaining = self.queue.size - offset
        if not all(type(n) is int and 0 <= n <= 10 for n in (stock, space)):
            raise ValueError("stock and free tray places must be in 0..10")
        if (stream_fault is not None and stream_fault not in FAULTS) or not (
            type(fault_sheet) is int
            and 1 <= fault_sheet <= remaining
            and type(fault_at) is int
            and fault_at >= 1
        ):
            raise ValueError("invalid simulated stream fault")
        if stream_fault and fault_at > len(
            program(self.queue.page(offset + fault_sheet).drawing)[0]
        ):
            raise ValueError("stream fault beyond the end of the program")
        tape = Transport(report, remaining)
        if report["inputs"].get("receiver", "wings") != self.receiver:
            raise ValueError("transport receiver does not match coordinator")
        while self.phase not in ("done", "held"):
            local = self.completed + 1 - offset
            phase = self.phase
            start = tape.time
            link = None
            try:
                if phase == "inspect":
                    if local > stock:
                        raise MissingEvidence("empty hopper")
                    if local > space:
                        raise MissingEvidence("full tray")
                if phase == "plot":
                    # The shuttle checks tracking only. Replace this interval
                    # with the actual drawing's controller time, once per page.
                    tape.check_shuttle(local)
                    link = VirtualLink(
                        fault=stream_fault if local == fault_sheet else None,
                        fault_at=fault_at,
                    )
                    controller = Controller(link, clock=link)
                    require_park(controller.wait_state("Idle"))
                    controller.send(program(self.job.drawing)[0])
                    delay = link.result.seconds
                else:
                    for expected in self.required[phase]:
                        tape.take(local, expected)
                    delay = tape.time - start
                    # CAD stores an absolute clock. Subtraction can lose a few
                    # nanoseconds for a fractional dry interval on later pages.
                    if phase == "dry" and 0 < self.queue.dry_seconds - delay <= 1e-9:
                        delay = self.queue.dry_seconds
                    if phase == "close":
                        tape.check_count(local)
                self.confirm(self.sequence[phase], delay)
            except (MissingEvidence, RuntimeError, OSError) as exc:
                delay = link.result.seconds if link else tape.time - start
                self.confirm(f"hold ({exc})", delay)
            self.timeline.append(
                {
                    "sheet": offset + local,
                    "phase": phase,
                    "event": self.fault or self.sequence[phase],
                    "t_s": self.elapsed,
                }
            )
        return self


def replay(queue, report, **options):
    inputs = report.get("inputs") if isinstance(report, dict) else None
    receiver = inputs.get("receiver", "wings") if isinstance(inputs, dict) else "wings"
    return Replay(queue, receiver=receiver).play(report, **options)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("--stream-fault", choices=FAULTS)
    parser.add_argument("--fault-sheet", type=int, default=1)
    parser.add_argument("--fault-at", type=int, default=1)
    args = parser.parse_args()
    try:
        result = replay(
            load(args.manifest),
            json.loads(args.report.read_text(encoding="utf8")),
            stream_fault=args.stream_fault,
            fault_sheet=args.fault_sheet,
            fault_at=args.fault_at,
        )
    except (TypeError, ValueError, OSError, OverflowError) as exc:
        parser.error(str(exc))
    print(
        json.dumps(
            {
                "phase": result.phase,
                "completed": result.completed,
                "elapsed_s": result.elapsed,
                "fault": result.fault,
                "timeline": result.timeline,
            },
            indent=2,
            allow_nan=False,
        )
    )
    return int(result.fault is not None)


if __name__ == "__main__":
    raise SystemExit(main())
