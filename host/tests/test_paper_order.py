from collections import Counter
from random import Random
from unittest import TestCase
from unittest.mock import patch

from openplotter.job import Layer, program
from openplotter.optimise import MAX_TWO_OPT, compare, measure
from openplotter.paper_order import exchange, feed
from openplotter.virtual import PARK, run


class PaperOrder(TestCase):
    def test_feed_includes_return_skips_horizontal_and_lift(self):
        layer = Layer(1, "blue", [[(10, 4), (5, 4), (0, 2)], [(2, 2), (3, 1), (1, 2)]])
        result = run(program(layer)[0])
        self.assertEqual(feed(result.moves), (10, 3))
        self.assertEqual(result.position, PARK)

    def test_invariants(self):
        rng = Random(142)
        changes = 0
        for _ in range(12):
            paths = [
                [(rng.randrange(4), rng.randrange(5)) for _ in range(4)]
                for _ in range(13)
            ]
            ring = [(0, 1), (3, 2), (2, 1), (0, 1)]
            paths.extend([ring, ring, ring[::-1], [(2, 2), (4, 2)]])
            layer = Layer(3, "green", paths)
            original = program(layer)[0]
            sorted_layer = exchange(layer)
            self.assertEqual(
                Counter(map(tuple, sorted_layer.paths)), Counter(map(tuple, paths))
            )
            self.assertEqual((sorted_layer.number, sorted_layer.color), (3, "green"))
            before, after = compare(layer, paper=True)
            changes += after is not before
            self.assertLessEqual(after.seconds, before.seconds + 1e-6)
            self.assertLessEqual(after.travel, before.travel + 1e-6)
            self.assertLessEqual(after.paper, before.paper)
            self.assertLessEqual(after.turns, before.turns)
            self.assertEqual(program(layer)[0], original)
            self.assertEqual(run(program(after.layer)[0]).position, PARK)
            candidate = measure("exchange", sorted_layer)
            self.assertLessEqual(candidate.turns, before.turns)
            self.assertLessEqual(candidate.paper, before.paper)
            self.assertLessEqual(candidate.travel, before.travel + 1e-6)
        self.assertGreater(changes, 0)

    def test_cap_and_ties(self):
        path = [(0, 0), (2, 0)]
        with patch("openplotter.optimise.exchange", side_effect=AssertionError):
            for n in (1, MAX_TWO_OPT + 1):
                baseline, best = compare(Layer(1, "red", [path] * n), paper=True)
                self.assertIs(best, baseline)
