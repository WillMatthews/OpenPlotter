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
