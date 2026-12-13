"""Check the stroke direction solver against exhaustive small drawings."""

import unittest
from collections import Counter
from itertools import pairwise, product
from math import dist
from random import Random

from openplotter.job import Layer
from openplotter.optimise import compare
from openplotter.paper_order import orient


def score(paths):
    previous = (0, 0)
    direction = 0
    value = 0.0
    for path in [*paths, [(0, 0)]]:
        value += 0.25 * dist(previous, path[0])
        for p in path:
            dy = p[1] - previous[1]
            value += abs(dy) + 3 * (dy * direction < 0)
            direction = dy or direction
            previous = p
    return value


def edges(paths):
    return Counter(tuple(sorted(edge)) for path in paths for edge in pairwise(path))


class Directions(unittest.TestCase):
    def test_exhaustive(self):
        random = Random(49)
        for _ in range(60):

            def point():
                return (random.randrange(9), random.randrange(4))

            a, b, c = point(), point(), point()
            ring = [a, b, c, a]
            paths = [[point(), point()] for _ in range(5)]
            paths.insert(2, ring)
            choices = [
                [p, p[::-1]]
                if p[0] != p[-1]
                else [p[i:] + p[1 : i + 1] for i in range(len(p) - 1)]
                for p in paths
            ]
            best = min(score(list(route)) for route in product(*choices))
            chosen = orient(Layer(1, "red", paths))
            self.assertAlmostEqual(score(chosen.paths), best)
            self.assertEqual(edges(paths), edges(chosen.paths))

    def test_horizontal_carries_direction(self):
        paths = [
            [(0, 8), (1, 2)],
            [(10, 4), (20, 4)],
            [(20, 4), (22, 4)],
            [(20, 3), (30, 9)],
        ]
        chosen = orient(Layer(1, "blue", paths))
        best = min(score(list(p)) for p in product(*[[x, x[::-1]] for x in paths]))
        self.assertAlmostEqual(score(chosen.paths), best)

    def test_closed_seam(self):
        ring = [(8, 8), (8, 0), (2, 0), (2, 8), (8, 8)]
        paths = [ring, ring]
        layer = Layer(3, "blue", paths)
        baseline, choice = compare(layer, paper=True, directions=True)
        self.assertLess(choice.paper, baseline.paper)
        self.assertLessEqual(choice.turns, baseline.turns)
        self.assertLessEqual(choice.seconds, baseline.seconds)
        self.assertLessEqual(choice.travel, baseline.travel)
        self.assertEqual(edges(paths), edges(choice.layer.paths))
        self.assertEqual(choice.layer.number, 3)
        self.assertEqual(choice.layer.color, "blue")
        self.assertEqual(ring[0], (8, 8))

    def test_no_change(self):
        layer = Layer(1, "red", [[(1, 0), (2, 0)]])
        default, best = compare(layer, paper=True, directions=True)
        self.assertIs(default, best)
        with self.assertRaises(ValueError):
            orient(layer, samples=0)
