"""Offline byte-level rehearsal of OpenPlotter's restricted FluidNC dialect."""

import argparse
from dataclasses import dataclass, field
from math import dist, hypot, isfinite, sqrt
from pathlib import Path

from .job import HEIGHT, WIDTH, prepare, program
from .stream import Controller

XYZ = tuple[float, float, float]
PARK = (2.0, 0.0, 4.0)
LIMITS = ((2.0, WIDTH + 2.0), (0.0, float(HEIGHT)), (0.0, 4.0))
ACCEL = (250.0, 200.0, 500.0)
FAULTS = {
    "alarm": b"ALARM:2",
    "reset": b"Grbl 3.0 [FluidNC]",
    "error": b"error:9",
    "disconnect": b"",
    "timeout": None,
}


@dataclass(frozen=True)
class Move:
    start: XYZ
    end: XYZ
    seconds: float
    drawing: bool
    entry: float = 0.0
    peak: float = 0.0
    exit: float = 0.0
    acceleration: float = 0.0

    def at(self, seconds: float) -> XYZ:
        """XYZ at a time local to this move. Clamp samples to its endpoints."""
        if seconds <= 0 or self.start == self.end:
            return self.start
        if seconds >= self.seconds:
            return self.end
        a = self.acceleration
        up = (self.peak - self.entry) / a
        down = (self.peak - self.exit) / a
        left = self.seconds - seconds
        length = dist(self.start, self.end)
        if seconds < up:
            distance = seconds * (self.entry + a * seconds / 2)
        elif left < down:
            distance = length - left * (self.exit + a * left / 2)
        else:
            distance = self.peak * seconds - a * up * up / 2
        return tuple(
            s + (e - s) * distance / length for s, e in zip(self.start, self.end)
        )


@dataclass
class Result:
    moves: list[Move] = field(default_factory=list)
    position: XYZ = PARK
    seconds: float = 0.0
    stalls: int = 0
    peak_depth: int = 0
    status: list[str] = field(default_factory=list)


def axis_limit(unit, limits):
    return min(limit / abs(u) for limit, u in zip(limits, unit) if u)


@dataclass
class Block:
    start: XYZ
    end: XYZ
    length: float
    unit: XYZ
    accel: float
    speed: float
    junction: float

    def profile(self, entry, exit_speed):
        peak = min(
            self.speed, sqrt(self.accel * self.length + (entry**2 + exit_speed**2) / 2)
        )
        up = (peak - entry) / self.accel
        down = (peak - exit_speed) / self.accel
        cruise = max(
            0.0, self.length - (entry + peak) * up / 2 - (peak + exit_speed) * down / 2
        )
        return Move(
            self.start,
            self.end,
            up + down + cruise / peak,
            self.start[2] == self.end[2] == 0,
            entry,
            peak,
            exit_speed,
            self.accel,
        )


def junction_speed(prev, unit, speed):
    # Tangent blend radius implied by 0.01 mm of deviation at a corner.
    turn = tuple(a - b for a, b in zip(unit, prev.unit))
    bend = hypot(*turn)
    if bend < 0.0001:
        return min(speed, prev.speed)
    a = axis_limit((d / bend for d in turn), ACCEL)
    cosine = sqrt(max(0.0, 1 - (bend / 2) ** 2))
    return min(speed, prev.speed, sqrt(a * 0.01 * cosine / (1 - cosine)))


class Planner:
    """Commit only the head of a bounded queue when a slot must be freed."""

    def __init__(self, capacity, result):
        self.capacity = capacity
        self.result = result
        self.pending = []
        self.target = PARK
        self.entry = 0.0
        self.finish = 0.0

    def enqueue(self, end, feed):
        if not all(lo <= v <= hi for v, (lo, hi) in zip(end, LIMITS)):
            raise ValueError("axis limit exceeded")
        length = dist(self.target, end)
        if not length:
            return
        unit = tuple((b - a) / length for a, b in zip(self.target, end))
        accel = axis_limit(unit, ACCEL)
        speed = min(feed / 60, axis_limit(unit, (40.0, 40.0, 40.0)))
        if len(self.pending) == self.capacity:
            self.result.stalls += 1
            self.commit()
        junction = (
            junction_speed(self.pending[-1], unit, speed) if self.pending else 0.0
        )
        self.pending.append(
            Block(self.target, end, length, unit, accel, speed, junction)
        )
        self.target = end
        self.result.peak_depth = max(self.result.peak_depth, len(self.pending))

    def commit(self):
        head = self.pending.pop(0)
        # Must be able to stop at the queued tail and reach the first corner.
        speed = 0.0
        for b in reversed(self.pending):
            speed = min(b.junction, sqrt(speed**2 + 2 * b.accel * b.length))
        speed = min(speed, sqrt(self.entry**2 + 2 * head.accel * head.length))
        move = head.profile(self.entry, speed)
        self.result.moves.append(move)
        self.finish += move.seconds
        self.entry = speed

    def drain(self, dwell=0.0):
        while self.pending:
            self.commit()
        if dwell:
            self.result.moves.append(
                Move(self.target, self.target, dwell, self.target[2] == 0)
            )
            self.finish += dwell


class VirtualLink:
    """Socket and virtual clock for the real sender. One outstanding line."""

    def __init__(self, capacity=15, chunk=9, fault=None, fault_at=1):
        if not all(type(x) is int and x >= 1 for x in (capacity, chunk, fault_at)) or (
            fault is not None and fault not in FAULTS
        ):
            raise ValueError("invalid simulation options")
        self.result = Result()
        self.planner = Planner(capacity, self.result)
        self.chunk = chunk
        self.fault = fault
        self.fault_at = fault_at
        self.lines = 0
        self.responses = bytearray()
        self.ack_pending = False
        self.failure = None
        self.cursor = 0
        self.started = 0.0

    def monotonic(self):
        return self.result.seconds

    def sleep(self, seconds):
        self.result.seconds += seconds
        while self.cursor < len(self.result.moves):
            move = self.result.moves[self.cursor]
            if self.started + move.seconds > self.result.seconds:
                self.result.position = move.at(self.result.seconds - self.started)
                return
            self.result.position = move.end
            self.started += move.seconds
            self.cursor += 1

    def settimeout(self, seconds):
        self.timeout = seconds

    def recv(self, size):
        if self.failure == "disconnect":
            return b""
        if not self.responses:
            wait = self.planner.finish - self.monotonic()
            if not self.ack_pending or wait > self.timeout:
                self.sleep(self.timeout)
                raise TimeoutError
            self.sleep(max(0.0, wait))
            self.responses.extend(b"ok\r\n")
            self.ack_pending = False
        count = min(size, self.chunk)
        data = self.responses[:count]
        del self.responses[:count]
        return bytes(data)

    def sendall(self, data):
        if self.failure:
            return
        if data == b"?":
            if not self.ack_pending:
                self.planner.drain()
            state = "Run" if self.monotonic() < self.planner.finish else "Idle"
            coord = ",".join(f"{v:.3f}" for v in self.result.position)
            status = f"<{state}|MPos:{coord}>"
            self.result.status.append(status)
            self.responses.extend(status.encode() + b"\r\n")
            return
        self.lines += 1
        if self.fault and self.lines == self.fault_at:
            self.failure = self.fault
            if FAULTS[self.fault]:
                self.responses.extend(FAULTS[self.fault] + b"\r\n")
            return
        try:
            self.parse(data.decode("ascii").strip())
        except ValueError as exc:
            self.responses.extend(f"error: line {self.lines} {exc}\r\n".encode())
            return
        self.ack_pending = True

    def parse(self, line):
        if line == "G21 G90 G94":
            return
        if line == "M2":
            self.planner.drain()
            return
        if line.startswith("G4 P"):
            delay = float(line[4:])
            if not isfinite(delay) or delay < 0:
                raise ValueError("invalid dwell")
            self.planner.drain(delay)
            return
        words = line.split()
        if words[:2] != ["G53", "G1"] or not words[2:]:
            raise ValueError("unsupported command")
        if "".join(w[0] for w in words[2:]) not in ("XF", "YF", "XYF", "ZF"):
            raise ValueError("expected XY or Z and feed")
        feed = float(words[-1][1:])
        if not isfinite(feed) or feed <= 0:
            raise ValueError("invalid feed")
        target = list(self.planner.target)
        for word in words[2:-1]:
            target["XYZ".index(word[0])] = float(word[1:])
        self.planner.enqueue(tuple(target), feed)


def run(commands, **options) -> Result:
    """Exercise Controller.send on an isolated virtual machine starting at park."""
    link = VirtualLink(**options)
    Controller(link, clock=link).send(commands)
    if link.fault is not None and link.lines < link.fault_at:
        raise ValueError("fault line is beyond the end of the program")
    return link.result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg", type=Path)
    parser.add_argument("--actual-size", action="store_true")
    parser.add_argument("--capacity", type=int, default=15)
    parser.add_argument("--fault", choices=FAULTS)
    parser.add_argument("--fault-at", type=int, default=1)
    args = parser.parse_args()
    try:
        for layer in prepare(args.svg, fit=not args.actual_size):
            result = run(
                program(layer)[0],
                capacity=args.capacity,
                fault=args.fault,
                fault_at=args.fault_at,
            )
            print(
                f"Layer {layer.number}   {result.seconds:.2f} s   {len(result.moves)} moves and dwells   {result.stalls} planner waits   parked {result.position}"
            )
    except (RuntimeError, OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
