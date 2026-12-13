import unittest
from copy import deepcopy
from importlib.util import find_spec
from pathlib import Path

from openplotter.batch import Coordinator, load, simulate
from openplotter.replay import Replay, replay


class Pocket(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.queue = load(
            Path(__file__).resolve().parents[2] / "examples" / "batch.json"
        )

    def test_reject_wing_evidence(self):
        state = Coordinator(self.queue, receiver="pocket")
        state.confirm(state.sequence["inspect"], 0.1)
        state.confirm("supports_closed", 0.1)
        self.assertEqual(state.phase, "held")
        self.assertEqual(state.completed, 0)

    def test_missing_seat(self):
        state = simulate(
            self.queue,
            receiver="pocket",
            sheet=2,
            fault="no-seat",
            trace=lambda _: None,
        )
        self.assertEqual(state.completed, 1)
        self.assertEqual(state.phase, "held")
        self.assertIn("settle", state.fault)

    @unittest.skipUnless(
        find_spec("transport") and find_spec("cadquery"),
        "run with the combined CAD environment",
    )
    def test_strict_sequence(self):
        from transport import simulate as make

        report = make(3, receiver="pocket", dry_s=self.queue.dry_seconds)
        self.assertEqual(replay(self.queue, report).completed, 3)
        with self.assertRaises(ValueError):
            Replay(self.queue).play(report)
        for name in (
            "pocket fitted",
            "stack clear",
            "drop beam broken",
            "drop beam clear",
            "sheet seated",
            "pocket ready",
        ):
            altered = deepcopy(report)
            event = next(
                e for e in altered["events"] if e["sheet"] == 2 and e["event"] == name
            )
            event["event"] = "supports_closed"
            state = replay(self.queue, altered)
            self.assertEqual((state.phase, state.completed), ("held", 1))
