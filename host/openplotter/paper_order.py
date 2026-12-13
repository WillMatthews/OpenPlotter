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
