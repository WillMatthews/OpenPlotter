# Motion control · A3

**Use A3 for review.** Replace all earlier fabrication and placement files together. A3 moves and rotates C12 and C22, brings the filter returns directly to the exposed pads and keeps the surrounding copper fill off both paths. The board outline, connectors and BOM stay the same. It retains the [paste clearance changes](../stencil/) introduced in A2.

[![Top copper around both drivers, with the local returns highlighted](../copper/drivers.svg)](../copper/)

See [TMC2209 §21.3](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf#page=81) and the [exported copper check](../copper/). Confirm both 0805 capacitors appear at 180° in the placement file, X27.30 and X63.00 at Y45.65 mm. Inspect solder under the driver and measure 5VOUT ripple at the capacitor under load.

[![ESP32, both motor drivers, servo interface and rear power connections](preview.png)](drawing.pdf)

[KiCad project](motion.kicad_pro) · [Schematic](schematic.pdf) · [3D STEP](motion.step) · [Assembly and mounting drawing](drawing.pdf) · [Vector plots](layers/) · [Gerbers and drills](fab/gerbers.zip) · [BOM](fab/bom.csv) · [Placement](fab/placements.csv)

**Prototype awaiting first article.** This 90 × 70 × 1.6 mm four-layer controller replaces the DLC32 plus two driver modules on the existing sled. The firmware, electrical connections and cable exits change. The hand-fed plotter needs no feeder PCB. A separate [transport controller](../transport/) handles the optional top loader.

![Front, underside, outer copper layers and two internal planes](layers.png)

## Rear and side connections

Read the assembly map from above with the antenna pointing towards you. Both screw terminals face the rear. **Do not interchange the two supplies.** On each, the right contact is pin 1 positive. Confirm against the underside markings before wiring.

| Connector | Pins in number order | Connection |
|---|---|---|
| J1 | +12 V, GND | Externally fused and switched motor supply |
| J2 | +5.1 V, GND | Separately regulated logic and pen servo supply |
| J3 | B2, B1, A1, A2 | X carriage. Check winding pairs before connection |
| J4 | B2, B1, A1, A2 | Y paper drive with 3:1 reduction |
| J5 | GND, HOME_N | X home switch, contact closes to ground |
| J6 | GND, 3.3 V, PAPER_N | Optional active-low sheet input for the motion profile |
| J7 | GND, 3.3 V, LOAD_N, PAUSE_N, PEN_N, STATUS | [Front panel](../panel/), straight-through cable |
| J8 | GND, 5.1 V, servo pulse | Check the connector colours and polarity. This header has no key |
| J9 | GND, TX, RX | External 3.3 V USB–UART service adapter, cross TX and RX, leave its power lead disconnected |

J6 and J9 use the same shell with different functions. Label and continuity-test the harness off the machine. Do not connect a second 3.3 V output to a sensor powered by the feeder. J6 is a dedicated local input. No automatic feeder handshake is implemented here.

## Component and placement review

1. Use [the fabrication checklist](../README.md) for this **61-placement**, top-side build including through-hole headers. Ask the assembler to retain the exposed module antenna overhang when adding rails. Verify fiducial and panel requirements before release. Do not route wires or metal under the antenna. Check Wi-Fi with the shelf installed.
2. U1 must be [ESP32-WROOM-32E-N4](https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf) with 4 MB flash and no PSRAM. Its mechanical centre is at **X40 Y7.5** in the placement file. The ground pad is offset. The local footprint uses 0.30 mm tented holes in the spaces of its exposed-pad array. Check the assembler's solder-mask capabilities.
3. Check the [driver setpoint and heating analysis](current.md). U2 and U3 have pad 1 at upper left on the board and [bottom left in the catalogue](https://image.easyeda.com/component_svgs/prod/e030de0c0bae4048b665d316821f1217.svg?t=1789065655). Each uses a 3.7 mm exposed copper pad, separate sense returns and three corner ground vias plus one via at grounded pin 13. Check solder coverage under both drivers. C16 positive faces down, C26 positive faces left, C8 positive faces right. D1 cathode faces down.
4. U4 is the **non-R** [AP7361C-33E-13](https://www.diodes.com/assets/Datasheets/AP7361C.pdf), pins IN, GND, OUT with a grounded tab. Verify the exact variant. At 5.1 V and 250 mA average, the LDO dissipates approximately 0.45 W. The datasheet's minimum-layout 110 °C/W figure suggests about 50 °C junction rise at that load. Test the actual board during wireless transmission with the enclosure shut. The servo draws from the external 5.1 V rail via J2. U5 [translates the pulse](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf) to that rail.
5. The terminal preview uses a Phoenix body of the same pitch and the driver preview uses the library's 5 mm QFN body with a 3.35 mm underside model. Use the actual footprints and verify the delivered terminal envelope and package drawings. The 3D models are for fit review.

## Before motion

Use the [commissioning guide and matching firmware](../../firmware/motion.md). The inputs share ground and use series P-channel MOSFETs for polarity protection. They do not provide fusing or protection against swapping 5 V and 12 V. Keep J1 isolated and the servo unplugged until power, reset, UART and input checks pass. Verify the logic remains up while motor power is removed. Check the servo rail under load separately. Measure driver enable and current during startup, reset and shutdown before fitting belts. The software can energise motors before homing. Feed hold is a motion request and cannot isolate power.

The [layout script](layout.py) explicitly routes local power, shunts and phase pairs. The [signal router](signals.py) requires a C++17 compiler. Keep the [project libraries](Motion.pretty/) with the schematic and layout. The [firmware tests](../../tests/test_motion_profile.py) compare actual PCB pin assignments with the controller profile.
