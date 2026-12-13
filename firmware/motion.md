# OpenPlotter Motion commissioning

For the FEETECH FS90, check [horn direction and pulse endpoints](../docs/pen-drive.md) before commissioning. The trial uses reversed endpoints.

![Front panel PCB with the three switches and LED](../electronics/panel/preview.png)

Use [motion.yaml](motion.yaml) only with the custom ESP32-WROOM-32E-N4 motion board, two standalone TMC2209s and a pen servo. The [DLC32](README.md) has a different step bus and pin map. This profile is for supervised, manually registered sheets. It has passed Linux simulation and still needs hardware commissioning.

The [optical home kit](../electronics/home/) shares the paper header supply and needs the separate active-high X profile. Keep the active-low profile below for the original contact switch.

## Pin contract

| Function | ESP32 GPIO | Behaviour |
|---|---|---|
| X STEP / DIR | 26 / 27 | Positive step pulse, normal direction |
| Y STEP / DIR | 14 / 13 | Positive step pulse, inverted direction |
| Both driver ENN inputs | 25 | High disables both |
| HOME_N (X) | 34 | Active low, negative X homing only |
| PAUSE_N | 35 | Active low feed hold only |
| LOAD_N, PEN_N, PAPER_N | 33, 16, 17 | Active low user inputs P0, P1, P2 |
| STATUS | 21 | Active high user output P0 |
| Pen servo | 32 | 50 Hz signal, provisional 1,350–1,650 µs |
| UART0 TX / RX | 1 / 3 | Keep for flashing and console |

Check module markings before assembly. The [WROOM-32E datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf) lists the N4 with 4 MB flash and no PSRAM. A PSRAM substitution may occupy GPIO16/17. GPIO13/14 double as JTAG MTCK/MTMS inputs. Neither is a boot strap. Leave JTAG disconnected. There is no SD card or SPI configuration. GPIO34/35 are input only and have no internal pulls. Verify 10 kΩ pull-ups to 3.3 V on HOME_N (R6), PAPER_N (R7) and PAUSE_N (R9) even with the panel unplugged. LOAD_N and PEN_N use panel pull-ups plus internal pulls on GPIO33/16 so these inputs remain inactive with J7 absent after firmware starts. This mapping avoids the GPIO36/39 interrupt caveat in the [ESP-IDF GPIO reference](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/gpio.html).

**Expect holding torque during startup.** Check the external pull-up on ENN and pull-downs on STEP during reset. Once firmware starts, [Axes](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Machine/Axes.cpp#L44-L49) configures the shared output [initially low](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Pins/GPIOPinDetail.cpp#L129-L137). The [idle setting of 255](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Protocol.cpp#L1088-L1104) keeps drivers enabled between moves. A homing alarm blocks commanded motion but cannot isolate motor power. Keep a power disconnect accessible.

## First power-up

1. With power removed, verify polarity, common ground, motor winding pairs and current settings. Use J1 for switched motor power and J2 for regulated logic and servo power. Connect a 3.3 V UART adapter to J9 with its RX on pin 2, TX on pin 3 and common ground on pin 1. For 16× standalone stepping check **MS1 and MS2 both high** at each driver, per [TMC2209 §3.4](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_Datasheet_rev1.09.pdf#page=14). Start with motor power isolated and the servo linkage detached. Never unplug a live motor.
2. Back up existing settings, install the matching [FluidNC revision](https://github.com/bdring/FluidNC/tree/166deb85f01554be0a7fe7994489117870aaa2e3) for classic ESP32 and copy the hardware profile as `config.yaml` into local flash. Check the console for the OpenPlotter Motion board, RMT stepping, correct GPIO numbers and unhomed alarm 14. A missing negative switch warning for **Y only** is expected with the manual datum. Investigate any other warning. Verify `$10=1` for machine positions. Use `?` to check X and hold indicators while operating their switches. Confirm both release. An open X switch wire can look like an idle switch.
3. With the drive mechanically decoupled, verify X seeks left and the switch stops the seek. Measure the servo waveform unloaded. Z4 should lift and Z0 should lower. Check travel and adjust the horn and limits before attaching a pen. Check J8 pin 2 for the regulated 5 V rail and pin 3 for the buffered servo output. Power down before reassembly.
4. Test an empty assembled machine first. Use full `$H` only on an empty rig or with the sheet registered. It assigns Y0 at the current position without moving the paper, raises Z and homes X with a 2 mm pull-off. Require Idle at MPos 2,0,4. Start with short pen-up moves. Positive X must travel right and positive Y must feed towards the front. Check the entire 260 × 195 mm envelope for interference. Check idle driver temperatures.
5. For a sheet, register its rear edge at cabinet Y +198 mm with the pen line at −9 mm. Remove the stop before moving. Re-home and use the [calibration pattern](../docs/calibration.md) on scrap. Nominal X is 3,200 pulses per 40 mm belt travel. Y uses 9,600 pulses per revolution of a 16.6 mm effective wheel, giving 184.083 pulses/mm. At 40 mm/s the demands are 3.2 and 7.36 kHz. Calibrate under actual pinch load. Leave the pen up and withdraw the sheet manually with the pinch arms lifted.

## Panel and paper checks

PAUSE requests feed hold. Releasing it cannot restart a job. The pen may stay on the page. The current [host sender](../host/openplotter/stream.py) handles its own interactive pause and can abort on an unexpected external hold. If the host loses synchronisation, clear the queued job, inspect the sheet and re-home before starting again. Test the physical button with a short pen-up move under direct console control first.

LOAD and PEN have no motion bindings. PAPER does not gate homing, start feeding or initiate ejection. After homing, send `M66 P0 L0` then `(PRINT,value=#5399)` as separate lines to inspect LOAD. Substitute P1 for PEN and P2 for PAPER. Expect 0 inactive and 1 asserted. Repeat both states. The pinned [M66 implementation](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/GCode.cpp#L2278-L2294) supports immediate sampling. A brief button tap between reads can be missed. Send `M64 P0` to light STATUS, then `M65 P0` to extinguish it. No automatic LED state is implied.

## Reproduce validation

Use the [Linux capture prerequisites and pinned checkout](../docs/firmware-sim.md) including the installed host package and PyYAML 6. The strict schema validator also needs jsonschema. Run from the repository root. Use a fresh binary path for a rebuild.

```sh
.venv/bin/python -m pip install jsonschema
.venv/bin/python ../FluidNC/tools/validate_fluidnc_config.py --no-auto-install --json firmware/motion.yaml
.venv/bin/python -m unittest discover -s tests -p 'test_motion_profile.py'
python3 sim/firmware_build.py ../FluidNC --out plots/motion/native --jobs 2
.venv/bin/python sim/motion_smoke.py --verbose
```

The strict schema check reported zero errors and warnings. All five profile tests passed. A sixth test compared the configured GPIOs with the generated KiCad PCB nets, including both drivers, their 16× straps, the servo buffer and J5–J9. It passed with KiCad 9. This test skips when the board or Python bindings are missing. To run it on Linux with system KiCad and PyYAML, repeat the unittest command with /usr/bin/python3. The [runner](../sim/motion_smoke.py) uses local pipes and an isolated temporary filesystem per boot. The first boot replaces only RMT with Simulator. It retains all GPIO assignments and requires alarm 14 and rejection of a move with error 9. Further boots substitute a fixed X datum for the physical switch. Never install a capture profile on hardware.

| Native check | Observed |
|---|---|
| GPIO and panel diagnostics | Expected pin log, STATUS commands accepted, all three M66 reads returned 1 |
| Far corner with pen down | MPos 262.000,194.999,0.000 |
| Fitted two-pen SVG | 259 and 171 lines, parked after each layer |
| Calibration | 2,742 lines, 7,586.9 mm ink, parked |
| X263, Y196 and Z5 in separate processes | Each triggered soft limit alarm 2 |

The [capture GPIO stub](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/capture/gpio.cpp) always reads low, explaining its additional active-H startup warning. That warning on a physical board requires investigation. Coordinates come from the controller's step accounting. These checks cannot validate switch edges, hold response, real RMT pulses, LED voltage, servo timing, paper movement or registration accuracy.
