# Lean A1 · socketed hand-feed controller

[Servo and motor rail simulations](../../../electronics/validation/) flag a 4.775 V pen minimum in the fixed 5 V example. Check the moving end of the cable as well as J7.

[Installed PCB and revised base drilling](../../../cad/lean/) · [Replacement sled print bed](../../../cad/printset/#optional-hand-feed-changes)

**Bench candidate for the manual A4 grit-wheel machine.** A 90 × 70 mm two-layer PCB carries a USB-powered ESP32, two 16× stepper drivers, an X home switch input and a buffered pen servo. Six socket strips let the three modules lift out individually. The power brick, cutoff and servo regulator stay outside the PCB. No batch transport, onboard storage or control panel. Nothing has been fabricated or powered.

[![KiCad render with three socketed modules and driver coolers](preview.png)](preview.png)

[Print the A4 socket gauge](gauge.pdf) · [Schematic PDF](schematic.pdf) · [Hand assembly BOM](parts/bom.csv) · [FluidNC profile](config.yaml) · [KiCad project](lean.kicad_pro) · [PCB](lean.kicad_pcb) · [Schematic](lean.kicad_sch) · [Bare-board Gerbers and drills](manufacturing/gerbers.zip)

[Populated STEP](lean.step) · [Mounting, pin and assembly drawings](drawing.pdf) · [Layer overview](layers.png) · [Vector layers](layers/) · [Home input and connector faults](signals.md)

## What it costs

The [manual basket](../README.md) already includes the three plug-in modules (£9.80), 24 V supply and external 5 V regulator (£12.72). The custom PCB **replaces** the £1.38 cut-down solder board. With stock offcuts the parts subtotal becomes **£146.33 plus the extra rows in the BOM**. Only £3.67 remains against £150 before delivery. Budget for the full PCB order minimum, six socket strips, terminals, passive parts, buffer and any additional carriage. The £9 switches and wiring allowance also needs checking against the actual leads, fuses, cutoff and switch. No delivered sub-£150 claim.

Enter the actual incremental charge including VAT and shipping in `python3 parts/cost.py 10.00` from here. £10 is an illustration. The calculator credits one solder board and leaves the original basket's delivery charges in place.

## Check the parts first

Print [the gauge](gauge.pdf) at 100% and measure its 100 mm line. Check the two header rows on each module against the dots. Then compare **every label** with [the schematic](schematic.pdf). View the component side with the power terminals away from you.

* **U1** uses the [Kunkune 30-pin ESP32](https://kunkune.co.uk/shop/esp32-esp8266/esp32-wroom-30-pins-nodemcu-development-board-wifi-bluetooth/). Its [listing photograph](https://kunkune.co.uk/wp-content/uploads/2022/03/ESP-3230pin.jpg) identifies the two rows. The [DOIT V1 reference](https://olerast.com/en/tools/pinout/esp32-doit-devkit-v1) gives nominal 25.40 mm row spacing. EN and 23 face the antenna end. VIN and 3V3 face USB. Reject a 22.86 mm variant or reversed pinout. The seller's photograph alone cannot guarantee spacing.
* **U2 X and U3 Y** use [Kunkune DRV8825 modules](https://kunkune.co.uk/shop/servo-motors-and-shields/drv8825-stepper-motor-driver-with-heatsink/). Require [12.70 mm rows on 2.54 mm pitch](https://www.pololu.com/file/0J1075/drv8825-stepper-motor-driver-carrier-high-current-dimension-diagram.pdf), EN upper left and VMOT upper right. Check labels from above, particularly FAULT and GND. Reject incompatible modules. Heatsink and potentiometer locations can vary.
* **U4** is [SN74AHCT125N](https://uk.farnell.com/texas-instruments/sn74ahct125n/logic-bus-buffer-tri-st-qd-14dip/dp/3119387) in a through-hole DIP. Its [TTL input](https://www.ti.com/product/SN74AHCT125) accepts the approximately 3.0 V high after R8/R9 at a 3.3 V drive. Keep the unused channels disabled. **D1** can be [SB560-E3/54](https://www.digikey.co.uk/en/products/detail/vishay-general-semiconductor-diodes-division/SB560-E3-54/1023532). Check the axial lead fit and bend radius before purchase.
* **J2** takes four short labelled leads to the [WAV-29035 6–36 V to 5 V module](https://thepihut.com/collections/voltage-regulators-buck-converters/products/dc-dc-buck-mini-module-3-3v-5v). Secure it on insulated supports. Its advertised maximum does not qualify the wiring or PCB at 4 A. Size and fuse the output branch for one measured pen servo and its cable.

## Fit inside the manual cabinet

[![Populated top, underside and both copper layers](layers.png)](drawing.pdf)

The [module models](modules.py) show expected envelopes. U1 assumes a 28.2 × 51.8 mm PCB with the antenna edge 10.7 mm beyond the first row. U2 and U3 each assume 15.24 × 20.32 mm and a 9 × 10 mm cooler. All sit on 8.5 mm sockets and 2.54 mm header spacers. The package shapes, USB opening and positions of individual components are estimates. Measure the supplied modules, especially their board underside clearance and cooler height.

The [fit check](fit.py) reads the populated STEP back and checks the module placements, USB end and twelve heatsink fins. At the [common sled datum](../../../cad/electrics.py) X−113 Y20 Z7, its 263 solids clear all 73 tested manual cabinet and sled items, including the posts and screw heads, at the neutral pose.

The plug volumes reserve initial wire space only. The USB probe assumes an 11 × 18 × 6 mm plug, a Ø4 cable and a 16 mm radius turn towards the left. It stops at X−116. J1 and J2 reserve 16 mm behind the PCB and J3 through J7 reserve 20 mm above their connector area. The J5–7 probe permits the mating socket to surround its own header. Route the remaining harness, regulator, cutoff, shield and cable restraint separately before relying on a closed cabinet. The test omits those parts and any moving or service sweep.

## Assemble and inspect

1. Keep power off and modules out. Fit resistors, D1 with band towards J2, low-profile ceramics, U4 with pin 1 at the upper left, headers and sockets, then terminals and radial capacitors. Square pad is pin 1, positive on C1–C3. Solder one contact first on each strip and verify perpendicular alignment. Leave J8 open.
2. Under U1, the left column of resistors from top to bottom is R1–5, R8, R9. R6 and R7 are the lower right pair. Keep C5 and C6 and all resistors below 6 mm, inspect the underside of U1 for protruding pins and confirm a real gap before seating it. Separate socket courtyards permit these parts under the module.
3. Fit M2.5 insulating spacers on 82 × 62 mm centres. The four Ø3.2 holes match the motion board pattern. Use nylon hardware near the antenna. Copper is pulled back from the antenna end. Use USB for commissioning. Check USB plug access, cable bends, terminal access, the external regulator and the installed height of the driver coolers and electrolytics against the actual deck. The main-board cable studies do not qualify this assembly. Keep the board outside the shelf case until checked.

| Port | In order starting at square pad | Check |
|---|---|---|
| J1 | +24 V, return | Rightmost positive. Use a protected isolated 24 V, 2 A supply, DC-rated inline fuse and accessible independent power cutoff upstream. |
| J2 | IN+, IN−, OUT−, OUT+ | Right to left. Both negative pins share ground. OUT+ carries regulated 5 V **back** to the PCB. Swapping IN+ and OUT+ would apply motor voltage to the servo rail. |
| J3, J4 | B2, B1, A1, A2 | Rear to front. Identify the winding pairs with a meter first. Use keyed XH leads with strain relief. |
| J5 | Ground, normally closed contact | Released switch closes to ground. Open on contact with X home. No external voltage. |
| J6 | Anode, cathode, emitter, collector | Optional bare TCRT5000 via a wired lead. R3 limits emitter current. R4 pulls the collector up to 3.3 V. GPIO35 is diagnostic only. |
| J7 | Signal, +5 V, ground | R10 limits signal current. Verify the actual servo lead colours and key the plug before use. |
| J8 | 3V3, AWAKE | Unpowered setup link for both drivers' RESET and SLEEP. It cannot isolate motor or servo power. |

## Commission under supervision

1. Disconnect USB and 24 V before changing any plug, jumper or module. Wait for the capacitors to discharge. Check continuity and polarity, isolation of U1 VIN and absence of rail shorts. D1 provides series reverse protection on the positive input. It cannot protect a miswired buck, backfeed path or overvoltage. The USB and motor returns are common.
2. With the buck output disconnected from J2 and all plug-in loads removed, check the regulator separately under current limit. Verify 5 V before connecting OUT+. With J8 open and U1–3 absent, check VM at both driver pin 16 positions and 4.5–5.5 V across U4 pins 14 and 7. Reject motor voltage on any logic node. Check rail startup and decay with USB alone, external DC alone and both sources before adding motors.
3. Seat U1, use [config.yaml](config.yaml) only on this pinout and inspect startup messages. X step/direction use GPIO23/22, Y 19/18 inverted direction, shared disable GPIO21 and pen GPIO32. Check R6 holds disable high while the ESP32 resets and R7 holds AWAKE low with the link absent. Check that USB removal leaves both drivers asleep. FAULT outputs are unmonitored.
4. With motion inhibited, query `?` and check GPIO34 reports X only when J5 opens, including a disconnected cable. R1 and R2 give about 0.22 V closed and 3.3 V open, with C5 filtering the input. A broken wire can mimic home. Hard limits are off. Confirm both transitions and direction before attempting homing. Test the unloaded servo with the horn removed and check boot, reset, cutoff and USB loss for unexpected strokes. Begin at 50 Hz and 1350–1650 µs. Verify pen clearance independently.
5. Check each [DRV8825](https://www.ti.com/lit/ds/symlink/drv8825.pdf) carrier and winding rating before connecting motors. M0 and M1 are grounded, M2 is high, STEP is 4 µs and direction delay 2 µs. Determine actual sense resistor and VREF circuit. For direct reference drive, full-scale phase current is VREF divided by (5 × sense resistance in ohms). Never assume the [Pololu example](https://www.pololu.com/product/2133) sense value on a clone. Set a low verified current first. Keep belts off for first motion. Fit J8 only with all power removed and the hardware cutoff available.
6. Start with one driver and short low-speed moves clear of stops. Check direction before restoring belts. Recheck X home at slow seek speed. Confirm manual Y registration and Z4 up before using the [calibration procedure](../../calibration.md). Re-register after a reset, slip or power loss. The 3:1 drive assumes 184.083 steps/mm until measured.
7. Scope VM at both drivers during startup and deceleration. C1 and C2 add 100 µF each locally, but D1 blocks regenerative current returning to the supply. Require margin below the buck's 36 V ceiling. Measure 5 V at J7 during a pen lift and verify no brownout, switch glitches or false steps. Stop on overshoot or droop. Measure the combined load against the 2 A source and check D1, terminals, motor and driver temperatures at sustained idle and during dense plots. A 0.6 V diode drop at 2 A would dissipate 1.2 W. FluidNC's idle value 255 retains holding current. Rework for thermal or transient problems before enclosure use. Repeat the [tracking gate](../../bench.md#tracking-gate) after drive changes.

## Reproduce and verify

Run from this directory using KiCad 9 with its Python module and stock footprints, PyYAML, a C++17 compiler Inkscape, Pillow, ReportLab, pdfunite, the KiCad 3D library and the project's CadQuery environment. Use the CAD environment for `python3` and make Pillow and ReportLab available to KiCad's Python for the drawings. The native project embeds the two module footprints and ships the local libraries. Regeneration overwrites hand edits. Use `verify.py` alone for a read-only check of the current design and archive.

```sh
python3 modules.py
/usr/bin/python3 pins.py
/usr/bin/python3 design.py
/usr/bin/python3 verify.py --export
/usr/bin/python3 verify.py
/usr/bin/python3 views.py
python3 fit.py
python3 switch.py
```

KiCad ERC, DRC and schematic parity reported **zero errors or warnings**. The separate checker verifies pin assignments for 29 components, socket pitches, motor trace widths, all 135 front copper flashes, 136 plated drill hits, four non-plated mounting holes and the outline. The ZIP contains two copper layers, masks, legends, outline and separate drills for 1.6 mm FR-4 with 35 µm copper. No paste stencil or placement file is needed. Inspect the plots with the actual vendor's tolerances before fabrication.

For an optional offline firmware test, build the [local Linux capture binary](../../firmware-sim.md), then from repository root run

```sh
PYTHONPATH=host:sim .venv/bin/python docs/lean/controller/smoke.py plots/firmware-native
```

The capture at upstream revision `166deb85` accepted 2,742 calibration lines, reached X262 Y194.999 Z4 and Z0, parked and rejected Y196 and conflicting units. It logged the switch warning for negative Y homing because Y uses manual registration without a switch. The test substitutes simulated X/Y step and direction pins, a simulator engine and position assignment for X homing. It retains GPIO21, GPIO34 and GPIO32 declarations. Real RMT timing, switch operation, USB behaviour, thermals, RF and mechanical fit still require measurements.
