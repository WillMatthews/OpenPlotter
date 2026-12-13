"""Check the archive and the same uncertainty calculation that runs in the browser."""

import runpy
import shutil
import subprocess
import unittest
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent


class First(unittest.TestCase):
    def test_archive(self):
        files = runpy.run_path(str(HERE / "pack.py"))["contents"]()
        with ZipFile(HERE / "first-test.zip") as z:
            self.assertCountEqual(z.namelist(), files.keys())
            for key, blob in files.items():
                self.assertEqual(z.read(key), blob, key)

    @unittest.skipUnless(shutil.which("node"), "Node needed for browser arithmetic")
    def test_readings(self):
        script = (
            (HERE / "wheels.html")
            .read_text()
            .split("<script id=math>")[1]
            .split("</script>")[0]
        )
        subprocess.run(
            [
                "node",
                "-e",
                script
                + """
const a=require("node:assert/strict"),n=x=>Array(10).fill(x);
a.equal(compare(n(0),n(52),0),null);
a.equal(compare([52],n(52),0),null);
a.equal(compare(n(52),n(NaN),0),null);
a.equal(compare(n(52),n(52),NaN).hi,undefined);
a.equal(compare(n(52),n(52),-1).hi,undefined);
a.equal(compare(n(52),n(52),54).hi,undefined);
a.ok(compare(n(156.45),n(156.45),.05).hi>.1);
a.ok(compare(n(156.45),n(156.45),.01).hi<.1);
const q=compare(n(156.45),n(156.53),.01);
a.ok(q.lo<.1&&q.hi>.1);
a.ok(Math.abs(q.hi-180*.1/156.49)<1e-10);
a.ok(compare(n(52.15),n(52.21),.005).lo>.1);
a.equal(compare(n(156.53),n(156.45),.01).hi,q.hi);
""",
            ],
            check=True,
        )
