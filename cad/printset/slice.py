"""Offline comparative slicing. All machine instructions stay in temporary files."""

import argparse
import csv
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from selection import CHANGES

HERE = Path(__file__).resolve().parent


def estimate(path, exe, objects):
    dest = path.with_suffix(".gcode")
    command = [
        exe,
        "--threads",
        "2",
        "--slice",
        "--dont-arrange",
        "--load",
        str(HERE / "trial.ini"),
        "--output",
        str(dest),
    ]
    if "-tall" in path.name:
        command += ["--brim-width", "5"]
    result = subprocess.run(
        [*command, str(path)],
        stdout=subprocess.PIPE,
        check=False,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if result.returncode or re.search(
        r"warn|error|outside", result.stdout, re.IGNORECASE
    ):
        raise ValueError(
            (
                path.name,
                [
                    line
                    for line in result.stdout.splitlines()
                    if re.search("warn|error|outside", line, re.IGNORECASE)
                ]
                or result.stdout[-700:],
            )
        )
    current = None
    seen = set()
    boundary = 1000.0
    support = False
    grams = seconds = None
    with dest.open() as f:
        for line in f:
            if line.startswith("; printing object "):
                current = line.split()[3]
            elif line.startswith("; stop printing object "):
                current = None
            elif line.startswith("G1 X") and " E" in line:
                cmd = line.partition(";")[0].split()
                xy = [float(a[1:]) for a in cmd if a[0] in "XY"]
                if len(xy) != 2:
                    raise ValueError(line)
                boundary = min(boundary, *xy, 256 - max(xy))
                if current and "perimeter" in line:
                    seen.add(current)
            elif line.startswith(";TYPE:Support material"):
                support = True
            elif line.startswith("; total filament used [g] = "):
                grams = float(line.split("=")[-1])
            elif line.startswith("; estimated printing time (normal mode) = "):
                seconds = sum(
                    int(v) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[u]
                    for v, u in re.findall(r"(\d+)([dhms])", line)
                )
    # PrusaSlicer uses the plate stem when a file has exactly one object.
    if len(objects) == 1 and seen == {path.stem}:
        seen = objects
    if seen != objects or not grams or not seconds or boundary < 0.5:
        raise ValueError(
            (
                path.name,
                "part difference, grams, seconds, edge",
                seen ^ objects,
                grams,
                seconds,
                boundary,
            )
        )
    print(path.name, len(seen), grams, seconds, boundary, flush=True)
    return (
        path.name,
        len(seen),
        f"{grams:.2f}",
        seconds,
        f"{boundary:.2f}",
        int(support),
    )


def run(
    exe,
    workers,
    cut=False,
    changes=False,
    rail350=False,
    rail350_cut=False,
    fitted=False,
):
    kinds = tuple(CHANGES) if changes else ("hand", "pocket")
    usage = (
        "usage-changes.csv" if changes else ("usage-cut.csv" if cut else "usage.csv")
    )
    if rail350:
        kinds = ("rail350",)
        usage = "usage-rail350.csv"
    if rail350_cut:
        kinds = ("rail350-cut",)
        usage = "usage-rail350-cut.csv"
    if fitted:
        kinds = ("fitted", "fitted-cut")
        usage = "usage-fitted.csv"
    results = []
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(workers) as pool:
        tasks = []
        for kind in kinds:
            if cut:
                kind += "-cut"
            with ZipFile(HERE / (kind + ".zip")) as archive:
                csvname = kind + ".csv"
                if archive.read(csvname) != (HERE / csvname).read_bytes():
                    raise ValueError("wrong manifest")
                entries = {}
                for row in csv.DictReader(archive.read(csvname).decode().splitlines()):
                    entries.setdefault(row["bed"], set()).add(row["installed_part"])
                if set(entries) | {csvname} != set(archive.namelist()):
                    raise ValueError("unexpected file")
                for name, names in entries.items():
                    if not re.fullmatch(kind + r"-\d\d-[a-z]+\.3mf", name):
                        raise ValueError(name)
                    path = Path(archive.extract(name, tmp))
                    tasks.append(pool.submit(estimate, path, exe, names))
        for task in tasks:
            try:
                results.append(task.result())
            except ValueError as err:
                print(err, flush=True)
        if len(results) != len(tasks):
            raise ValueError("slicing failed")
    with (HERE / usage).open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["bed", "parts", "grams", "seconds", "edge_mm", "support"])
        writer.writerows(results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", default="prusa-slicer")
    parser.add_argument("--workers", type=int, default=2)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--changes", action="store_true")
    group.add_argument("--cut", action="store_true")
    group.add_argument("--rail350", action="store_true")
    group.add_argument("--rail350-cut", action="store_true")
    group.add_argument("--fitted", action="store_true")
    args = parser.parse_args()
    run(
        args.exe,
        args.workers,
        args.cut,
        args.changes,
        args.rail350,
        args.rail350_cut,
        args.fitted,
    )
