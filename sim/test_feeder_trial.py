import unittest
from dataclasses import replace
from pathlib import Path

from openplotter.batch import load

from sim.feeder_trial import FAULTS, rehearse


class FeederQueue(unittest.TestCase):
    def test_queue_and_fault_latches(self):
        queue = load(Path(__file__).resolve().parents[1] / "examples/batch.json")
        queue = replace(
            queue, dry_seconds=0.101, jobs=(replace(queue.jobs[-1], copies=2),)
        )
        log = []
        result = rehearse(queue, trace=log.append)
        self.assertEqual((result.phase, result.completed, len(log)), ("done", 2, 22))
        for fault in FAULTS:
            with self.subTest(fault=fault):
                log.clear()
                result = rehearse(queue, trace=log.append, fault=fault, sheet=2)
                self.assertEqual((result.phase, result.completed), ("held", 1))
                self.assertLess(len(log), 22)

    def test_pocket_confirmations_and_faults(self):
        from openplotter.batch import POCKET_SEQUENCE

        from sim.feeder_trial import POCKET_FAULTS

        q = load(Path(__file__).resolve().parents[1] / "examples/batch.json")
        q = replace(q, dry_seconds=0.1, jobs=(replace(q.jobs[-1], copies=2),))
        log = []
        run = rehearse(q, receiver="pocket", trace=log.append)
        self.assertEqual((run.phase, run.completed), ("done", 2))
        self.assertEqual(
            [line.split()[-1] for line in log], list(POCKET_SEQUENCE.values()) * 2
        )
        for fault in POCKET_FAULTS:
            with self.subTest(fault=fault):
                log.clear()
                result = rehearse(
                    q, receiver="pocket", fault=fault, sheet=2, trace=log.append
                )
                self.assertEqual((result.phase, result.completed), ("held", 1))
                self.assertLess(len(log), 22)
        for receiver, fault in (("wings", "no-seat"), ("pocket", "stuck-wing")):
            with self.assertRaises(ValueError):
                rehearse(q, receiver=receiver, fault=fault)
