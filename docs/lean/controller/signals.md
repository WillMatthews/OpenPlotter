# Lean A1 input and connector checks

## X home on J5

Fit **R1 = 4.7 kΩ**, **R2 = 330 Ω**, **C5 = 100 nF**. The ESP32 input is GPIO34. A normally closed dry contact grounds J5 pin 2 through pin 1 in the normal travel zone. An open contact signals home. R1 pulls up the processor side of R2. C5 filters that same node to ground. The nominal closed voltage is 3.3 × 330 / (4700 + 330) = 0.217 V, with 0.66 mA contact current. Select a switch specified for dry circuits at that current. Use a short twisted signal/ground pair away from the motor and servo loops.

[Espressif's ESP32 DC specifications](https://documentation.espressif.com/esp32_datasheet_en.pdf) guarantee low below 0.25 VDD and high above 0.75 VDD. The region between them can read either way. Run `python3 switch.py` to reproduce the 128 corners below for each resistor. The study assumes 3.0–3.6 V supply, 1% resistors, 70–120 nF effective capacitance, 0–50 Ω loop and contact resistance, ±5 µA additional node leakage and ±100 mV return offset. Those are stress assumptions, not measured loom properties.

| Series resistor | Minimum low margin | Minimum high margin | First possible exit from low after opening | Latest guaranteed high | Latest guaranteed low after closing |
|---|---:|---:|---:|---:|---:|
| 1 kΩ trial | 0.108 V | 0.726 V | 15 µs | 715 µs | 321 µs |
| **330 Ω fitted** | **0.428 V** | **0.726 V** | **56 µs** | **785 µs** | **79 µs** |

For a single clean opening from steady state the capacitor charges via R1. It discharges via R1 in parallel with R2 plus the loop on closure. At 600 mm/min the worst opening delay corresponds to 0.008 mm travel before sampling and deceleration. Repeated pulses, contact bounce and coupled current can still produce a false transition. A static calculation cannot bound stopping distance. Inspect GPIO34 relative to local ground while moving both axes, lifting the pen and operating the switch. Check for margin to both thresholds, false home events and repeatability from both a cold and hot drive. Any unexpected transition fails this test.

## Bench fault review

Use a continuity meter with all sources disconnected. Verify the location of every wire at both ends. **Do not intentionally inject supply faults, reverse plugs under power or disconnect running motors.** The table records predicted failures. Only operate the X switch with motor power isolated for the input checks.

| Condition | Consequence | Control |
|---|---|---|
| J5 wire breaks or plug falls out | Same high state as a home event. A stuck high may also prevent successful pull-off. | With power removed, check NC contact resistance and retention. With USB only, require both transitions in status before enabling motion. |
| J5 pair shorted, wrong contact or jumper accidentally fitted | A short holds X low and can allow a crash. A normally open contact reverses sense. | Verify closed, open and released states manually. Keep the J8 link tethered to its labelled location. Never rely on homing as a mechanical stop. |
| External voltage on J5 or J6 | R2 and R5 offer limited series resistance. At an accidental 5 V on J5, even a hypothetical clamp at 3.6 V would carry about 4.2 mA. GPIO damage or back-power is possible. | Use only dry contacts and the unpowered raw optical part. Cover unused pins. Exclude powered sensor modules, external 5 V logic and exposed public-facing cables. Add protection and requalify before using a long or hot-pluggable loom. |
| J6 reversed or offset | Emitter polarity can reverse, or a signal can be tied to ground. GPIO35 has no automatic stop function. | Verify raw diode polarity and transistor pinout. Omit J6 for manual registration if unused. |
| J7 servo reversed, offset or plugged onto another header | 5 V or ground can reach the wrong pin. R10 limits signal current only. Servo motion and component damage remain possible. | Key or shroud the external lead, mark signal end, fuse the branch and strain-relieve the mated plug. Never offset the housing by one pin. |
| J8 bridged or connected to the wrong lead | Both drivers can be awake. Pull-down R7 and firmware disable do not disconnect the supply. | Use a short captive shunt only. Remove it while unpowered for logic tests. Isolate DC independently. |
| J1 reversed, J2 miswired or buck fails high | D1 only blocks reversed J1 positive input. Both J2 returns are common. Swapping the positive wires or a high-side regulator fault can put VM on the 5 V rail. | Use distinct labelled ferrules and separate insulated leads. Verify regulator output before landing it. Verify again at J7 without the servo, then load test. Fusing cannot guarantee overvoltage protection. |
| J3/J4 exchanged, one phase open, wrong pair order | Wrong direction or wrong axis during homing, stalls or inductive transients. | Meter pairs, label X/Y at both ends, secure latches, verify one motor at a time off the belts. |
| USB interrupted with DC present | GPIO states and pen position can change while VM and 5 V remain live. | Check startup inhibition and shutdown using a restrained empty mechanism. Discard position after interruption and re-register. |

This prototype has exposed 2.54 mm headers and common ground. It has no dedicated input ESD suppressor, overvoltage disconnect or monitored redundant home channel. Keep all internal wiring inaccessible in service. Operate under supervision only.
