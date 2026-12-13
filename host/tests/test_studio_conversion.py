"""End-to-end checks against the command-line motion pipeline."""

import io
import unittest
from pathlib import Path
from zipfile import ZipFile

from openplotter import job, prepare_ui, virtual

ROOT = Path(__file__).resolve().parents[2]
PENS = ROOT / "examples/two-pens.svg"
ITEM = {"name": "pens.svg", "svg": PENS.read_text()}


class StudioTests(unittest.TestCase):
    def test_sample_stays_current(self):
        self.assertEqual(
            (ROOT / "examples/landfall.svg").read_bytes(),
            (ROOT / "host/openplotter/ui/example.svg").read_bytes(),
        )

    def test_pack_matches_cli(self):
        data = prepare_ui.process("export", {"jobs": [dict(ITEM, copies=2)], "dry": 27})
        with ZipFile(io.BytesIO(data)) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), 7)
            guide = z.read("run.txt").decode()
            self.assertIn("27 s", guide)
            for page in ("page01", "page02"):
                self.assertTrue(z.read(page + ".png").startswith(b"\x89PNG"))
                for n, layer in enumerate(job.prepare(PENS), 1):
                    name = f"{page}-pen{n:02}.nc"
                    self.assertIn(name, guide)
                    commands, *_ = job.program(layer)
                    self.assertEqual(
                        z.read(name).decode().splitlines(), [*commands, "M2"]
                    )
                    self.assertEqual(virtual.run(commands).position, virtual.PARK)

    def test_filtered_layer_keeps_registration(self):
        for actual in (True, False):
            item = dict(ITEM, actual=actual)
            both = prepare_ui.process("preview", {"jobs": [item]})
            self.assertIsNone(both["batch"])
            second = both["jobs"][0]["layers"][1]
            one = prepare_ui.process(
                "preview", {"jobs": [dict(item, layer=second["number"])]}
            )
            self.assertEqual(one["jobs"][0]["layers"], [second])
            self.assertEqual(one["jobs"][0]["choices"], both["jobs"][0]["choices"])
            self.assertEqual(one["batch"]["completed"], 1)

    def test_fault_hold(self):
        payload = {
            "jobs": [dict(ITEM, copies=3, layer=1)],
            "fault": "double-feed",
            "sheet": 2,
        }
        summary = prepare_ui.process("preview", payload)["batch"]
        self.assertEqual(summary["completed"], 1)
        self.assertIn("double-feed", summary["fault"])
        with self.assertRaises(ValueError):
            prepare_ui.process("export", payload)
        with self.assertRaises(ValueError):
            prepare_ui.process("preview", dict(payload, jobs=[dict(ITEM, copies=3)]))

    def test_invalid_options(self):
        for update in (
            {"layer": 42},
            {"name": "../out.svg"},
            {"name": "a\n.nc.svg"},
            {"actual": 1},
            {"copies": True},
            {"copies": 11},
            {"copies": 0},
            {"output": "a"},
        ):
            with self.subTest(update=update), self.assertRaises(ValueError):
                prepare_ui.process("preview", {"jobs": [dict(ITEM, **update)]})
        for options in (
            {"dry": 3.1},
            {"sheet": 2},
            {"dry": -1},
            {"dry": 3601},
            {"jobs": [ITEM, dict(ITEM, copies=10)]},
        ):
            with self.subTest(options=options), self.assertRaises(ValueError):
                prepare_ui.process("preview", {"jobs": [ITEM], **options})

    def test_plain_svg_only(self):
        for text in (
            "<!DOCTYPE svg><svg/>",
            "<svg><text>Hi</text></svg>",
            '<svg><use href="#p"/></svg>',
            '<svg onload="foo"/>',
            "<svg><image/></svg>",
            '<svg><path style="fill:url(#brush)"/></svg>',
            '<svg><circle stroke-dasharray="1 5"/></svg>',
            "<svg>" + "<g>" * 33 + "</g>" * 33 + "</svg>",
            "<svg><svg",
            "<g/>",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                prepare_ui.validate(text)
