# Low-voltage pilot and restart test

[KiCad implementation and connector map](../../docs/pilot/) · [Layers](../../docs/pilot/layers.png) · [Assembly drawing](../../docs/pilot/drawing.pdf)

This optional **external bench circuit** goes between the fused 12 V inlet and all three machine feeds. It needs its own insulated, supported assembly and load qualification. No controller PCB is altered. The [net table](pilot.csv) is a connection schedule for evaluation, not fabrication data. [Parts, distribution and limits](README.md) · [Calculations](power.py)

![Switched distribution and voltage checks](rails.svg)

## What to expect

| Event | Required response |
|---|---|
| Apply power with ARM released or held | Outputs remain off. Wait for reset timing and release ARM. |
| Fresh press of ARM | K1 energises and starts charging via RP. If all four monitored nodes pass when the startup delay expires, Q2 bypasses RP. |
| Low branch or common bus after startup | Remove the bypass, reset the latch and release K1. Recovering the voltage must not re-arm. |
| STOP, broken STOP wire or qualifying input loss | STOP breaks the coil feed directly. The supervisor resets stored enable. Keep it off after restoration, even with ARM held. |
| J14 contact closes | This reports voltage on B5. It cannot prove a closed relay, healthy windings, safe position, servo shutdown or adequate motor voltage. |

These are requirements to test. A single relay can weld and a transistor can fail short. The design does not detect every failure. Pull power at the external source before intervention. Neither the fascia PAUSE nor the USB host substitutes for a cutoff. Do not enable a machine until the restoring-power and actuator tests below pass.

## Connections and values

Use [pilot.csv](pilot.csv) one net per row, pin numbers as viewed from above the DIP packages. A and B identify the two ends of a resistor, A and K mean anode and cathode for diodes. Coil and switch suffixes are functional labels. Check actual bottom-view drawings and meter contact states. Keep pilot wiring short, away from the drive wiring. Use rated copper point-to-point connections for the power path. Do not carry the load on solderless contacts or a narrow perfboard strip.

- **P0 and STOP.** U1 is a [TL7712ACP](https://www.ti.com/lit/ds/symlink/tl7702a.pdf#page=3), supplied directly after F0. Its 12 V sense input watches P0 through normally closed red STOP. D1 (1N5819) supplies the coil from the same contact and isolates the sense node from coil flyback. D2 (1N4007) is local across K1, band to coil positive. Check actual coil release including the diode. U1.6 is the sourcing, active-high reset with R7 pulling down. U1.5 is unused. The nominal falling threshold is 10.8 V, range 10.6–11.0 V at the cited conditions. Verify the actual trip and restart delay. TI gives a typical delay of 13,000 × CT in seconds with CT in farads, about 130 ms at 10 µF. Do not assume short dips always register.
- **Arm.** A normally open black pushbutton discharges C7 via R15. [CD40106BE](https://www.ti.com/lit/ds/symlink/cd40106b.pdf#page=3) U3.1→2 makes a rising edge. The [CD4013BE](https://www.ti.com/lit/ds/symlink/cd4013b.pdf#page=3) U2 samples a permanent high on that edge, with asynchronous reset dominant when set is low. U2.2, .12 and .13 remain open. Q1 switches the coil return. Keep ARM physically separate from the power and servo leads. Verify no pickup, chatter or EMI clocking from an open or shorted harness.
- **Switch.** K1 is [G5LE-14 DC12](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5le.pdf#page=3), common to normally open only. Insulate the NC pin. Its 360 Ω nominal coil draws about 33 mA at 12 V. The 8 A, 30 V DC resistive contact figure is a comparison point. A capacitive load requires measured contact-current and life checks. Check the [1212C6 NC and 1213C2 NO](https://uk.farnell.com/c/switches-relays/switches/standard-pushbutton-switches?brand=apem&product-range=1200-series) pushbuttons with a meter before fitting. Verify the small signal currents actually wet their contacts over life.
- **Sensing.** Feed a [TL431B](https://www.ti.com/lit/ds/symlink/tl431.pdf) with R4 and join REF to cathode for 2.495 V. Use the B accuracy grade and verify the package pinout. The [LM339N/NOPB](https://www.ti.com/lit/ds/symlink/lm339-n.pdf#page=3) uses four open collectors on GOOD. Keep the sense dividers at the pilot, protect all thin sense runs with the upper resistor at the source tap or a suitable fused harness, and keep them clear of phase wiring. Use a dedicated insulated sense tap on each positive near the board end. Include ground drop between that location and the pilot in the qualification. An open sense line must pull its input low.
- **Delay and trip.** R17/C8 delay the transition of U3.4 from high to low. D4/R18 discharge C8 after reset. D5/D6 maintain the U3.5 input high while blanking or healthy. If both are low, U3.6 asserts RESET through D3. The second path uses U3.8 and GOOD via D7/D8. Only both high enable U3.12 through the last two inverters. Any monitored failure disables the bypass. Scope minimum pulse widths and races at the end of blanking. The startup interval deliberately masks downstream undervoltage. It cannot stop startup twitch or prove that downstream firmware has reset.
- **Bypass.** Q2 is an [IRF4905PBF](https://uk.farnell.com/infineon/irf4905pbf/mosfet-p-ch-55v-74a-to-220ab/dp/8648190), P-channel, source at K1 NO, drain at BUS across RP. Insulate its live metal tab. Its gate has R24 and C9 to **source**. Q3 pulls the gate down through R5 only after the delay and voltage checks. R5/R24 set about −10.9 V gate to source at 12 V. The gate RC of about 0.91 ms is not an output ramp guarantee. Verify actual handover current, gate stress, safe operating area, dissipation and reset discharge. The gate returns toward source with a nominal 10 ms time constant after disable.
- **Indication.** K2 is [SIL05-1A72-71L](https://uk.farnell.com/standexmeder/sil05-1a72-71l/relay-reed-spst-no-200v-1a-tht/dp/1079456) with a 500 Ω coil on the fused B5 output. DK is a 1N4148 flyback diode. Keep the reed away from magnets, K1 and the motors. Identify the coil by resistance and verify a separate isolated NO pair. Only the contact reaches B.J14 pins 1 and 2. Verify closure at actual 3.3 V pull-up current. This simple status proxy is unsuitable as independent evidence of every part of the stop chain. The Pico must invalidate its queue and inhibit the drives whenever the contact opens.
- **Motion only.** Omit Buck B, F3, K2, DK and the B harness. Omit R22 and R13. Connect U4.9 to the divided A sense at U4.7 to check that feed on both channels. Never make this substitution on a populated assisted machine.

| Pilot references | Values |
|---|---|
| C1–4 | 100 nF at each DIP supply pair, rated ≥25 V |
| C5, C6 | 10 µF low leakage timing and 100 nF REF bypass |
| C7, C8, C9 | 100 nF, 2.2 µF and 1 µF. Use nonpolar ≥25 V with verified effective capacitance |
| R1, R2, R3, R4, R5 | 47 kΩ, 47 kΩ, 4.7 kΩ, 3.3 kΩ, 1 kΩ |
| R6, R7, R8, R9, R10 | 4.7 kΩ, 10 kΩ, 100 kΩ, 47 kΩ, 100 kΩ |
| R11–14 | 10 kΩ lower divider legs |
| R15, R16, R17, R18, R19 | 1 kΩ, 1 kΩ, 100 kΩ, 1 kΩ, 1 kΩ |
| R20, R21, R22, R23, R24 | 24 kΩ, 8.66 kΩ, 8.66 kΩ, 28.7 kΩ, 10 kΩ. All R1–24 1% ¼ W |
| RP | ARCOL HS50 3R3 J, 3.3 Ω ±5%, 50 W chassis resistor. Follow the [manufacturer's thermal mounting guidance](https://www.mouser.com/datasheet/2/303/HS_Datasheet3-779273.pdf#page=2) |
| D3–8 | 1N4148 signal diodes |
| Q1, Q3 | [2N7000](https://uk.farnell.com/onsemi/2n7000/mosfet-n-channel-200ma-60v-to/dp/9845178) N-channel, sources grounded |
| DX, CA | Motor blocking diode and 4,700 µF at A.J2 as in [distribution](README.md) |

### Operating screens

| Monitor | Nominal trip V | Screening range V |
|---|---:|---:|
| X12 after F1 and DX | 8.48 | 8.29–8.68 |
| A5 and B5, each after output fuse | 4.66 | 4.57–4.74 |
| BUS downstream of RP | 9.66 | 9.43–9.89 |

These screens vary the reference by ±0.5%, include an assumed ±10 mV comparator input error and oppose 1% resistor extremes. They exclude wiring shifts and temperature drift. A healthy 5 V monitor does not establish 4.8 V at the end of the moving pen cable. Use the scope gates separately.

### Cold start and stored energy

1. **Before bypass**, the 3.3 Ω resistor limits a 12.36 V step into a discharged bus to about 3.94 A at −5% tolerance, plus control current. A simple RC estimate with 240 µF driver bulk and two assumed 470 µF module inputs gives 11 ms to 95%, 0.090 J resistor energy and 0.029 A²s. Doubling total input capacitance doubles the last three quantities. A direct step through only 120 mΩ would demand a theoretical 103 A before source limits. This is why the relay does not feed the capacitors directly. At a sustained short RP could see about 49 W while F0 stays intact. The ARCOL reference heat sink is 535 cm² by 1 mm thick. The free-air rating is only 14 W. Mount to an appropriate noncombustible heat spreader and guard it. Reject any assembly that can remain in precharge. Keep the box external to the printed machine.
2. **During startup**, the load is more than input capacitance. The output reservoirs charge through active converters. At +20%, CA and C8 reach 6,204 µF. At 5.2 V that is 32.3 mC and 0.084 J. A 2, 10, 20 or 50 ms linear ramp demands **16.13, 3.23, 1.61 or 0.65 A** respectively just to charge them. Add logic and any actuator current. Direct connection to a charged converter through an assumed 86 mΩ would imply about 60 A before limits. Never hot-plug this bank. Start disconnected from the motion hardware, using equivalent test loads. Require a stable ramp, no hiccup or reset cycling, and acceptable fuse and connector current. At 2 A available and 0.55 A electronics, the capacitor alone requires about 22.3 ms. If the module fails, select a verified slew-controlled or current-limited converter and rerun the tests.
3. **At handover**, a 100 kΩ / 2.2 µF RC crossing 50% is about 152 ms. Exploring 30–80% Schmitt crossing and component tolerances gives 62–429 ms. Measure the actual delay. With 3.465 Ω worst resistance, 0.15 A prior load leaves a 0.52 V differential. A sudden bypass with an assumed 120 mΩ loop then demands about 4.48 A including load. At 0.25 A the estimate rises to 7.47 A even though BUS can pass. That result fails a simple 5 A screen. Measure the actual resistance, current, saturation, ramp and rail response. Do not infer a current limit from the comparator. Keep both drives idle at startup. Rework the slew control if necessary.
4. **After cutoff**, verify that all capacitors discharge and the mechanisms stop. Monitor motor regeneration, back-power through signal wires and the hold time of the reed contact. Power can remain on the board after the stop button moves. Measure residual voltage before handling.

## Verification before coupling

Run the [offline tests](test_power.py) and continuity-check every assembly independently. The ideal latch test checks decisions, including a held ARM, with faults already qualified. It cannot prove the analogue implementation. On a current-limited low bench, scope P0, U1.6, U2.1, K1 NO, BUS, GOOD and the local outputs against the trigger. Start with loads in place of boards. Keep actuators disconnected through all timing and fault tests.

- With power applied require the reset pulse, no unsolicited output and correct opening of STOP. Try ARM already held, no button, repeated presses, interrupted power during charging and a broken STOP lead.
- Measure startup and turn-off at the coldest and hottest intended conditions. Repeat with added capacitance. Verify 12 V motor slew below 1 V/µs. Check actual Q2 handover and the converter ramp independently. Scope the output rail extrema and the displacement of controller grounds.
- Sweep the supply down and up, then apply controlled dips from microseconds through seconds and open each sense wire separately. Exercise each fuse-open case with power removed before changing fuses. Abort on any reset or motor interruption that can later resume unaided. Require no reclosure with ARM held or after stop release. Measure the shortest reliably detected outage and reject gaps between controller reset and hardware trip.
- Keep USB powered through a trip and repeat with USB removed. Release ARM, inspect the sheet and controls, discard outstanding commands, then require a fresh press, controller checks and re-homing. Check margins on the actual hardware before authorising further work.
