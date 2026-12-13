"""Build a local Linux FluidNC capture executable from a clean, pinned checkout."""

import argparse
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

REVISION = "166deb85f01554be0a7fe7994489117870aaa2e3"
DEFAULT_BINARY = Path("plots/firmware-native")
DIRECTORIES = (
    "src",
    "src/Configuration",
    "src/Machine",
    "src/Pins",
    "capture",
    "capture/arduino",
    "capture/freertos",
)
OMIT = {
    "I2CBus.cpp",
    "DebugPinDetail.cpp",
    "ExtPinDetail.cpp",
    "BTConfig.cpp",
    "I2SOut.cpp",
    "WSChannelPinDetail.cpp",
    "main.cpp",
    "GPIOCapabilities.cpp",
}
EXTRA = (
    "esp32/esp32/GPIOCapabilities.cpp",
    "src/Kinematics/Cartesian.cpp",
    "src/Kinematics/Kinematics.cpp",
    "src/Spindles/NullSpindle.cpp",
    "src/Spindles/Spindle.cpp",
    "src/Motors/MotorDriver.cpp",
    "src/Motors/StandardStepper.cpp",
    "src/Motors/StepStick.cpp",
    "src/Motors/NullMotor.cpp",
    "src/Motors/RcServo.cpp",
    "src/Motors/PwmServo.cpp",
    "posix/simulator_engine.cpp",
    "posix/Console.cpp",
)


def build(checkout, output, jobs):
    root = checkout.resolve() / "FluidNC"

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

    if git("rev-parse", "HEAD") != REVISION or git("status", "--porcelain", "--", "."):
        raise ValueError(f"use a clean FluidNC checkout at {REVISION}")
    sources = [
        str(p)
        for p in map(Path, git("ls-files", "--", ".").splitlines())
        if str(p.parent) in DIRECTORIES and p.suffix == ".cpp" and p.name not in OMIT
    ]
    sources.extend(EXTRA)
    sources.append(str(Path(__file__).with_name("firmware_main.cpp").resolve()))
    flags = [
        "g++",
        "-std=c++20",
        "-pthread",
        "-ffunction-sections",
        "-fdata-sections",
        "-Isrc",
        "-Iinclude",
        "-Iposix",
        "-Icapture",
        "-Icapture/arduino",
        "-Iwasm",
        "-D__FLUIDNC",
        '-DMCU="linux"',
        '-DVARIANT="capture"',
        "-DHOST",
        "-DSKIP_HARDWARE_SETUP=ON",
        f'-DREVISION="{REVISION}"',
    ]
    output = output.resolve()
    if output.exists():
        raise ValueError("choose a fresh --out file")
    output.parent.mkdir(parents=True, exist_ok=True)
    print(
        f"Compiling {len(sources)} files from FluidNC {REVISION} and local main",
        flush=True,
    )
    with TemporaryDirectory(dir=output.parent) as tmp:
        directory = Path(tmp)
        header = directory / "pre.h"
        header.write_text('#include "Machine/MachineConfig.h"\n', encoding="ascii")
        subprocess.run([*flags, "-x", "c++-header", str(header)], cwd=root, check=True)

        def compile_source(item):
            index, source = item
            obj = str(directory / f"{index}.o")
            # WString.cpp uses std::to_chars without including charconv.
            subprocess.run(
                [
                    *flags,
                    "-include",
                    str(header),
                    "-include",
                    "charconv",
                    "-c",
                    source,
                    "-o",
                    obj,
                ],
                cwd=root,
                check=True,
            )
            return obj

        with ThreadPoolExecutor(max_workers=jobs) as pool:
            objects = list(pool.map(compile_source, enumerate(sources)))
        exe = directory / "program"
        subprocess.run(
            ["g++", *objects, "-pthread", "-Wl,--gc-sections", "-o", str(exe)],
            check=True,
        )
        exe.rename(output)
    print(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--out", type=Path, default=DEFAULT_BINARY)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    try:
        build(args.checkout, args.out, args.jobs)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
