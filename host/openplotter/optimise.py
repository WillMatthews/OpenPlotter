"""Compare whole-path ordering offline. The regular plot and batch tools are unchanged."""

import argparse
from dataclasses import dataclass, replace
from math import dist
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

import vpype as vp
from vpype_cli import execute

from .job import Layer, prepare, preview, program
from .paper_order import exchange, feed, orient
from .virtual import run

MAX_TWO_OPT = 1000
PARK = (0, 0)  # In drawing coordinates, before the 2 mm X offset.


@dataclass(frozen=True)
class Trial:
    name: str
    layer: Layer
    travel: float
    seconds: float
    paper: float
    turns: int


def measure(name, layer):
    commands, _, _ = program(layer)
    result = run([*commands, "M2"])
    travel = sum(
        dist(move.start[:2], move.end[:2]) for move in result.moves if not move.drawing
    )
    return Trial(name, layer, travel, result.seconds, *feed(result.moves))


def rotate(layer: Layer) -> Layer:
    """Break the cyclic path order where insertion of park costs least."""
    paths = layer.paths

    def extra(i):
        a, b = paths[i - 1][-1], paths[i][0]
        return dist(a, PARK) + dist(PARK, b) - dist(a, b)

    start = min(range(len(paths)), key=extra)
    return replace(layer, paths=paths[start:] + paths[:start])


def two_opt(layer: Layer) -> Layer:
    # Only endpoints affect sorting. Tag each with an interior index and
    # orientation markers to recover exact paths, even for closed strokes.
    paths = layer.paths
    lines = vp.LineCollection(
        [
            [complex(*path[0]), complex(i, 1), complex(i, -1), complex(*path[-1])]
            for i, path in enumerate(paths)
        ]
    )
    doc = execute("linesort --two-opt --passes 3", vp.Document(lines))
    ordered = []
    remaining = set(range(len(paths)))
    for line in doc.layers[1]:
        marker = line[1]
        if marker.real not in remaining or abs(marker.imag) != 1:
            raise ValueError("invalid path marker from vpype")
        remaining.remove(marker.real)
        path = paths[int(marker.real)]
        ordered.append(path if marker.imag > 0 else path[::-1])
    if remaining:
        raise ValueError("incomplete path order from vpype")
    return replace(layer, paths=ordered)


def compare(layer: Layer, *, allow_flip=False, paper=False, directions=False):
    """Keep default order on ties and whenever candidates cost more time."""
    baseline = measure("default", layer)
    best = baseline
    candidates = [("rotate", rotate(layer))]
    if allow_flip and 2 <= len(layer.paths) <= MAX_TWO_OPT:
        candidates.append(("two-opt+rotate", rotate(two_opt(layer))))
    if paper and 2 <= len(layer.paths) <= MAX_TWO_OPT:
        candidates.extend(
            (name + "+exchange", exchange(source))
            for name, source in [("default", layer), *candidates]
        )
    for name, candidate in candidates:
        if candidate.paths != layer.paths:
            trial = measure(name, candidate)
            if paper:
                if (
                    trial.seconds <= baseline.seconds + 1e-6
                    and trial.travel <= baseline.travel + 1e-6
                    and trial.turns <= baseline.turns
                    and trial.paper <= baseline.paper
                    and (trial.paper, trial.turns, trial.seconds)
                    < (best.paper, best.turns, best.seconds)
                ):
                    best = trial
            elif (
                trial.seconds < best.seconds - 1e-6 and trial.travel <= baseline.travel
            ):
                best = trial
    if directions:
        # Optimise the whole stroke chain in one pass. Always compare the
        # emitted motion with the original before accepting the change.
        candidate = orient(best.layer)
        if candidate.paths != best.layer.paths:
            trial = measure(best.name + "+directions", candidate)
            if (
                trial.seconds <= baseline.seconds + 1e-6
                and trial.travel <= baseline.travel + 1e-6
                and trial.turns <= best.turns
                and trial.paper <= best.paper
                and (trial.paper, trial.turns, trial.seconds)
                < (best.paper, best.turns, best.seconds)
            ):
                best = trial
    return baseline, best


def benchmark_svg():
    """Two independent fields of small, shuffled strokes."""
    rng = Random(4892)
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="260mm" height="195mm" viewBox="0 0 260 195">'
    ]
    for color in ("#146886", "#f56223"):
        lines.append(f'<g stroke="{color}" fill="none">')
        for _ in range(120):
            x, y = rng.randrange(2, 253), rng.randrange(2, 188)
            lines.append(f'<path d="M{x} {y} l3 1 1 3"/>')
        lines.append("</g>")
    return "\n".join([*lines, "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg", type=Path, nargs="?", help="omit for generated example")
    parser.add_argument("--layer", default="all")
    parser.add_argument("--actual-size", action="store_true")
    parser.add_argument(
        "--two-opt", action="store_true", help="also allow reversing strokes"
    )
    parser.add_argument(
        "--paper",
        action="store_true",
        help="prioritise less paper travel with no extra reversals",
    )
    parser.add_argument(
        "--directions",
        action="store_true",
        help="permit reversing strokes and moving the start of closed loops to reduce feed",
    )
    parser.add_argument("--out", type=Path, help="export to a new directory")
    args = parser.parse_args()
    try:
        with TemporaryDirectory() as tmp:
            path = args.svg or Path(tmp) / "benchmark.svg"
            if args.svg is None:
                path.write_text(benchmark_svg(), encoding="utf8")
            raw = prepare(path, args.layer, not args.actual_size, sort=False)
            default = prepare(path, args.layer, not args.actual_size)
            chosen = []
            for before, layer in zip(raw, default, strict=True):
                print(f"Layer {layer.number} {layer.color}   {len(layer.paths)} paths")
                if args.two_opt and len(layer.paths) > MAX_TWO_OPT:
                    print(f"  two-opt skipped above {MAX_TWO_OPT} paths")
                baseline, best = compare(
                    layer,
                    allow_flip=args.two_opt,
                    paper=args.paper or args.directions,
                    directions=args.directions,
                )
                for trial in (
                    measure("before sort", before),
                    baseline,
                    replace(best, name="selected " + best.name),
                ):
                    print(
                        f"  {trial.name:24} {trial.travel:9.1f} mm up   {trial.seconds:8.1f} s simulated   {trial.paper:9.1f} mm feed   {trial.turns} reversals"
                    )
                chosen.append(best.layer)
            if args.out:
                args.out.mkdir(parents=True)
                if args.svg is None:
                    (args.out / path.name).write_text(benchmark_svg(), encoding="utf8")
                preview(chosen, args.out / f"{path.stem}.png")
                for layer in chosen:
                    commands, _, _ = program(layer)
                    (args.out / f"{path.stem}-{layer.number}.nc").write_text(
                        "\n".join([*commands, "M2", ""]), encoding="ascii"
                    )
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
