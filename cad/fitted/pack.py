"""Collect a single closed-front prototype with Python 3.10+ and no CAD tools."""

import argparse
import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
CAD = HERE.parent
ROOT = CAD.parent
PRINT = CAD / "printset"
ORDER = ROOT / "docs/hand-order"
URL = "https://github.com/WillMatthews/OpenPlotter/blob/main/"


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def table(rows):
    stream = StringIO()
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def sources(rows):
    for r in rows:
        s = r["source"]
        if s.startswith("https://"):
            continue
        path = (ORDER / s).resolve()
        if not path.is_file():
            raise ValueError(s)
        r["source"] = URL + path.relative_to(ROOT).as_posix()
    return rows


def shopping(usage, cut):
    grams = sum(Decimal(r["grams"]) for r in usage)
    rows = sources([r for r in read(ORDER / "orders.csv") if r["build"] == "Rail"])
    (plastic,) = [r for r in rows if r["id"] == "plastic"]
    plastic["item"] = f"{grams} g including supports at £20/kg"
    plastic["line GBP"] = f"{grams / 50:.2f}"
    plastic["source"] = URL + "cad/printset/usage-fitted.csv"
    for key, name, cost, page in [
        ("release", "Common lever hardware", "10.00", "docs/release.md"),
        (
            "screen",
            "400 × 60 × 5 smoked front pane and delivery",
            "",
            "cad/visor/README.md",
        ),
        (
            "cut",
            "Five panels plus cutting, bolts and delivery",
            "",
            "cad/panels/rail350/README.md",
        ),
    ]:
        if key == "cut" and not cut:
            continue
        rows.append(
            {
                "build": "Rail",
                "id": key,
                "item": name,
                "quoted units": 1,
                "line GBP": cost,
                "basis": "upper allowance" if cost else "quote needed",
                "source": URL + page,
            }
        )
    total = sum(Decimal(r["line GBP"] or 0) for r in rows)
    fittings = sources(
        [
            r
            for r in read(ORDER / "hardware.csv")
            if not r["applies"].startswith(("Lean", "Jig"))
            and "357 × 28" not in r["requirement"]
        ]
    )
    for r in fittings:
        if r["station"] == "turn buttons":
            r.update(
                station="4 buttons and 2 sockets",
                requirement="M3 × 8 verify tapped depth and retention",
            )
    extra = [
        ("stud", 1, "410 straight M6 × 1 steel threaded rod"),
        ("keys", 6, "M6 nuts, 10 across flats × 5 thick"),
        ("rod", 2, "12 OD × 1 washer, 6.4 bore"),
        ("handle", 1, "14 OD × 1 washer, 6.4 bore"),
        ("stop", 1, "M4 × 25 socket, two 12 OD × 1 washers and 5 high locknut"),
        ("screen", 1, "400 × 60 × 5 smoked cast pane"),
    ]
    if cut:
        extra.append(("regulator", 2, "M3 × 10 socket, head up to 5.5 OD × 3"))
    for name, n, item in extra:
        fittings.append(
            {
                "applies": "Fitted",
                "station": name,
                "count": n,
                "requirement": item,
                "source": "assembly.pdf",
            }
        )
    return {"costs.csv": table(rows), "hardware.csv": table(fittings)}, total


def files(cut):
    kind = "fitted-cut" if cut else "fitted"
    entries = read(PRINT / (kind + ".csv"))
    beds = {r["bed"] for r in entries}
    usage = [r for r in read(PRINT / "usage-fitted.csv") if r["bed"] in beds]
    if {r["bed"] for r in usage} != beds or len(beds) != (5 if cut else 9):
        raise ValueError("slicer manifest")
    for row in usage:
        if sum(r["bed"] == row["bed"] for r in entries) != int(row["parts"]):
            raise ValueError(row)
    data, total = shopping(usage, cut)
    data.update(
        {
            "assembly.pdf": (HERE / "assembly.pdf").read_bytes(),
            "print/maps.pdf": (PRINT / (kind + ".pdf")).read_bytes(),
            "print/usage.csv": table(usage),
        }
    )
    with ZipFile(PRINT / (kind + ".zip")) as z:
        manifest = kind + ".csv"
        if set(z.namelist()) != beds | {manifest} or z.read(manifest) != table(entries):
            raise ValueError("bed contents")
        for fn in sorted(beds | {manifest}):
            data["print/" + fn] = z.read(fn)
    with ZipFile(HERE / (kind + ".zip")) as z:
        data["cad/" + kind + ".step"] = z.read(kind + ".step")
    with ZipFile(CAD / "hand/rail350.zip") as z:
        for name in ("base.step", "deck.step", "riser_-30.step"):
            data["cad/" + name] = z.read(name)
    if cut:
        panel = CAD / "panels"
        stock = read(panel / "rail350/stock.csv")
        for i, row in enumerate(stock):
            name = row["part"] + ".dxf"
            folder = panel / "rail350"
            if name == "sideL.dxf":
                folder = panel / "rail350-handle"
                (stock[i],) = read(folder / "stock.csv")
            data["cut/" + name] = (folder / name).read_bytes()
        data["cut/stock.csv"] = table(stock)
    data["START.txt"] = f"""OpenPlotter / Rail 350 / {kind}
Single sheet, lever and screen. Unbuilt engineering prototype.
Begin with the grip jig on a low bench. Keep automatic motion disabled.
Use assembly.pdf including H09 during H03. Check scale bars at 100%.
The CAD loading pose includes a sheet, two keys and the fork. Remove all
three tools before motion. Verify real hardware and electrical protection.
Use only these {len(beds)} print beds, {len(entries)} objects including the fit coupon.
The 3MFs contain geometry. Choose appropriate settings for your printer.
{"Cut all five DXFs once. The lever bores are already included." if cut else "No cabinet DXFs needed."}
Both variants need glazing, timber, a deck and bought parts.
The volume and time estimates include supports on the comparison printer.
Partial estimate £{total:.2f} including £10 release allowance.
Replace assumptions and price blank lines before ordering. Do not add the
hardware checklist to the cost sheet. It details existing allowances.
No custom PCB order needed for the MKS route.
Bench and commissioning instructions
{URL}docs/readiness.md
{URL}docs/hand-order/power.md
{URL}firmware/README.md
""".encode()
    return data


def write(path, cut):
    contents = files(cut)
    contents["SHA256SUMS"] = "".join(
        f"{sha256(blob).hexdigest()}  {name}\n"
        for name, blob in sorted(contents.items())
    ).encode()
    with ZipFile(path, "x") as z:
        for name, blob in sorted(contents.items()):
            z.writestr(ZipInfo(name), blob, compress_type=ZIP_DEFLATED)
    print(path, len(contents), "entries")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cut", action="store_true")
    args = parser.parse_args()
    write(args.output, args.cut)
