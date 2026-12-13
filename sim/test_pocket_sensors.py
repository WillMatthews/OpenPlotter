import math
import unittest
from pathlib import Path
from xml.etree import ElementTree

from sim.feeder_trial import Bench
from sim.pocket_sensors import (
    PAGE,
    PULSE,
    STACK,
    Z,
    diagram,
    event_times,
    one_page,
    sightline,
    tilted,
    top_at,
)


def window(t, grams):
    return [(t + i * 12.5, grams + 0.1 * (-1) ** i) for i in range(8)]


class PocketSensors(unittest.TestCase):
    def test_blind_corner(self):
        rear, front = sightline()
        self.assertAlmostEqual(rear - front, 125.22535, places=4)
        vertices = tilted()
        self.assertAlmostEqual(math.dist(*vertices[:2]), 297)
        self.assertAlmostEqual(math.dist(*vertices[1:3]), 210)
        self.assertTrue(all(abs(x) < 156.5 for x, z in vertices))
        self.assertLess(top_at(0), Z)
        self.assertGreater(top_at(135), Z)
        self.assertGreater(vertices[1][1], STACK)
        self.assertLess(top_at(0, 0), STACK)

    def test_one_change(self):
        for prior in range(10):
            grams = 292 + prior * PAGE
            pre = window(0, grams)
            post = window(170, grams + PAGE)
            self.assertTrue(one_page(pre, post))
            for delta in (0, 2 * PAGE, math.nan, math.inf):
                self.assertFalse(one_page(pre, window(170, grams + delta)))
            for bad in (
                post[:7],
                post[::-1],
                [post[-1]] * 8,
                post[:-1] + [(258, grams + 7)],
            ):
                self.assertFalse(one_page(pre, bad))
            self.assertFalse(one_page(post, pre))

    def test_timing(self):
        self.assertAlmostEqual(event_times(phase=12.5)[1], 312.8)
        self.assertGreater(event_times(10, guard_ms=400)[1], 500)
        self.assertGreater(event_times(phase=12.5, quiet_ms=310)[1], 500)

    def test_transport_budget(self):
        for rate in (80, 10):
            b = Bench(receiver="pocket")
            b.start()
            b.until("raise_exit")
            origin = b.now
            # Synthetic 220 ms falling edge plus 4 ms clear debounce.
            start = 224 + event_times(rate, 1000 / rate, guard_ms=4000 / rate)[0]

            def inject(bench, beat, reply, start=start, origin=origin):
                bench.frame["seat"] = start <= bench.now - origin < start + PULSE
                return beat, reply

            for _ in range(1300):
                b.scan(inject)
                if b.unit.fault or b.unit.state == "grip":
                    break
            if rate == 80:
                self.assertEqual(b.unit.state, "grip")
            else:
                self.assertIsNotNone(b.unit.fault)

    def test_diagram(self):
        ElementTree.fromstring(diagram())
        self.assertEqual(
            (Path(__file__).resolve().parents[1] / "docs/pocket-sensors.svg").read_text(
                encoding="utf-8"
            ),
            diagram(),
        )
