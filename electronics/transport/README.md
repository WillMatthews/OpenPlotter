# OpenPlotter auxiliary transport board · Rev A2

[Pico WH sensor diagnostic and USB viewer](../../firmware/diagnostic/)

[3D STEP](transport.step) · [KiCad project](transport.kicad_pro) · [Schematic](schematic.pdf) · [Assembly drawing](drawing.pdf) · [Copper layers](layers.png) · [Gerbers and drills](fab/gerbers.zip) · [Assembly BOM](fab/bom.csv) · [Placements](fab/placements.csv)

![Transport controller seen from the component side, with Pico WH fitted](preview.png)

**Unbuilt engineering prototype.** This board handles the feeder, exit drive and receiver. The main motion controller still owns the grit shaft, carriage and pen. The [transport software](../../docs/transport-control.md) runs offline. The [mounting trial](fit.md) checks geometry only. Hardware firmware, physical fit, electrical load tests and manufacturing review remain outstanding. Keep the drives disconnected during inspection.

**A2 changes.** U1 now has two additional input pull-ups. R32–35 have twice the original power rating at the same resistance. Connector locations, pin numbers, supply requirements, mounting holes and software assignments are unchanged. Use matching A2 fabrication, placement and BOM files together.

## Mechanical fit and assembly

- The four-layer board measures **116 × 85 × 1.6 mm**. M3 clearance holes are Ø3.4 mm, centred 5 mm from each edge on a 106 × 75 mm rectangle. With USB facing you, the terminal is at the back right. USB centre is 60 mm from the left. Allow room for the plug, the left-facing Qwiic cable and all four standoffs. Check actual board access before drilling the case.
- The 104 factory placements include **two sockets**. Add a [Raspberry Pi Pico WH](https://www.raspberrypi.com/products/raspberry-pi-pico/) with factory headers after inspecting the assembly. No soldering of the module is intended. The render includes this field part. J1 pin 1 receives module pin 1 beside USB. J2 pin 1 receives module pin 21 at the antenna end. Leave the central 14.8 × 17 mm copper keepout clear of wiring, hardware and metal. Prefer wired USB under a metal deck. Allow at least 19 mm above the PCB for the module and initially reserve 36 mm above the board for harness bends. Verify underside lead clearance to the base.
- Request top-side mixed SMT and through-hole assembly, including J1–J4 and J6–J34. J5 is SMT. Check stock, insertion capability, lead trimming, cost and [placement conventions](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly) before ordering. A catalogue code does not reserve a part. J3 uses a 5.00 mm terminal with 1.4 mm drilled holes. Its 3D model is a Phoenix envelope proxy. U2/U3 use the common HTSSOP body model with the application-specific exposed-pad mask in copper. Verify the selected manufacturers' drawings and hole tolerances.
- In the assembler preview verify J3 wire entry at the back edge, J5 opening to the left, J4 pin 1 on the left, U1/U4 pin 1 at upper left and U2/U3 pin 1 at lower right. Q1 pin 1 is lower left. D1 cathode is on the right. C1 positive is toward the front, C2 positive to the right and C18/C19 positive to the left. Check the actual assembly preview against the drawing, especially if any part number changes.

## Cable map

All pin numbers refer to PCB pads viewed from the component side. Use the pin 1 mark and continuity checks. Keying does not prevent two identical plugs being swapped. Label both ends, particularly **J4 logic, J14/J15 switches, J23–25 emitters and J26–29 motors**. These all use the same two-way JST XH shell.

| Connector | Connection in pin order |
|---|---|
| J3 | 1 regulated +5.1 V actuator input, 2 ground. External switched and fused feed. |
| J4 | 1 ground, 2 regulated +5.1 V logic input. Optional when powered over USB. |
| J5 | JST SH 1.00 mm four-way to the shaft sensor multiplexer. 1 ground, 2 3.3 V, 3 SDA, 4 SCL. |
| J6 | 1 ground, 2 3.3 V, 3 conditioned thickness signal. R3 and C6 provide a 1 kΩ / 10 nF filter. A bare phototransistor needs external conditioning. |
| J7 | Pocket seat adapter only. 1 ground, 2 3.3 V, 3 data to GP10, 4 clock from GP11 via 1 kΩ. A pulse-only adapter can leave pin 4 open. |
| J8, J9 | Relay lift, exit lift. 1 ground, 2 up, 3 down. |
| J10 | Pocket mode uses 1 ground, 2 pocket fitted, 3 stack clear. Wing mode uses 1 ground, 2 left open, 3 left closed. |
| J11 | Pocket uses 1 ground, 2 left cam locked, 3 right cam locked. Wing variant only uses 2 and 3 for right open and closed. See [position contacts](../limits/). |
| J12, J13 | Left and right grit arms. 1 ground, 2 up, 3 down. |
| J14, J15 | External stop-chain healthy indication, picker index. 1 ground, 2 contact. J14 reports status only. |
| J16–J22 | Stock, left registration, right registration, exit, drop, pad and relay presence respectively. 1 ground, 2 3.3 V, 3 open-drain signal. |
| J23–J25 | Three separate 3.3 V transmitter supplies for stock, drop and thickness. 1 ground, 2 3.3 V. Use current-limited emitter assemblies. |
| J26–J29 | Picker, separator, relay and exit motors respectively. 1 OUT1, 2 OUT2. Identify polarity unloaded. |
| J30–J34 | 2.54 mm servo headers. Relay lift, exit lift, left wing, right wing and grip cam. 1 ground toward the back edge, 2 protected actuator rail, 3 buffered PWM toward the front. |

All harness connectors other than J1–J3, J5 and the servo headers are vertical 2.50 mm JST XH. **Pocket configuration uses J7 with J32 and J33 unplugged.** Wing configuration uses J32 and J33 with J7 unplugged. GP10 and GP11 are shared. The servo buffer can reproduce seat data on unused headers, so connector selection matters. A raw scale adapter requires a real measurement and freshness check before generating a seating indication. See the [independent drop and seat requirements](../../docs/transport-control.md#hanging-pocket).

## Electrical boundaries

**Keep 5 V off every sensor and GPIO.** J8–J22 use 10 kΩ pull-ups to 3.3 V. Close a dry contact to ground or sink the signal with a compatible open-drain output. Normalise the resulting low state to the controller's active boolean. The fault outputs on GP14 and GP15 are different, with high meaning healthy. Do not infer cable continuity from an idle high level. Check the response to unplugged sensors before a trial.

- The [Pico W datasheet](https://datasheets.raspberrypi.com/picow/pico-w-datasheet.pdf#page=10) recommends less than 300 mA of external 3.3 V load. Eight provisional 14 mA emitters take 112 mA. Four [shaft sensors](../../docs/feedback.md) add about 26 mA typical at the chip level. Budget the receivers, expander, multiplexer, adapter, pull-ups and other board losses before relying on the remaining margin. Check rail sag with USB and with J4. D1 feeds VSYS from J4. VBUS has no connection to this carrier.
- The [TCA9535](https://www.ti.com/lit/ds/symlink/tca9535.pdf) is strapped to 0x20. Keep all ports as inputs. Poll both bytes and reject missing or stale data. Mask the two spare bits in software. R50 and R51 pull P1.6 and P1.7 individually to 3.3 V through 10 kΩ per [TI’s unused input guidance](https://www.ti.com/lit/ds/symlink/tca9535.pdf#page=4). Only the interrupt output is open. The board uses GP20/21 and a single pair of 2.2 kΩ pull-ups on the upstream bus. Account for all parallel pull-ups. Check rise time and transaction deadlines with the complete harness. Shaft pulse inputs GP1/3/5/7 have no dedicated connectors on this version. Use the [magnetic feedback](../../docs/feedback.md) option.
- GP13 defaults low via R39. A high level enables both motor bridges and pulls both servo output enables low through Q2. U4 is a [TTL-compatible 74AHCT541](https://jlcpcb.com/partdetail/57728162-74AHCT541PW/C54411090) on the actuator rail. The listed MDD part specifies 4.5–5.5 V. Its partial-power behaviour remains unverified. R45–49 provide 1 kΩ on the **outputs**. The Pico drives the inputs directly. Keep PWM pins low with J3 off, including during USB diagnostic sessions. Before attaching loads, verify logic levels, the actual part’s input limits and rail currents in both supply orders. Instrument an actuator power interruption during PWM. Reject any backfeed, spurious pulse or unintended restart. A disabled buffer can leave the servo inputs floating. **Provide an independent hardware power cutoff.** Never rely on GP13, J14 or the interpreter as the sole stop.
- The two [DRV8833 PWP bridges](https://www.ti.com/lit/ds/symlink/drv8833.pdf) each run two brushed motors, with IN2 grounded for forward/coast operation. R32–35 are 0.20 Ω, giving a nominal 1 A chopping threshold from 0.20 V. At the proposed gearmotor's 0.70 A stall proxy each dissipates 98 mW. The [160–240 mV trip range](https://www.ti.com/lit/ds/symlink/drv8833.pdf#page=7) with ±1% resistance gives approximately 0.79–1.21 A. Holding the upper threshold across 0.198 Ω would dissipate 0.240² / 0.198 ≈ 291 mW, above the previous 250 mW rating. Use the [500 mW Yageo RL1206FR-7W0R2L](https://www.digikey.com/en/products/detail/yageo/RL1206FR-7W0R2L/5925114) in the same 1206 footprint ([C136988](https://jlcpcb.com/partdetail/C136988)). This steady threshold estimate excludes blanking overshoot and thermal derating. Measure peak and RMS current, temperature and fault response with the intended motors. Use the exposed-pad PWP package, with stencil and solder coverage inspected. The unsuffixed PW has different thermal behaviour.
- Each bridge has two nominal 10 µF VM ceramics, a 10 nF VCP-to-VM capacitor, a 2.2 µF VINT bypass and a local 470 µF reservoir. Check effective ceramic capacitance under bias. A solid inner ground plane, a separate split 3.3 V / actuator plane, short top-layer motor paths at least 0.40 mm wide and six ground vias alongside each exposed pad keep high current local. Route motor pairs together, away from the thickness cable and I²C. Verify actual noise at the ADC and encoder inputs.
- J3 feeds the drain of the [AO4407A](https://www.aosmd.com/sites/default/files/res/datasheets/AO4407A.pdf) reverse-polarity stage. The gate is grounded. This circuit provides no regulated current limit, controlled inrush, overvoltage clamp or galvanic isolation. Check transients and heating with the intended harness and converter. The actuator supply and logic share ground. For a separately powered high-torque grip actuator, omit J34 pin 2 and use a common signal reference. Never tie two regulator outputs together.

### Why 5.1 V still needs a load test

Using the [auxiliary study](../../docs/aux-power.md) start assumptions on the separate actuator rail, a pocket relay start draws 0.20 + 0.70 + 0.75 + 2 × 0.025 = **1.70 A** with an independently powered grip cam. The load step is 1.425 A. Four nominal 470 µF capacitors give 1,880 µF before tolerances. At an assumed 0.20 ms converter delay, 30 mΩ aggregate ESR and 70 mΩ common path through the wiring, Q1, board and return, the estimated minimum is

```text
5.10 - 1.70 × 0.070 - 1.425 × (0.030 + 0.00020 / 0.00188) = 4.787 V
```

This misses the [servo's 4.8 V lower limit](https://thepihut.com/products/m5stack-sg90-servo). A 50 mΩ path would give about 4.82 V under those same assumptions. Component tolerance, shared cam power and any supply error can consume that margin. Treat these as screening values. Verify the actual response and minimum at the most distant servo with substitute loads before fitting motors. Require margin under simultaneous starts, check the stop circuit and measure cold inrush and hot temperatures. Revisit the regulator response, wiring or bulk storage if the test fails. Do not qualify unattended use from these calculations.

## Check or regenerate

Open the [project](transport.kicad_pro) in KiCad 9. The symbol and footprint tables travel with it. Run from this directory with the Python installation that provides KiCad 9's `pcbnew` bindings. The independent checker compares actual pads to the firmware, motor paths, planes, servo order and assembly rotations. Install the standard KiCad 3D package and set `KICAD9_3DMODEL_DIR` to its `3dmodels` directory for the asset check.

```sh
/usr/bin/python3 ../tools/publish.py --check transport
/usr/bin/python3 verify.py -v
```

For changes to the generated design, work in a copy. [Parts and placement](design.py), [schematic](schematic.py), [copper](copper.py), [legend](markings.py) and the [signal router](route.cpp) are the generator inputs. The commands below overwrite native files and release assets, including any GUI edits. Generation uses Debian's KiCad 9 libraries under `/usr/share/kicad` and a C++17 compiler. KiCad may assign different UUIDs while retaining identical connections. A routing failure must stop publication.

```sh
/usr/bin/python3 layout.py
/usr/bin/python3 ../tools/publish.py transport
kicad-cli pcb export step --force --subst-models --drill-origin -o transport.step transport.kicad_pcb
/usr/bin/python3 verify.py -v
```

The local [footprints](Transport.pretty) derive from the [KiCad footprint libraries](https://gitlab.com/kicad/libraries/kicad-footprints) under [CC BY-SA 4.0 with the KiCad library exception](https://www.kicad.org/libraries/license/). The modifications adapt the mounting-hole, terminal and header drills and footprint identifiers. The component models are references to the installed library. The project embeds no supplier STEP files.
