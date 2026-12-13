# Exercise FluidNC on Linux

This optional test compiles the [pinned FluidNC source](https://github.com/bdring/FluidNC/tree/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC) and passes the host's generated G-code through the upstream configuration reader, G-code parser, Cartesian limits, planner and simulator stepping engine. The normal host test suite does not need this build. Keep using the [virtual plotter](virtual.md) for time estimates and fault injection.

**No hardware is involved.** The executable communicates through local pipes. It has no network server or serial device connection. Its temporary configuration uses simulated motors. Never copy that configuration to a controller.

## Run locally

Use Linux with Git, a C++20 compiler named `g++`, the [host environment](../host/README.md) and PyYAML 6. The example below assumes a clean upstream checkout in `../FluidNC` at the same revision used by the [commissioning guide](../firmware/README.md). Once the checkout and dependencies are present, both build and test work offline.

```sh
git -C ../FluidNC rev-parse HEAD
# Expected 166deb85f01554be0a7fe7994489117870aaa2e3
.venv/bin/python -m pip install 'PyYAML>=6,<7'
python3 sim/firmware_build.py ../FluidNC
.venv/bin/python sim/firmware_smoke.py --verbose
.venv/bin/python sim/firmware_smoke.py --actual-size
.venv/bin/python sim/firmware_smoke.py --calibration
```

Use `--jobs 2` on a memory-constrained machine. The builder refuses an existing output. To build another copy, use `--out plots/native-02` and pass `--binary plots/native-02` to the test. Only run a binary you built from trusted sources. Use `--svg path/to/art.svg` for a different host drawing. Exit status zero means every required acceptance and rejection was observed. For optional CI, run these steps in a Linux job with a timeout and a fresh checkout.

## Checks and observations

A local x86-64 build with GCC 15.2 and Python 3.12 gave the following results.

| Check | Native response |
| --- | --- |
| Fresh process and blank settings | Unhomed alarm 14. The harness then issued `$H` and required Idle at machine position 2,0,4. |
| Full XY excursion, first lifted then lowered | X262.000 Y194.999 at Z4.000 and Z0.000. The 0.001 mm difference is consistent with rounding to whole Y steps. |
| [Two-pen SVG](../examples/two-pens.svg) fitted to the print area | 259 then 171 commands including M2. Both layers returned to park. |
| Same drawing at original size | 151 then 135 commands. Both layers returned to park. |
| [Calibration sheet](calibration.md) | 2,742 commands including M2 and 7,586.9 mm of planned pen-down travel. Returned to park. |
| Out-of-bounds target Y196 | Soft-limit alarm 2. The console can emit `ok` first, so the test waits for the alarm. |
| Conflicting unit modes G20 and G21 on one line in a fresh process | Parser error 21, modal group violation. |

The test uses the same `Controller.send` loop as the host, with a pipe adapter for the native console. Each successful layer requires a final Idle report with the pen up and parked. The end-of-program command matches exported NC files. The interactive single-layer sender normally omits M2. The invalid commands above belong only in this isolated simulator.

## Exactly what differs from the controller

- The [builder](../sim/firmware_build.py) checks the revision and builds tracked source files directly. It leaves upstream source files untouched. It precompiles the machine header and includes `charconv` for the capture string implementation. The upstream [Linux build recipe](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/platformio.ini#L518-L602) normally includes networking and external Arduino libraries. This build uses the bundled capture Arduino classes, a bundled IP address stub and the POSIX console. It omits WebUI, Telnet, radio and unrelated motor drivers.
- The [local entry point](../sim/firmware_main.cpp) provides a clock, version labels and a loop around upstream setup and processing. The capture layer has no FreeRTOS software timer service. The servo scheduler therefore does nothing. The upstream [RC servo](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Motors/RcServo.cpp) configuration and homing code run against the ESP32 pin capability table and inert capture PWM output. The stock capture table models ESP32-S3, which rejects GPIO32.
- The [test runner](../sim/firmware_smoke.py) derives a temporary profile from [config.yaml](../firmware/config.yaml). Capture lacks I²S output. The runner removes the I²S bus and shared disable, substitutes simulator step and direction pins for X and Y, and replaces X switch homing with a fixed datum at the configured X home coordinate. Expect two negative-direction switch warnings for X and Y. The original `must_home`, Y and Z homing, soft limits, steps per millimetre, speeds, accelerations and servo pulse settings remain in use.
- The [simulator engine](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/posix/simulator_engine.cpp) executes step callbacks in a loop. Neither wall time nor reported coordinates measure physical performance. The test does not establish actual X switch behaviour, I²S driver operation, servo settling, pen pressure, SD access, network behaviour, paper motion or safe automatic feeding. Complete physical commissioning separately.
