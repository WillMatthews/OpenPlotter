"""Exercise the custom Motion board profile on a local FluidNC capture binary."""

import argparse
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from firmware_smoke import ROOT, Console, reject
from openplotter.calibration import pattern
from openplotter.job import prepare, program
from openplotter.stream import Controller

# The capture GPIO implementation reads every pin low. No external peripherals
# are involved. Retain the pin assignments to check the ESP32 capability table.
PINS = (
    "Board OpenPlotter Motion",
    "Shared stepper disable gpio.25",
    "Step:gpio.26 Dir:gpio.27 ",
    "Step:gpio.14 Dir:gpio.13:low ",
    "X Neg Limit gpio.34:low",
    "feed_hold_pin gpio.35:low",
    "digital0_pin gpio.33:low:pu",
    "digital1_pin gpio.16:low:pu",
    "digital2_pin gpio.17:low",
    "User Digital Output: 0 on Pin:gpio.21",
)


@contextmanager
def machine(binary, *, fixed_x, verbose=False, fs90=False):
    source = (ROOT / "firmware/motion.yaml").read_text(encoding="utf8")
    if fs90:
        sys.path.insert(0, str(ROOT))
        from firmware.pen_profile import trial

        source = trial(source)
    profile = yaml.safe_load(source)
    x = profile["axes"]["x"]["homing"]
    if profile["stepping"]["engine"] != "RMT" or x["cycle"] != 2:
        raise ValueError("review simulator overrides for changed profile")
    profile["stepping"]["engine"] = "Simulator"
    if fixed_x:
        x["cycle"] = -1
    with TemporaryDirectory(prefix="motion-") as tmp:
        root = Path(tmp)
        (root / "native_sd").mkdir()
        folder = root / "native_localfs"
        folder.mkdir()
        (folder / "config.yaml").write_text(
            yaml.safe_dump(profile, sort_keys=False), encoding="utf8"
        )
        with subprocess.Popen(
            [str(binary.resolve())],
            cwd=root,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        ) as process:
            try:
                link = Console(process)
                log = link.boot()
                if verbose:
                    print(log)
                if fs90 and "Pulse Len(1658,1362 period:20000)" not in log:
                    raise RuntimeError(f"FS90 pulse direction missing in {log}")
                for marker in PINS:
                    if marker not in log:
                        raise RuntimeError(f"missing {marker} in {log}")
                warnings = [line for line in log.splitlines() if "[MSG:WARN:" in line]
                if warnings != [
                    "[MSG:WARN:   Limit switches do not support negative homing dir]",
                    "[MSG:WARN: Input pin(s) active on startup:H]",
                ]:
                    raise RuntimeError(f"unexpected startup warnings {warnings}")
                device = Controller(link)
                if fixed_x:
                    device.send(["$H"])
                yield device
            finally:
                process.kill()


def check_panel(device):
    device.send(["M64 P0", "M65 P0"])
    for channel in range(3):
        device.send(["#5399=0", f"M66 P{channel} L0"])
        device.sock.sendall(b"(PRINT,value=#5399)\n")
        reply = device.receive(time.monotonic() + 5)
        if reply != "[MSG:INFO: PRINT,value=1.000000]":
            raise RuntimeError(f"unexpected capture input P{channel} {reply}")
        device.wait_ack()
    print(
        "STATUS commands accepted. LOAD, PEN and PAPER read active with capture GPIO low."
    )


def smoke(binary, verbose, fs90=False):
    with machine(binary, fs90=fs90, fixed_x=False, verbose=verbose) as device:
        reject(device, "G53 G1 X10 F600", "error:9")
    with machine(binary, fs90=fs90, fixed_x=True) as device:
        print("Fixed X datum, parked at 2,0,4")
        check_panel(device)
        for line in ["G53 G1 X262 Y195 F2400", "G53 G1 Z0 F2400", "G4 P0.08"]:
            device.sock.sendall(line.encode("ascii") + b"\n")
            device.wait_ack()
        status = device.wait_state("Idle", ("Run",))
        xyz = status.partition("|MPos:")[2].partition("|")[0]
        if not all(
            abs(float(got) - goal) < 0.01
            for got, goal in zip(xyz.split(","), (262, 195, 0), strict=True)
        ):
            raise RuntimeError(f"incorrect endpoint {status}")
        print(f"Endpoint {xyz}")
        device.send(["G53 G1 Z4 F2400", "G4 P0.08", "G53 G1 X2 Y0 F2400", "G4 P0.1"])
        for layer in [*prepare(ROOT / "examples/two-pens.svg", fit=True), pattern()]:
            commands, ink, _ = program(layer)
            device.send([*commands, "M2"])
            print(f"{len(commands) + 1} lines, {ink:.1f} mm ink, parked")
        reject(device, "G53 G1 Y196 F2400", "ALARM:2")
    for target in ("X263", "Z5"):
        with machine(binary, fs90=fs90, fixed_x=True) as device:
            reject(device, f"G53 G1 {target} F2400", "ALARM:2")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=Path("plots/motion/native"))
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--fs90", action="store_true")
    args = parser.parse_args()
    smoke(args.binary, args.verbose, args.fs90)
