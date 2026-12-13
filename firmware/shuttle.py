"""Generate a relative, Y-only paper tracking test. No connection to hardware."""

import argparse
from math import isfinite


def program(cycles=200, stroke=180.0, speed=20.0, interval=20):
    if not 1 <= cycles <= 200 or not 1 <= interval <= 200:
        raise ValueError("cycles and interval must be in 1..200")
    if not 1 <= stroke <= 195 or not 0 < speed <= 250:
        raise ValueError("stroke must be 1..195 mm and speed in (0, 250] mm/s")
    feed = round(speed * 60, 2)
    if not feed:
        raise ValueError("feed rounds to zero")
    yield "G21 G94 G91"
    for i in range(1, cycles + 1):
        yield f"G1 Y{stroke:.3f} F{feed:.2f}"
        yield f"G1 Y-{stroke:.3f}"
        if i % interval == 0 and i < cycles:
            yield "M0"
    yield "G90"
    yield "M2"


def calibrated_steps(current, requested, measured):
    if not all(isfinite(n) and n > 0 for n in (current, requested, measured)):
        raise ValueError("steps and lengths must be finite and positive")
    return current * requested / measured


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cycles", type=int, default=200)
    parser.add_argument("--stroke", type=float, default=180.0, help="mm")
    parser.add_argument("--speed", type=float, default=20.0, help="mm/s")
    parser.add_argument("--interval", type=int, default=20, help="pause every N cycles")
    try:
        print("\n".join(program(**vars(parser.parse_args()))))
    except ValueError as exc:
        parser.error(str(exc))
