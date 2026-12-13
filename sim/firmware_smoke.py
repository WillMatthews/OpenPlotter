"""Run host-generated motion on the local, non-networked FluidNC capture process."""

import argparse
import os
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from select import select
from tempfile import TemporaryDirectory

import yaml
from firmware_build import DEFAULT_BINARY, REVISION
from openplotter.calibration import pattern
from openplotter.job import prepare, program
from openplotter.stream import Controller

ROOT = Path(__file__).resolve().parents[1]


def profile():
    config = yaml.safe_load((ROOT / "firmware/config.yaml").read_text(encoding="utf8"))
    if config["stepping"]["engine"] != "I2S_STATIC" or not config["start"]["must_home"]:
        raise ValueError("review the capture profile for the changed hardware settings")
    del config["i2so"]
    del config["axes"]["shared_stepper_disable_pin"]
    config["stepping"]["engine"] = "Simulator"
    # No X switch on the workstation. Use the existing home coordinate.
    config["axes"]["x"]["homing"]["cycle"] = -1
    for i, name in enumerate("xy"):
        config["axes"][name]["motor0"] = {
            "stepstick": {"step_pin": f"sim.{i}", "direction_pin": f"sim.{i}"}
        }
    return yaml.safe_dump(config, sort_keys=False)


class Console:
    """Only pipes to the local process. Adapt to Controller's byte interface."""

    def __init__(self, process):
        self.process = process
        self.timeout = 10

    def settimeout(self, seconds):
        self.timeout = seconds

    def recv(self, count):
        stdout = self.process.stdout
        if self.timeout <= 0 or not select([stdout], [], [], self.timeout)[0]:
            raise TimeoutError("native console timeout")
        return os.read(stdout.fileno(), count)

    def sendall(self, data):
        if self.process.stdin.write(data) != len(data):
            raise ConnectionError("short native console write")
        self.process.stdin.flush()

    def boot(self):
        deadline = time.monotonic() + 10
        log = bytearray()
        while not log.endswith(b"ALARM:14\n"):
            self.settimeout(deadline - time.monotonic())
            chunk = self.recv(4096)
            if not chunk or len(log) > 16384:
                raise RuntimeError(f"unexpected startup {log!r}")
            log.extend(chunk)
            if b"[MSG:ERR" in log:
                raise RuntimeError(log.decode(errors="replace"))
        text = log.decode()
        for marker in (
            REVISION,
            "OpenPlotter A4",
            "Stepping:Simulator",
            "rc_servo Pin:gpio.32",
            "Kinematic system: Cartesian",
        ):
            if marker not in text:
                raise RuntimeError(f"missing {marker} in {text}")
        return text


@contextmanager
def machine(binary, verbose):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "native_sd").mkdir()
        folder = root / "native_localfs"
        folder.mkdir()
        (folder / "config.yaml").write_text(profile(), encoding="utf8")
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
                device = Controller(link)
                device.send(["$H"])
                yield device
            finally:
                process.kill()


def reject(device, command, expected):
    # A soft-limit alarm can arrive *after* ok. Read until the actual rejection.
    device.sock.sendall(command.encode("ascii") + b"\n")
    deadline = time.monotonic() + 5
    while True:
        try:
            device.receive(deadline)
        except RuntimeError as exc:
            if str(exc) == f"[MSG:ERR: Bad GCode: {command}]":
                continue
            if str(exc).lower() != expected.lower():
                raise
            break
    print(f"Rejected {command} with {expected}")


def smoke(binary, svg, fit, verbose):
    layers = prepare(svg, fit=fit) if svg else [pattern()]
    name = svg.name if svg else "calibration"
    with machine(binary, verbose) as device:
        print(f"FluidNC {REVISION}   Home reached Idle at 2,0,4")
        for command, target in [
            ("G53 G1 X262 Y195 F2400", (262, 195, 4)),
            ("G53 G1 Z0 F2400", (262, 195, 0)),
        ]:
            for line in [command, "G4 P0.08"]:
                device.sock.sendall(line.encode("ascii") + b"\n")
                device.wait_ack()
            status = device.wait_state("Idle", ("Run",))
            xyz = status.partition("|MPos:")[2].partition("|")[0]
            values = tuple(map(float, xyz.split(",")))
            if len(values) != 3 or not all(
                abs(x - y) < 0.01 for x, y in zip(values, target, strict=True)
            ):
                raise RuntimeError(f"incorrect endpoint {status}")
            print(f"Endpoint {xyz}")
        device.send(["G53 G1 Z4 F2400", "G4 P0.08", "G53 G1 X2 Y0 F2400", "G4 P0.1"])
        for layer in layers:
            commands, ink, _ = program(layer)
            device.send([*commands, "M2"])
            print(
                f"{name} layer {layer.number}   {len(commands) + 1} lines   {ink:.1f} mm ink   parked"
            )
        reject(device, "G53 G1 Y196 F2400", "ALARM:2")
    with machine(binary, False) as device:
        reject(device, "G20 G21", "error:21")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=DEFAULT_BINARY)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--svg", type=Path, default=ROOT / "examples/two-pens.svg")
    source.add_argument("--calibration", action="store_true")
    parser.add_argument("--actual-size", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    try:
        smoke(
            args.binary,
            None if args.calibration else args.svg,
            not args.actual_size,
            args.verbose,
        )
    except (OSError, RuntimeError, ValueError) as exc:
        parser.exit(1, f"Smoke test failed ({exc})\n")


if __name__ == "__main__":
    main()
