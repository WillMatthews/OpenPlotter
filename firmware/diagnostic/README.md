# Pico WH transport diagnostics

[Replay all sensor scans against the pocket controller and batch coordinator](../transport_replay/)

For a square-edge measurement, use the [separate fast edge capture image](../edge_capture/) with the temporary reference wiring.

[![Pico WH on the auxiliary transport PCB](../../electronics/transport/preview.png)](../../electronics/transport/README.md)

Use this firmware to inspect the **Rev A pocket transport** over USB CDC with no motors or servos attached. It reports switch states, thickness ADC, four shaft angles and sampling faults. It cannot run the feeder or accept motion commands. The [transport controller](../transport_control.py) remains an offline model. **Built for RP2040 and tested with simulated sensors. No board has been flashed or measured.**

## Before connecting USB

- Leave J3 actuator power and J26–J34 disconnected. Use USB logic power only for this trial, with J4 disconnected. Inspect the [carrier and cable map](../../electronics/transport/README.md) and verify 3.3 V loads and polarity. Never apply 5 V to the sensor connectors. Remove power before changing harnesses.
- R39 pulls GP13 low through reset. Firmware holds it low. GP0/2/4/6 and GP8/9/12 stay inputs with pull-downs. GP10/11 stay inputs for the shared J7 header. There is no PWM, UART console or Wi-Fi. Verify low ENABLE electrically. A software indication cannot isolate power. Keep an independent hardware cutoff.
- J5 connects to [mux J1](../../electronics/mux/README.md) with pins 1 ground, 2 3.3 V, 3 SDA (GP20) and 4 SCL (GP21). Connect mux J2–J5 in order to the [angle heads](../../electronics/angle/README.md) for pickup, separator, transfer and exit. Use the fitted 2.2 kΩ pull-ups. Leave J5 empty for the contacts-only build.
- J14 is an indication from the independent stop chain. Open reads as a fault, including an absent chain. Do not bridge it to clear a warning. Normal switch testing still works with the chain open.

## Build and test

Run these commands from this directory. Native tests need a C11 compiler and Python 3 for the optional viewer. No Pico SDK is needed for this step.

```sh
cc -std=c11 -pedantic -Wall -Wextra -Werror diagnostic.c report.c test_diagnostic.c -o /tmp/transport-test
/tmp/transport-test > /tmp/transport-samples.jsonl
python3 view.py < /tmp/transport-samples.jsonl
```

The C tests assert 100,001 complete frames with signed wraparound over the 32-bit timestamp boundary, every single transfer failing by timeout, bus error or short count, incorrect mux echoes, direction/polarity problems, time reversal, missed slots, stale samples, invalid angles, magnet faults, contact conflicts and open stop. The four printed records demonstrate tracking, a rejected jump, a halted bus and contacts-only mode. The mock timings are synthetic.

For hardware builds use CMake, Arm GNU Toolchain including newlib, the [Pico SDK 2.2.0](https://github.com/raspberrypi/pico-sdk/tree/a1438dff1d38bd9c65dbd693f0e5db4b9ae91779) and [picotool 2.2.0](https://github.com/raspberrypi/picotool/tree/a7eb3988f0645239185fadb4e25d8279478c2dbb). A standalone local build follows. Choose an empty working directory for the downloads and build products.

```sh
work=$(mktemp -d)
export PICO_SDK_PATH="$work/sdk"
git clone --branch 2.2.0 --depth 1 https://github.com/raspberrypi/pico-sdk.git "$PICO_SDK_PATH"
git -C "$PICO_SDK_PATH" submodule update --init --depth 1 lib/tinyusb
git clone --branch 2.2.0 --depth 1 https://github.com/raspberrypi/picotool.git "$work/picotool"
cmake -S "$work/picotool" -B "$work/tool-build" -DPICOTOOL_NO_LIBUSB=1 -DCMAKE_INSTALL_PREFIX="$work/tools"
cmake --build "$work/tool-build" -j2 --target install
cmake -S . -B "$work/static" -Dpicotool_DIR="$work/tools/lib/cmake/picotool"
cmake --build "$work/static" -j2
"$work/tools/bin/picotool" info "$work/static/transport_diag.uf2"
```

All three variants compiled with Arm GCC 14.2.1 and the SDK's [pinned TinyUSB](https://github.com/hathach/tinyusb/tree/86ad6e56c1700e85f1c5678607a762cfe3aa2f47). Each UF2 identified as RP2040 with USB stdio. No binary is checked in. For each variant repeat the final three commands with a different build directory and the corresponding CMake option. The target is `pico_w` for Pico WH.

| Build | CMake option | I²C and requested schedule | Use |
|---|---|---|---|
| Static | Default | 100 kHz, 10 ms | First full-chain measurements |
| Contacts | `-DCONTACTS_ONLY=ON` | 100 kHz, 10 ms | Carrier by itself, no access to J5 devices |
| Fast | `-DFAST_SCAN=ON` | 400 kHz, 1.8 ms | Measure worst observed sampling intervals after static tests |

## Reading the USB stream

With the appropriate image running on an isolated bench unit, open its USB CDC port in a serial terminal. No input is required. For a Linux text display, substitute the actual device node below. The viewer also accepts recorded JSON lines.

```sh
stty -F /dev/ttyACM0 raw -echo
python3 view.py < /dev/ttyACM0
```

Core 1 samples on absolute slots. Core 0 reports roughly ten snapshots per second. USB can lose records without stalling the scanner. The queue holds two reports. `dropped` counts queue overflow only. A closed terminal, host-side buffering and USB timeouts can also hide lines. Treat silence, truncation, old reports or a missing frame as loss of information. The viewer decodes incoming lines and has no host-side timeout. A visible last line can be stale.

| Inputs | JSON interpretation |
|---|---|
| J6 GP26 | `adc` raw 12-bit ADC0. Needs thickness calibration. |
| J7 GP10/11 | Raw data level on GP10 only. No clock, scale conversion or seat confirmation. Unconnected inputs can float. |
| GP13–15 | ENABLE must stay low. Bridge nFAULT A/B are nominally high when healthy. With J3 absent these do not establish bridge health. |
| J17, J18, J19, J20, J15, J21, J22 | GP16, 17, 18, 19, 22, 27, 28 respectively. Left, right, exit beam, drop, index, pad and transfer presence are active low. Both registration inputs use one GPIO snapshot. |
| TCA9535 P0 | `frame.contacts` bits 0–7 are stock J16, transfer up/down J8, exit up/down J9, pocket fitted and stack clear J10, stop closed J14. A set bit means grounded. |
| TCA9535 P1 | Bits 8 and 9 are independent left and right cam locks at J11 in the pocket trial. Bits 10–13 are left grit up/down J12 and right grit up/down J13. Bits 14–15 are masked. |

`gpio` preserves physical levels at their GP bit positions. `changed` and `contacts_changed` mark observed transitions since the previous queued report. Shorter-than-scan pulses can disappear. `us` timestamps the direct inputs and `age_us` measures time until USB reporting starts. Each `heads` triplet is status, raw angle and completion offset in µs from `start_us`. The viewer shows status/raw/signed count instead. `contacts_us` uses the same origin. `scan_us` covers acquisition, `late_us` is start lateness, `max_us` is worst scan duration and `max_gap_us` is the longest gap between reads of the same head or contact pair. Times are firmware observations including transfer overhead.

## What to verify

1. Power up the carrier alone using the contacts build. Operate each contact independently and observe both states. Test both registration inputs together. Verify J14 reports an open circuit and that simultaneously closing opposing lift switches reports `switch_conflict`. Observe multiple raw ADC readings with no paper and with one and two sheets. The firmware makes no thickness decision.
2. With power off, connect the full chain for the static build. Turn one shaft at a time very slowly. Check the indicated channel, both wrap directions and approximately 4,096 counts per turn within one uninterrupted `epoch`. Record physical forward direction separately for each shaft. Moving the magnet away should mark its channel and invalidate all counts. Restoring the magnet should start a new zero. An unchanged angle could be a stationary shaft or a frozen sensor.
3. Check each branch with a scope before using fast mode. Review the [cable and timing budget](../../electronics/angle/sampling.py). Require zero missed slots and no fresh timing faults. Exercise USB disconnect and reconnect and compare the retained `ever`, `max_gap_us` and `missed` values. The fast trial needs gaps ≤2,000 µs. Even a clean bench trace cannot qualify motor noise, grip, paper registration or automatic operation.

## Fault handling and bus details

On startup the scanner verifies the [TCA9535](https://www.ti.com/lit/ds/symlink/tca9535.pdf) at 0x20 has both banks configured as inputs with no polarity inversion. This is a read-only check. Full scans select one [TCA9548A](https://www.ti.com/lit/ds/symlink/tca9548a.pdf) channel at 0x70, issue STOP, verify its mask and read [AS5600](https://cdn-learn.adafruit.com/assets/assets/000/138/130/original/Magnetic_Rotary_Position_Sensor_AS5600_Datasheet.pdf) status and RAW ANGLE together at 0x36 from 0x0B. After four channels, the scanner verifies mask zero before reading both contact bytes. The only writes are volatile mux selection and register pointers. No sensor configuration, calibration or OTP writes occur.

- **Halted bus** — Any incorrect transfer count, bus error, bad mask, wrong expander configuration, backwards clock or exceeded deadline halts I²C. `frame` becomes null. Direct inputs continue. `addr` is the 7-bit address in decimal. `stage` counts individual SDK calls from one. In full scans each head takes four calls, followed by two to disconnect and two to read contacts. Startup instead uses two mux calls and four configuration calls. `rc` is the last transfer return value. During a fault a branch can remain selected. Inspect wiring with power removed and restart all logic together.
- **Broken continuity** — Magnet status must satisfy `(status & 0x38) == 0x20`. Require a 12-bit reading, a gap ≤12 ms static or ≤2 ms fast, and steps ≤48 counts static or ≤8 fast. These are provisional diagnostic thresholds. Faults expose raw data, replace all four counts with null and reset the baseline on the next valid frame. Counts are signed shortest-path sums. Fast rotation can alias. Never subtract across epochs. `axes_bad` and `ever_axes` use bits 0–3 in mux order.
- **Contact faults** — Open stop or conflicting ends appear in `fault`. Shaft diagnostics remain available. `ever` retains fault classes until reset. `bad` counts affected scans. `sampler_silent` indicates core 0 received no report for 500 ms.
- **Timing limits** — Each full frame has 20 SDK calls and 441 SCL clocks. The [pinned SDK](https://github.com/raspberrypi/pico-sdk/blob/a1438dff1d38bd9c65dbd693f0e5db4b9ae91779/src/rp2_common/hardware_i2c/i2c.c) uses one absolute deadline supplied to each call. The adapter checks read STOP completion before changing addresses. The SDK has a TX FIFO wait without an internal timeout. A wedged core can therefore outlive the deadline. The independent reporting core provides a warning only. This firmware provides no safety interlock.
