"""Extract only public catalogue facts. Refresh explicitly, never upload boards."""

import argparse
import csv
import html
import json
import re
from datetime import date
from math import atan2, degrees
from pathlib import Path
from time import sleep
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
# EasyEDA symbol pin 1 is A on these LEDs or C on this phototransistor.
# In the KiCad projects the left pad at zero degrees is K or E.
REVERSED = {"C2297": ("A", "K"), "C3151600": ("A", "K"), "C144928": ("C", "E")}


def field(text, key):
    value = re.search(r'"' + key + r'":("[^"]*"|[0-9.]+)', text)
    if value is None:
        raise ValueError("Missing public field " + key)
    return value[1].strip('"')


def direction(part, code):
    data = part["packageDetail"]
    pads = {}
    for obj in data["dataStr"]["shape"]:
        if obj.startswith("PAD~"):
            row = obj.split("~")
            pads.setdefault(row[8], (float(row[2]), float(row[3])))
    i, j = "1", "2"
    if code in REVERSED:
        names = {
            obj.split("~")[3]: obj.split("^^")[3].split("~")[4]
            for obj in part["dataStr"]["shape"]
            if obj.startswith("P~")
        }
        if (names[i], names[j]) != REVERSED[code]:
            raise ValueError(code + " optical pin mapping changed")
        i, j = j, i
    dx, dy = [b - a for a, b in zip(pads[i], pads[j])]
    angle = degrees(atan2(-dy, dx))
    if abs(angle - round(angle / 90) * 90) > 1:
        raise ValueError("Non-cardinal axis " + code)
    return data["title"], i + "-" + j, round(angle / 90) * 90 % 360


def extract(code, cache, snapshot):
    if not re.fullmatch("C[0-9]+", code):
        raise ValueError("Invalid catalogue ID")
    jlc = "https://jlcpcb.com/partdetail/" + code
    eda = "https://easyeda.com/api/products/" + code + "/components?version=6.5.1"

    def read(suffix, url):
        if cache:
            return (cache / (code + suffix)).read_text()
        sleep(0.5)
        with urlopen(url, timeout=30) as response:
            return response.read().decode()

    src = read(".html", jlc)
    part = json.loads(read(".json", eda))["result"]
    if part["lcsc"]["number"] != code:
        raise ValueError(code + " vendor mapping changed")
    text = src.replace(chr(92), "")
    if (
        '"componentCode":"' + code + '"' not in text
        or '"priceCurrency":"USD"' not in text
    ):
        raise ValueError(code + " unexpected currency or ID")
    mpn = html.unescape(re.search(r"<title>([^|]*)", src)[1]).strip()
    package, pins, angle = direction(part, code)
    return {
        "code": code,
        "mpn": mpn,
        "usd": field(text, "initialPrice"),
        "presale": field(text, "canPresaleNumber"),
        "overseas": field(text, "overseasStockCount"),
        "availability": re.search(r"schema.org/([A-Za-z]+Stock)", text)[1],
        "library": field(text, "componentLibraryType"),
        "method": field(text, "assemblyMode"),
        "package": package,
        "vendor_pins": pins,
        "axis_ccw": angle,
        "checked": snapshot,
        "jlc": jlc,
        "easyeda": eda,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument(
        "--cache", type=Path, help="directory of Cnnn.html and Cnnn.json source pairs"
    )
    src.add_argument(
        "--online",
        action="store_true",
        help="read public pages using only individual C codes",
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--date", default=str(date.today()))
    args = parser.parse_args()
    codes = set()
    for bom in HERE.parent.rglob("fab/bom.csv"):
        with bom.open() as f:
            codes.update(r["LCSC Part #"] for r in csv.DictReader(f))
    rows = [extract(code, args.cache, args.date) for code in sorted(codes)]
    with args.output.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
