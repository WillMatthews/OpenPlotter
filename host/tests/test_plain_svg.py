"""Regression cases for Studio's SVG preflight before curve sampling."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from openplotter import prepare_ui

ROOT = Path(__file__).resolve().parents[2]


def page(content):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="40mm" '
        'viewBox="0 0 80 40" fill="none">' + content + "</svg>"
    )


class Preflight(unittest.TestCase):
    def test_bundled_files(self):
        for file in (
            *sorted((ROOT / "examples").glob("*.svg")),
            ROOT / "host/openplotter/ui/example.svg",
        ):
            with self.subTest(svg=file.name):
                prepare_ui.validate(file.read_text(encoding="utf8"))

    def test_style_inheritance_and_real_scale(self):
        svg = page(
            '<g stroke="green" style="stroke: red; stroke-width: 0.4mm;">'
            '<path d="M-10 10H30" />'
            '<g stroke="#00F"><line x1="10" x2="20" y1="20" y2="20"/></g>'
            '<path stroke="none" style="stroke: rgb(255, 0, 0)" d="M-10 30H30" />'
            "</g>"
        )
        with TemporaryDirectory() as name:
            layers = prepare_ui.paths(
                {"name": "test.svg", "svg": svg, "actual": True}, Path(name), 0
            )[2]
        self.assertEqual([a.color for a in layers], ["#ff0000", "#0000ff"])
        self.assertEqual(len(layers[0].paths), 2)
        self.assertEqual(sorted(layers[1].paths[0]), [(130, 97.5), (140, 97.5)])

    def test_invisible_or_uncertain_geometry_rejects_entire_file(self):
        for attrs in (
            "",
            'fill="red"',
            'stroke="none"',
            'stroke="unknown"',
            'stroke="#1230"',
            'stroke="#abcdef00"',
            'stroke="transparent"',
            'stroke="rgba(255,0,0,0)"',
            'stroke="rgb(256,0,0)"',
            'stroke="red" opacity="0"',
            'stroke="red" stroke-opacity="0.5"',
            'stroke="red" style="visibility:hidden"',
            'stroke="red" display="none"',
            'stroke="red" style="stroke-width:0px"',
            'stroke="red" stroke-width="-1"',
            'stroke="red" style="stroke:none"',
            'stroke="red" style="transform:scale(0)"',
            'stroke="red" style="stroke-dasharray:2 2"',
            'stroke="red" style="stroke: ;"',
        ):
            with self.subTest(attrs=attrs), self.assertRaises(ValueError):
                prepare_ui.validate(
                    page(
                        '<path stroke="blue" d="M0 0H20"/>'
                        + f'<g {attrs}><g><path d="M0 5H10"/></g></g>'
                    )
                )

    def test_path_grammar(self):
        for path in (
            "M-3.5e-1,+4L1-2h10v20z",
            "m0,0,1,2 3,4",
            "M.1.2 H8 9 10",
            "M0 0Q1 2 3 4t5 6C1 2 3 4 5 6s7 8 9 10",
            "M0 0A5 6 45 0110 20z",
        ):
            with self.subTest(path=path):
                tree = ET.fromstring(
                    prepare_ui.validate(page(f'<path stroke="#123" d="{path}"/>'))
                )
                self.assertEqual(tree[0].get("d"), path)
        for d in (
            "",
            "M0 0",
            "L0 0",
            "M0 0H1W2",
            "M0 10H20 F00 L50 20",
            "M0 0H5 L10",
            "M0 0H2,",
            "M0,,0H2",
            "M0 0h1e9999",
            "M0 0H1z 2",
            "M0 0A2 2 45 2 0 5 6",
            "M0 0A-1 2 45 0 1 2 3",
            "M0 0 C0 1 2 3 4",
        ):
            with self.subTest(path=d), self.assertRaises(ValueError):
                prepare_ui.validate(page(f'<path stroke="#123" d="{d}"/>'))

    def test_malformed_points(self):
        for points in ("", "0 1 2", "0,0 1,2,", "0 1 2 3 oops", ",0 1 2 3"):
            with self.subTest(points=points), self.assertRaises(ValueError):
                prepare_ui.validate(
                    page(f'<polyline stroke="blue" points="{points}"/>')
                )
