# Paired edge capture for the Pico WH

![Temporary connections and synthetic edges on four simultaneous inputs](bench.svg)

[Transport PCB](../../electronics/transport/) · [Square-edge procedure](../../docs/edge-light.md) · [Normal USB diagnostics](../diagnostic/)

This separate bench firmware measures **when** a passing edge changes two detector outputs relative to a pair of independent reference events. It cannot establish distance from timing alone. Use an independently instrumented slide or encoder comparators with verified reference positions and speed bounds. Without them, keep manual registration.

## Set up one square pass

1. Disconnect all power. Remove the J3 supply, motor and servo leads and any other external power. Leave J4 empty. The trial uses USB logic power only. Fit the two reflective detectors in their [intended windows](../../electronics/paper/) at Y10 and X ±120 mm, connected to J17 and J18. Do not connect the exit or drop detectors.
2. Use independent active-low, 3.3 V compatible open-drain reference outputs on J19 and J20. Connect each return to pin 1 and its signal to pin 3. Leave pin 2 unconnected at both reference sockets. The board has pull-ups. Verify levels and polarity first. **Never feed 5 V into the GPIO.** A reference must represent the moment a square-cut leading edge crosses the actual Y10 datum on that side, independently of either board's trip point. Verify side-to-side straightness and repeatability. Account for threshold offset, mounting, reference lag and timing accuracy.
3. Use the [same Pico SDK and Arm tools](../diagnostic/README.md#build-and-test) as the scanner. From the repository root build in a fresh directory. This image keeps GP13 low and never commands movement. Do not run it on a wired machine.

```sh
cmake -S firmware/edge_capture -B /tmp/edge-build -Dpicotool_DIR="$work/tools/lib/cmake/picotool"
cmake --build /tmp/edge-build -j2
```

4. Load `edges.uf2` on the isolated bench Pico. Open USB CDC with local echo off and record incoming lines only. Start with all four signals high. Send exactly one capital **E**. Advance the square sheet once on the independent slide and keep all inputs low through the end. Each three-second capture requires at least 20 ms clear at the start and 20 ms covered at the end. Keep speed within the verified bounds between each detector and its reference. Wait for the response before sending another E. Each line reports a new trial, starting at 1 on boot.
5. Save the unedited lines as `run.jsonl`. Use one continuous run per paper, sensor alignment, speed range and lighting condition. Specify the planned trial count. Retain any failed run, investigate and repeat the entire set. With no verified positive minimum speed leave the lower bound at zero. Include independent spatial uncertainty on **each side** in micrometres. Use actual bounds in place of the synthetic examples below.

## Check the whole chain without hardware

```sh
python3 -m unittest firmware.edge_capture.test_reduce
cc -std=c11 -O2 firmware/edge_capture/test_capture.c -o /tmp/check-edges
work=$(mktemp -d)
/tmp/check-edges > "$work/run.jsonl"
python3 firmware/edge_capture/reduce.py "$work/run.jsonl" "$work/offsets.csv" \
  --trials 1 --min-speed 19 --max-speed 20 --error-um 8
python3 -m sim.edge_trial "$work/offsets.csv" --speed-ceiling 20
```

The included synthetic run has 150,001 samples with a 21 µs worst bracket, including a 32-bit timer wrap. At 19–20 mm/s and ±8 µm assumed independent error, the resulting left envelope is −22 to −2 µm and right +5 to +25 µm. The controller screen then accounts separately for its **own** scan phase. The 20 µs capture interval is specific to this dedicated test. It does not increase the scanner or transport rates.

## Interpreting failures

Core 1 reads all four pins in one GPIO snapshot and retains only transition brackets. Each window starts immediately before the previous clear sample and ends just after the first covered sample. Shorter glitches can escape sampling. The JSON uses GP16, GP17, GP18, GP19 order. The converter considers both endpoint times, both speed extremes, expands for the reference error and rounds outward. It uses the larger half-width for both sides because the calibration format has one uncertainty column. It refuses an existing output path.

| Fault bit | Meaning |
|---:|---|
| 1 | Clock order error or sample bracket above 50 µs |
| 2 | Started covered |
| 4 | A covered input returned clear during the capture |
| 8 | Missing input or incomplete window |
| 16 | Too little initial or final dwell |

The native harness tests eight injected failures. The Pico WH image cross-compiles. Physical clock error, signal response and reference uncertainty remain unmeasured. Restore the normal diagnostic firmware and wiring with the machine isolated before other checks.
