"""Bundle only the coupon, jig and analysis tools."""

import csv
import io
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "cad/out"


def contents():
    data = {f: (HERE / f).read_bytes() for f in ("bench.pdf", "wheels.html")}
    for f in (
        "bearing_coupon.stl",
        "bearing_coupon.step",
        "jig/jig.3mf",
        "jig/jig.step",
    ):
        data[Path(f).name] = (OUT / f).read_bytes()
    with (HERE.parent / "budget/ledger.csv").open() as source:
        rows = [r for r in csv.DictReader(source) if r["group"] == "jig"]
    total = sum(Decimal(r["line_gbp"]) for r in rows)
    if total != Decimal("47.94"):
        raise ValueError("Update jig cost")
    for r in rows:
        if not r["source"].startswith("https://"):
            local = (HERE.parent / "budget" / r["source"]).resolve()
            if not local.is_file():
                raise ValueError(local)
            r["source"] = (
                "https://github.com/WillMatthews/OpenPlotter/blob/main/"
                + local.relative_to(HERE.parents[1]).as_posix()
            )
        r["actual GBP"] = ""
    out = io.StringIO()
    w = csv.DictWriter(out, rows[0].keys(), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    data["parts.csv"] = out.getvalue().encode()
    data["START.txt"] = b"""OpenPlotter / First wheel trial
Begin with bench.pdf and bearing_coupon.stl. Test one real 608 bearing.
Only print jig.3mf if the centre seat works. Inspect supports and use
your own material settings. The STEP files are for reference.
Keep the jig hand-driven. Check grip, spring limits and shaft retention.

The parts sheet is an estimate for ONE test wheel and two end collars.
Allow another test core for pair comparison, then the second upper roller
and spring for the full-width rig. Reuse suitable hardware. Check every
allowance, supply, shipping charge and tool before purchasing.
Full fastener list and setup
https://github.com/WillMatthews/OpenPlotter/blob/main/docs/jig.md
Wheel specifications and assembly
https://github.com/WillMatthews/OpenPlotter/blob/main/docs/grit-sourcing.md

Use a fresh copy of page 4 for each turn count and each rewrap.
Open wheels.html locally to compare the two mean forward distances.
Save a CSV before leaving. Keep the paper record for signed return errors.
Replacing a wrap changes the measured wheel. Repeat the comparison.
Report actual results at https://github.com/WillMatthews/OpenPlotter/issues/5
"""
    data["SHA256SUMS"] = "".join(
        f"{sha256(blob).hexdigest()}  {k}\n" for k, blob in sorted(data.items())
    ).encode()
    return data


if __name__ == "__main__":
    with ZipFile(HERE / "first-test.zip", "w") as z:
        for name, blob in sorted(contents().items()):
            z.writestr(ZipInfo(name), blob, compress_type=ZIP_DEFLATED)
