"""Run the offline Python regression suites from a clean interpreter per area."""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
DISCOVER = (
    "tests",
    "host/tests",
    "host/ink",
    "host/commission",
    "host/registration",
    "docs/lean",
    "docs/paper-encoder",
    "docs/paper-climate",
    "docs/hand-order",
    "docs/first-test",
    "docs/exit-grip",
    "cad",
    "cad/pen_wire",
)
SOURCES = (
    "docs/budget",
    "docs/choose",
    "electronics",
    "firmware",
    "cad/exit_trial",
    "cad/exit_cam",
    "cad/pick_trial",
    "cad/square",
    "cad/glazing",
    "cad/hand_home",
    "cad/hand",
    "cad/visor",
    "cad/hand_lever",
    "cad/panels",
    "cad/fitted",
    "cad/centre",
    "cad/explorer",
    "sim",
)


def suites():
    groups = {}
    for area in DISCOVER:
        groups[area] = ["discover", "-s", area]
    for root in SOURCES:
        for p in sorted((ROOT / root).rglob("test_*.py")):
            name = p.relative_to(ROOT)
            groups.setdefault(name.parent.as_posix(), []).append(
                ".".join(name.with_suffix("").parts)
            )
    return groups


def main():
    targets = suites()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("areas", nargs="*", help="one or more area names from --list")
    parser.add_argument(
        "--list", action="store_true", help="list suites without running them"
    )
    parser.add_argument(
        "--strict", action="store_true", help="treat skipped tests as failures"
    )
    parser.add_argument(
        "--kicad-python", help="Interpreter with pcbnew and YAML for the tests suite"
    )
    args = parser.parse_args()
    if args.list:
        print(*targets, sep="\n")
        return 0
    selected = args.areas or list(targets)
    if set(selected) - targets.keys():
        parser.error("unknown suite. See --list")
    env = os.environ.copy()
    env.update(
        PYTHONPATH=os.pathsep.join(str(ROOT / d) for d in ("cad", "host", "sim", ".")),
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
    )
    failed = []
    total = skips = 0
    start = monotonic()
    for area in selected:
        print(f"{area:25} ", end="", flush=True)
        if args.strict and area == "cad":
            env["OPENPLOTTER_CROWN_FULL"] = "1"
        interpreter = (
            args.kicad_python
            if args.kicad_python and area == "tests"
            else sys.executable
        )
        before = monotonic()
        proc = subprocess.run(
            [interpreter, "-m", "unittest", *targets[area]],
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
        count = re.search(r"^Ran (\d+) tests? in ", proc.stdout, re.MULTILINE)
        skip = re.search(r"skipped=(\d+)", proc.stdout)
        ran = int(count[1]) if count else 0
        omitted = int(skip[1]) if skip else 0
        total += ran
        skips += omitted
        error = proc.returncode or not ran or (args.strict and omitted)
        print(
            f"{'FAIL' if error else 'OK':4}  {ran:4} tests  {omitted:3} skipped   {monotonic() - before:.1f}s",
            flush=True,
        )
        if error:
            print(proc.stdout, flush=True)
            failed.append(area)
    print(
        f"{total} tests, {skips} skipped, {len(failed)} failed suites in {monotonic() - start:.1f}s"
    )
    if failed:
        print("Failed", *failed)
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
