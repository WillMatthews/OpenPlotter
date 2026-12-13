"""Exchange adjacent runs of whole strokes to spare the paper drive."""

from dataclasses import replace
from itertools import pairwise
from math import dist

from .job import Layer

PARK = (0, 0)


def feed(moves):
    """Count travel in integer micrometres, ignoring stationary Y for direction."""
    last = total = turns = 0
    for move in moves:
        dy = round(1000 * move.end[1]) - round(1000 * move.start[1])
        if dy:
            total += abs(dy)
            turns += last * dy < 0
            last = dy
    return total / 1000, turns


def _key(path):
    # Internal turns are fixed. Only the first and last non-zero feeds of
    # each stroke can affect the change in turns when exchanging runs.
    first = last = 0
    for a, b in pairwise(path):
        d = b[1] - a[1]
        if d:
            last = d
            if not first:
                first = d
    return path[0], path[-1], first, last


def _turns(keys):
    y = last = turns = 0
    for a, b, first, end in keys:
        step = a[1] - y
        if step:
            turns += last * step < 0
            last = step
        if first:
            turns += last * first < 0
            last = end
        y = b[1]
    return turns + (last * y > 0)


def exchange(layer: Layer, window=12, passes=2):
    """A bounded neighbourhood search. Exchange A|B for B|A without flips."""
    paths = list(layer.paths)
    keys = list(map(_key, paths))
    turns = _turns(keys)
    n = len(paths)
    for _ in range(passes):
        changed = False
        for i in range(n - 1):
            a = keys[i - 1][1] if i else PARK
            b = keys[i][0]
            best = (0, 0.0)
            choice = None
            for j in range(i + 1, min(n, i + window)):
                c, d = keys[j - 1][1], keys[j][0]
                for k in range(j + 1, min(n, i + window) + 1):
                    e, f = keys[k - 1][1], keys[k][0] if k < n else PARK
                    # Only the three joins change, including park at the edges.
                    dy = round(
                        1000
                        * (
                            abs(a[1] - d[1])
                            + abs(e[1] - b[1])
                            + abs(c[1] - f[1])
                            - abs(a[1] - b[1])
                            - abs(c[1] - d[1])
                            - abs(e[1] - f[1])
                        )
                    )
                    if dy > best[0]:
                        continue
                    travel = (
                        dist(a, d)
                        + dist(e, b)
                        + dist(c, f)
                        - dist(a, b)
                        - dist(c, d)
                        - dist(e, f)
                    )
                    if travel > 1e-9 or (dy, round(travel, 8)) >= best:
                        continue
                    test = keys[:i] + keys[j:k] + keys[i:j] + keys[k:]
                    count = _turns(test)
                    if count <= turns:
                        best = (dy, round(travel, 8))
                        choice = j, k, test, count
            if choice:
                j, k, keys, turns = choice
                paths[i:k] = paths[j:k] + paths[i:j]
                changed = True
        if not changed:
            break
    return replace(layer, paths=paths)


def _options(path, samples):
    """Keep closed curves continuous and open a seam only at an existing vertex."""
    if path[0] != path[-1]:
        yield 0, False
        yield 0, True
        return
    n = len(path) - 1
    for i in range(min(n, samples)):
        yield i * n // min(n, samples), False


def _start(path, shift, reverse):
    if reverse:
        return path[::-1]
    if shift:
        return path[shift:] + path[1 : shift + 1]
    return path


def _sign(delta):
    return 1 if delta > 0 else -1 if delta < 0 else 0


def _profile(path):
    first = last = turns = 0
    for p, q in pairwise(path):
        sign = _sign(q[1] - p[1])
        if sign:
            first = first or sign
            turns += last * sign < 0
            last = sign
    return first, last, turns


def orient(layer: Layer, *, turn_mm=3.0, air_weight=0.25, samples=12):
    """Exact direction choice for fixed order and sampled closed-path starts.

    State is the current XY position and most recent nonzero feed direction.
    All paths retain the same internal Y travel, so only pen-up moves add
    variable feed distance. Include internal turns, which can change when a
    closed stroke starts at a different vertex. Charge park at both ends.
    """
    if samples < 1:
        raise ValueError("need at least one seam sample")
    states = {(PARK, 0): (0.0, None)}
    for path in layer.paths:
        next_states = {}
        for choice in _options(path, samples):
            line = _start(path, *choice)
            first, last, turns = _profile(line)
            for (end, previous), (cost, node) in states.items():
                dy = line[0][1] - end[1]
                step = _sign(dy)
                entered = step or previous
                changes = turns + (step * previous < 0) + (first * entered < 0)
                score = (
                    cost + abs(dy) + air_weight * dist(end, line[0]) + turn_mm * changes
                )
                state = line[-1], last or entered
                if state not in next_states or score < next_states[state][0]:
                    next_states[state] = (score, (node, choice))
        states = next_states

    def finish(item):
        (end, previous), (cost, _) = item
        return (
            cost
            + abs(end[1])
            + air_weight * dist(end, PARK)
            + turn_mm * (previous * end[1] > 0)
        )

    _, (_, node) = min(states.items(), key=finish)
    paths = []
    for path in reversed(layer.paths):
        node, choice = node
        paths.append(_start(path, *choice))
    return replace(layer, paths=paths[::-1])
