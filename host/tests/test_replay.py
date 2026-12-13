import unittest
from dataclasses import replace
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

from openplotter.batch import PHASES, load
from openplotter.job import program
from openplotter.replay import replay
from openplotter.virtual import FAULTS, VirtualLink, run

MANIFEST = Path(__file__).resolve().parents[2] / "examples" / "batch.json"


def report(pages=3, dry=15):
    """Minimal transport fixture. Times deliberately differ from CAD and plot times."""
    names = [
        "path clear",
        "supports closed",
        "picker touches",
        "separator engaged",
        "picker parked",
        "single sheet",
        "relay entry",
        "relay engaged",
        "separator clear",
        "first edge",
        "both edges",
        "register command",
        "grit engaged",
        "relay raised",
        "registered",
        "turnaround",
        "return",
        "dry complete",
        "exit occupied",
        "exit engaged",
        "grit raised",
        "exit clear",
        "exit raised",
        "wings open",
        "drop confirmed",
        "wings closed",
    ]
    events = []
    time = 0
    for n in range(1, pages + 1):
        for name in names:
            time += dry if name == "dry complete" else 1
            events.append(
                {"event": name, "sheet": n, "t_s": time, "error_mm": 0, "cycle": 1}
            )
    return {
        "inputs": {"sheets": pages, "cycles": 1},
        "events": events,
        "ok": True,
        "completed": pages,
        "elapsed_s": time,
        "fault": None,
    }


class BatchReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.queue = load(MANIFEST)

    def test_time_includes_actual_artwork_once(self):
        data = report()
        with patch("socket.create_connection", side_effect=AssertionError):
            result = replay(self.queue, data)
        self.assertEqual((result.phase, result.completed), ("done", 3))
        self.assertEqual([row["phase"] for row in result.timeline], list(PHASES) * 3)
        times = [
            run(program(self.queue.page(i).drawing)[0]).seconds for i in range(1, 4)
        ]
        self.assertGreater(times[0], times[2])
        self.assertAlmostEqual(result.elapsed, data["elapsed_s"] - 3 * 2 + sum(times))
        with self.assertRaises(RuntimeError):
            result.play(data)

    def test_single_and_full_tray(self):
        for n in (1, 10):
            q = replace(
                self.queue,
                jobs=(replace(self.queue.jobs[0], copies=n),),
                dry_seconds=0.1,
            )
            self.assertEqual(replay(q, report(n, dry=0.1)).completed, n)
        for options in ({"stock": 1}, {"space": 1}):
            result = replay(self.queue, report(), **options)
            self.assertEqual((result.phase, result.completed), ("held", 1))
            self.assertEqual(result.timeline[-1]["phase"], "inspect")

    def test_every_transition_required(self):
        for i, item in enumerate(report()["events"]):
            if item["sheet"] != 1:
                break
            with self.subTest(event=item["event"]):
                data = report()
                data["events"].pop(i)
                result = replay(self.queue, data)
                self.assertEqual((result.phase, result.completed), ("held", 0))

    def test_registration_blocks_stream(self):
        for changes in (
            {"event": "hold"},
            {"sheet": 2},
            {"t_s": 1000},
            {"t_s": 0},
            {"t_s": float("nan")},
        ):
            data = report()
            next(e for e in data["events"] if e["event"] == "registered").update(
                changes
            )
            with patch("openplotter.replay.VirtualLink", side_effect=AssertionError):
                self.assertEqual(replay(self.queue, data).phase, "held")
        result = replay(self.queue, report(dry=14.99))
        self.assertIn("ink still drying", result.fault)
        self.assertEqual(result.timeline[-1]["phase"], "dry")

    def test_stream_stops_before_eject(self):
        for fault in FAULTS:
            with self.subTest(fault=fault):
                result = replay(
                    self.queue, report(), stream_fault=fault, fault_sheet=2, fault_at=5
                )
                self.assertEqual((result.phase, result.completed), ("held", 1))
                self.assertEqual(result.timeline[-1]["phase"], "plot")
                self.assertEqual(result.timeline[-1]["sheet"], 2)

    def test_idle_away_from_park_holds(self):
        class MissedPark(VirtualLink):
            def sendall(self, data):
                if data == b"?" and self.lines:
                    self.responses.extend(b"<Idle|MPos:2,0,0>\r\n")
                    return
                super().sendall(data)

        with patch("openplotter.replay.VirtualLink", MissedPark):
            result = replay(self.queue, report())
        self.assertEqual(result.timeline[-1]["phase"], "plot")
        self.assertIn("expected MPos", result.fault)

    def test_restart_requires_checks_and_fresh_report(self):
        data = report()
        data["events"] = data["events"][:51]  # Second drop, closure unconfirmed.
        result = replay(self.queue, data)
        self.assertEqual((result.phase, result.completed), ("held", 1))
        self.assertEqual(result.timeline[-1]["phase"], "close")
        with self.assertRaises(RuntimeError):
            result.play(report(2))
        checks = {
            "path_clear": True,
            "pen_up": True,
            "homed": True,
            "suspect_sheet_removed": True,
        }
        with self.assertRaises(RuntimeError):
            result.retry(**{**checks, "suspect_sheet_removed": False})
        result.retry(**checks)
        with self.assertRaises(ValueError):
            result.play(report(3))
        previous = len(result.timeline)
        result.play(report(2))
        self.assertEqual(result.phase, "done")
        self.assertEqual(result.timeline[previous]["sheet"], 2)
        self.assertEqual(result.timeline[previous]["phase"], "inspect")
        self.assertEqual(result.timeline[-1]["sheet"], 3)

    def test_counts_and_extra_events(self):
        for changes in (
            {"ok": False},
            {"fault": "hold"},
            {"completed": 2},
            {"elapsed_s": 0},
            {"events": report()["events"] * 2},
        ):
            result = replay(self.queue, {**report(), **changes})
            self.assertEqual((result.completed, result.phase), (2, "held"))
        for options in (
            {"stream_fault": "alarm", "fault_at": 5000},
            {"stock": 11},
            {"space": -1},
        ):
            with self.assertRaises(ValueError):
                replay(self.queue, report(), **options)


@unittest.skipUnless(
    find_spec("transport"), "add cad to PYTHONPATH in combined CAD and host environment"
)
class RealTransport(unittest.TestCase):
    def test_nominal_timing_and_all_transport_faults(self):
        import transport

        queue = load(MANIFEST)
        one = replay(queue, transport.simulate(3))
        many = replay(queue, transport.simulate(3, cycles=10))
        self.assertEqual((one.completed, many.completed), (3, 3))
        self.assertAlmostEqual(one.elapsed, many.elapsed)
        self.assertEqual(len(transport.FAULTS), 17)
        for fault in transport.FAULTS:
            with self.subTest(fault=fault):
                report = transport.simulate(3, fault_sheet=2, fault=fault)
                result = replay(queue, report)
                self.assertEqual((result.completed, result.phase), (1, "held"))
                self.assertEqual(result.timeline[-1]["sheet"], 2)
