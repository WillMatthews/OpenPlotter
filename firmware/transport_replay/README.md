# Replay the pocket controller from USB scans

**Read-only hardware-in-the-loop trial.** Record the sensors on an unpowered mechanism, then replay the file through [Transport](../transport_control.py). Add an explicit host timeline to check a full cycle through the pocket [batch coordinator](../../host/openplotter/batch.py). All requested outputs appear as text under `mock`. The replay opens files only. It cannot drive GPIO, send G-code, supply a missing switch or start another page by itself.

[![Acquisition sequence on a 1.8 ms scan and 55 missing records between ordinary USB reports](replay.svg)](replay.svg)

The stock [Pico diagnostic](../diagnostic/) samples at up to one frame per 1.8 ms but reports about ten times a second. Its USB logs can help diagnose wiring. They cannot establish pulse order or a 2 ms sample bound. Use **inspection** for those logs. For replay use the optional every-scan logger below. The first missing or malformed record latches a hold. There is no interpolation or automatic recovery.

## Try the examples first

Run from the repository root with Python 3.11 or newer. The inspection and passive checks use the standard library. For a plan or the tests activate the [host environment](../../host/) first. The examples are synthetic, including their calibration values.

```sh
export PYTHONPATH=host
folder=firmware/transport_replay/examples
python -m firmware.transport_replay.replay "$folder/sparse.jsonl" --inspect
python -m firmware.transport_replay.replay "$folder/rest.jsonl" --profile "$folder/profile.json"
python -m firmware.transport_replay.replay "$folder/false-lock.jsonl" --profile "$folder/profile.json"
python -m firmware.transport_replay.replay "$folder/rest.jsonl" --profile "$folder/profile.json" --plan "$folder/hold-plan.json"
```

The first command shows raw readings. The second ends disarmed with zero completed sheets. The last two deliberately exit 1 with a left cam locked on a lowered arm, then a page cut short during preparation. Replaying `sparse.jsonl` with the profile also holds. Exit 2 indicates invalid setup or file input outside a replay. Inspection never grants a pass.

### Rehearse two complete pages

```sh
export PYTHONPATH=host
trial=$(mktemp -d)
python -m firmware.transport_replay.fixtures "$trial/two" --pages 2
python -m firmware.transport_replay.replay "$trial/two/scans.jsonl" \
  --profile firmware/transport_replay/examples/profile.json \
  --plan "$trial/two/host.json" > "$trial/result.jsonl"
tail -1 "$trial/result.jsonl"
python -m unittest -v firmware.transport_replay.test_replay
```

[The generator](fixtures.py) runs the [feeder bench](../../sim/feeder_trial.py) on a 1.8 ms scan grid, encodes physical polarities and wraps 12-bit angles in both directions. It writes about 15 MB per sheet. A single fixture produced 31,544 scans and reached the following states. The 200 ms plot and 50 ms dry intervals exercise logic only.

| Time since first complete scan | Observation |
|---:|---|
| 9 ms | Explicit page start, request 1 |
| 3,511 ms | Pocket present and stack clear, release requested |
| 38,314 ms | Registration confirmed, mock plot request |
| 49,086 ms | Exit clear, count the last roller advance |
| 49,361 ms | Begin raising the exit, watch drop and independent seating signals |
| 49,968 ms | Beam occupied then clear, lift confirmed up |
| 50,468 ms | Seating pulse and settling time confirmed |
| 56,777 ms | Re-park confirmed, page counted, no remaining outputs |

The test suite checks every pocket input, both cam channels, stop and bridge faults, bad or missing angles, USB truncation, duplicate fields, scan loss during a plot, stale heartbeat, off-grid events, wrong request ticket, ADC gaps and two consecutive pages. Completion needs all eleven confirmations per sheet.

## Capture a real bench record

1. Follow the [diagnostic isolation procedure](../diagnostic/README.md#before-connecting-usb). Use USB logic power alone. Leave actuator power J3, auxiliary supply J4 and motor and servo connectors J26–J34 unplugged. Check GP13 physically low. Keep the independent stop chain intact. An open J14 is a fault. Never bridge it to make a replay pass. Use the [pocket wiring](../../electronics/transport/) with J7 connected only to a compatible 3.3 V seat-pulse adapter. The diagnostic cannot read an unprocessed HX711 stream.
2. Begin with the stock contacts-only and static builds. Operate one contact at a time, verify both cam switches, check magnet quality, confirm direction and measure ADC ranges. Check the I²C waveform before the fast trial. Never change harnesses while powered.
3. For continuous capture use the same pinned SDK, Arm tools and picotool installation as [the diagnostic build](../diagnostic/README.md#build-and-test). With `PICO_SDK_PATH` and `picotool_DIR` set, prepare a fresh build from the repository root.

```sh
work=$(mktemp -d)
python3 firmware/transport_replay/build_capture.py "$work/src"
cmake -S "$work/src" -B "$work/fast" -DFAST_SCAN=ON -Dpicotool_DIR="$picotool_DIR"
cmake --build "$work/fast" -j1
picotool info "$work/fast/transport_diag.uf2"
```

[The helper](build_capture.py) copies the existing unpowered diagnostic, requests a report on each scan and expands the queue from 2 to 32 records. A regression test checks that those are the only changes to the sampler. The RP2040 USB image compiled locally. **No flash or physical throughput test was performed.** A USB or formatting stall can still lose records. A synthetic stream is about 270 kB/s. A full 32-slot queue stores about 58 ms. Treat any loss as an unsuccessful acquisition.

4. On an already isolated unit running the selected logger, use a raw serial terminal or these Linux commands. Substitute the actual USB CDC node. Capture complete lines. A connection opened mid-line or a partial last line is rejected. Keep the raw file for inspection even if it fails. The replay cannot detect a lost tail after a final intact record unless a requested page or event remains outstanding.

```sh
port=/dev/ttyACM0
stty -F "$port" raw -echo
head -n 2000 < "$port" > "$work/capture.jsonl"
python3 -m firmware.transport_replay.replay "$work/capture.jsonl" --inspect
python3 -m firmware.transport_replay.replay "$work/capture.jsonl" --profile measured-profile.json
```

5. Record the harness revision, media, measured calibration, observer and logger build alongside the file. A passive trace runs disarmed. A disconnected drive supply can leave fault inputs high, and floating seat inputs can look plausible. Neither counts as evidence of actuator readiness. No real host event recorder is included.

## Calibrate the input mapping

Use the keys in [profile.json](examples/profile.json) with measured values. The example thresholds must stay with the synthetic examples.

| Inputs | Conversion and required evidence |
|---|---|
| GP13, GP14/15 | Any ENABLE high or transition is rejected. Both bridge nFAULT signals must read high. |
| GP16/17/18/19/22/27/28 | Active-low registration left/right, exit, transient drop, index, pad and relay entry. GP16/17 share the direct GPIO sample. |
| GP10 | `seat_active` must be 0 or 1 for a measured pulse adapter. Separate fresh seat and drop transitions are mandatory. |
| GP26 | `empty` and `single` are inclusive 12-bit raw ADC intervals. Both exclude rail values. Keep a guard band, test double sheets and reject overlapping media responses. Every other sample holds. |
| P0 bits 0–7 | Stock, relay up/down, exit up/down, pocket fitted, stack clear and stop closed. The diagnostic already inverted grounded contacts. |
| P1 bits 0–5 | **Left cam lock and right cam lock**, then left arm up/down and right arm up/down. Never infer lock from arm height. Both locks are required while raised outside transitions. |
| Mux channels 0–3 | Pickup, separator, relay and exit. `direction` gives the measured forward sign for each. Compare signed changes with the firmware counts. The real [angle adapter](../transport_io.py) supplies monotone peak counts to the controller at 4,096 counts/rev. |
| Edge offsets | `left_um`, `right_um` and `max_mm_s` are measured signed detector offset intervals and a speed ceiling. See [edge capture](../edge_capture/). Raw arrival difference rounds outward before the registration check. |

## Clocks, host evidence and holds

The [decoder](scans.py) checks the 64-bit direct timestamp, absolute slot from `start_us - late_us`, each head completion and the contact read. It rejects non-increasing streams, skipped slots, gaps over 2,000 µs, stale firmware epochs, changed-bit inconsistencies, age over 100 ms, sticky fault flags and counter disagreements. The software tick uses integer milliseconds relative to the first **completed** frame. It never uses the USB receive clock. This does not make the four head reads simultaneous. Report age covers only the firmware delay before printing. No latency guarantee extends to the host.

The optional JSON plan contains `pages` (1–10), `dry_ms`, `plot_ms` and an ordered list of `events`. Give each event the exact direct-input `us` of the scan on which it is available. Combine fields for that scan. Never round a host arrival backwards or align wall time by guesswork. Without a proven shared time reference, use the passive mode or a clearly labelled synthetic plan. One timing budget applies to all pages.

- A `beat` is a strictly increasing positive heartbeat sequence number. Scans do not imply heartbeats.
- A `start` needs a fresh beat and explicit `path_clear` and `tray_free` booleans, both true. Use [hold-plan.json](examples/hold-plan.json) for syntax.
- A `reply` is the exact request ticket and response string, for example `[1, "idle_centred_pen_up"]`. Unmatched replies hold. The host confirmation order and 25 s registration allowance match the feeder rehearsal.

Read the first `fault` together with its scan index, the preceding transition, and `last_valid_inputs`. A hold clears requests and simulated intents. Inspect the physical mechanism independently, remove any uncertain sheet, re-establish reference and begin a fresh recording. There is no mid-page restart. A successful mock cycle verifies the supplied evidence against the software policy. Pressure, slip, cutoffs, actuator timing, sensor placement and ink transfer still need separate physical trials.
