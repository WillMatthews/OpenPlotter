# A1 motion board · driver setpoint and bench limits

![Motion board component side](preview.png)

**Start both axes at 0.516 A RMS per phase, 12 V and 16 microsteps.** The divider sets a fixed reference. A1 uses SpreadCycle because the default quiet-mode auto-tuning threshold can exceed the available current. Verify the actual currents, noise and stop behaviour before fitting belts. These are calculations for an untested board.

[Current and heat calculator](current.py) · [TMC2209 datasheet, rev 1.09](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf) · [Motor choices](../../docs/drivetrain.md) · [Separate cabinet thermal study](../../docs/thermal.md)

## Why SpreadCycle

The [configuration table](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf#page=14) selects 16 microsteps with both MS inputs high. Pulling **SPREAD high** on pin 7 selects SpreadCycle. Expect audible switching and check pen vibration. Ground CLK and STDBY. PDN_UART low enables automatic current reduction between moves. With untouched OTP, IRUN = 31 and IHOLD = 16 give 17/32 holding current, roughly **0.274 A RMS equivalent**. Check that reduced torque still holds paper and the carriage. Standstill reduction is delayed and the motor remains energised. A high ENN disables both bridges. Check R3 pulls ENN high through an ESP32 reset and that the outputs remain off on every power sequence, including loss of the 3.3 V rail.

StealthChop2's [first automatic tuning step](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf#page=42) needs a stationary, energised motor for over 130 ms and sufficient run current. With OTP defaults TBL = 10 binary (32 clocks) and PWM_FREQ = 01 binary (2/683 clocks⁻¹), the estimated **minimum** tuning current is 32 × 2/683 × motor voltage / phase resistance. See datasheet pp. 26–27, 33 and 38–42.

| Scenario for the [17HS15-1504S-X1](https://files.omc-stepperonline.com/17HS15-1504S-X1_Full_Datasheet.pdf) | Minimum for tuning |
|---|---:|
| 12.0 V, 2.30 Ω | 0.489 A |
| 12.6 V, 2.07 Ω at the −10% winding tolerance | 0.570 A |

At the higher threshold the nominal setting falls short. A longer dwell alone cannot resolve this. If quieter operation is explored later, qualify cold starts across actual supplies, motor lots and temperatures, with current traces during tuning. Raising the current requires another thermal assessment.

## Current and heat

From the [external sense equations](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf#page=53), RMS current is the smaller of VREF/2.5 and unity, multiplied by 0.325 V / ((0.300 + 0.020) Ω × √2). Use each driver's own 5VOUT, 10 kΩ on top and 5.6 kΩ to ground. Include the typical 240 kΩ input path to roughly 73% of half 5VOUT. At 5 V this gives 1.795 V, a 0.354 ms time constant with 100 nF, and 0.729 A peak. The datasheet recommends 2–2.4 V for best precision. This lower setting trades some analogue margin for available components.

Run `python3 electronics/motion/current.py` from the repository root to execute the numerical checks and emit JSON. Each interval uses simultaneous parameter endpoints. Treat the intervals as sensitivity checks.

| Per axis | Run RMS | One shunt at phase peak | Both motor coils at 25 °C |
|---|---:|---:|---:|
| Nominal | 0.516 A | 0.160 W | 1.22 W |
| Room sweep | 0.484–0.554 A | 0.142–0.182 W | 1.08–1.41 W |
| Stress sweep | 0.424–0.630 A | 0.114–0.225 W | 0.83–1.83 W |

- Room sweep uses ±1% shunt and divider tolerances, 190–300 kΩ reference loading and 4.8–5.25 V 5VOUT. That regulator range is specified unloaded at 24 V and 25 °C. A fixed 2.5 V denominator keeps sensitivity to regulator shifts even if the internal scale partly tracks them.
- Stress sweep adds 75 K drift at 600 ppm/K for shunts and 100 ppm/K for divider resistors, expands 5VOUT to 4.65–5.40 V and adds an assumed ±5% gain error. The [specified ±2% analogue current test](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf#page=78) is at 2 V. Switching ripple, winding heating and layout error require measurements. The coil column always uses 2.30 Ω for comparison.
- A disconnected lower divider arm permits full scale, approximately 0.718 A RMS. An enable fault or loss of hold reduction can sustain the higher heating. The [Yageo RL family specification](https://datasheet.octopart.com/RL1206FR-7W0R1L-Yageo-datasheet-60483056.pdf#page=6) rates the double-power 1206 at 0.5 W at 70 °C, falling to zero at 125 °C. Linear derating leaves 0.227 W at 100 °C, barely above the stress peak. The high-power overload qualification on p. 7 is five times rated power for five seconds at room temperature. It supplies no repetitive chopper pulse rating. Do not use overload allowance for normal duty. Confirm current waveforms and temperature on the installed land pattern.
- The [loss approximation](../../sim/thermal.py) uses 0.14 W fixed plus 1.26 × RMS² W at 70 °C, adjusting the latter by 0.5% per K relative to 25 °C. At 45 °C local air and an assumed 60 K/W, the steady estimate per driver is 0.48 W / 74 °C running and 0.23 W / 59 °C holding. At 60 °C local air, 90 K/W and the stress high current, it reaches **128 °C**, above a 125 °C design ceiling. Reject that condition. The [published 30 K/W](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf#page=80) uses a particular four-layer 70 × 133 mm test board. The cabinet study models modules, so neither number qualifies these integrated drivers.

## Purchasing checks

JLCPCB's public part pages reported the following presale counts when checked. This field is a sourcing lead. Recheck usable assembly stock, lot minima, substitutions, rotation and pricing at review time. Counts exclude any attrition allowances. Nothing was ordered.

| Per board | Manufacturer part | Catalogue and count |
|---:|---|---|
| 2 | TMC2209-LA-T | [C2150710](https://jlcpcb.com/partdetail/2242757-TMC2209_LAT/C2150710) · 18,396 |
| 4 | Yageo RL1206FR-7W0R3L, 300 mΩ, 0.5 W | [C723651](https://jlcpcb.com/partdetail/C723651) · 5,614 |
| 2 divider uppers | UNI-ROYAL 0603WAF1002T5E, 10 kΩ | [C25804](https://jlcpcb.com/partdetail/C25804) · 35,323,195 |
| 2 divider lowers | UNI-ROYAL 0603WAF5601T5E, 5.6 kΩ | [C23189](https://jlcpcb.com/partdetail/C23189) · 549,893 |
| 2 | Samsung CL10B223KB8NNNC, 22 nF 50 V X7R | [C21122](https://jlcpcb.com/partdetail/C21122) · 661,548 |
| 2 | Samsung CL21B225KOFNNNE, 2.2 µF 16 V X7R | [C28234](https://jlcpcb.com/partdetail/C28234) · 82,776 |
| 2 | Panasonic EEHZA1V101P, 100 µF 35 V, Ø8 × 10.2 mm | [C454289](https://jlcpcb.com/partdetail/PANASONIC-EEHZA1V101P/C454289) · 2,876 |
| 1 | Shandong Jingdao SMBJ13A, unidirectional | [C353394](https://jlcpcb.com/partdetail/329143-SMBJ13A/C353394) · 8,664 |

An earlier 390 mΩ shunt choice [C556601](https://jlcpcb.com/partdetail/C556601) showed three pieces, fewer than the four needed. [C1881636](https://jlcpcb.com/partdetail/C1881636) and [C499725](https://jlcpcb.com/partdetail/C499725) showed zero. Keep shunt and divider values paired as specified above.

## Power and layout review

1. **Local loops.** Follow the [standard circuit](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf#page=11). Fit 22 nF across CPO and CPI, 100 nF from VCP to VS, a ceramic next to each VS pin and another at VCC_IO. Pin 8 is a local regulator output. Keep the two outputs separate from each other and the external 5.1 V logic feed. Place 2.2–4.7 µF directly between pin 8 and driver ground, checking ceramic DC bias at 5 V. Scope 5VOUT for oscillation. Supply pin 15 from the 3.3 V LDO.
2. **Ground.** Solder the exposed pad to solid copper and keep the paste apertures clear of open via holes. Use multiple short thermal paths to an uninterrupted ground plane. Inspect wetting and voiding. Run BRA and BRB separately and symmetrically to the nearest shunts, each with its own ground vias and no shared narrow return. [Section 21](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf#page=81) notes sensitivity down to 0.5 mV. At phase peak even 1 mΩ introduces 0.73 mV. Compare pad 1 against the assembly view, especially the driver catalogue's bottom-left origin, the bulk positive pad and TVS cathode.
3. **Transients.** Keep a bulk capacitor close to each driver on the driver side of any disconnect. The ±20% pair may total only 160 µF. Check ripple current at the actual switching frequency, since the 27 mΩ and 2.3 A catalogue values are at 100 kHz. Provide room for additional capacitance if necessary. For two 4.4 mH windings per motor at +20% inductance and 0.630 A RMS, returning both motors' magnetic energy into 160 µF from 12.6 V predicts 14.53 V. Add both 54 g·cm² rotors at 300 rpm as an illustrative stop and this rises to 16.67 V. The calculation assumes complete recovery and omits carriage, roller, wiring, damping and clamp effects.
4. **Verify protection.** Fit the TVS cathode to protected motor positive and anode to ground with short, broad paths. At a 13 V standoff the adaptor must remain below that level continuously. The quoted 21.5 V clamp at 28 A applies to a 10/1000 µs surge. It cannot absorb sustained braking or replace upstream fusing. Measure VS directly at **both** drivers on startup, forced stop, backdrive and shutdown. Require slopes below 1 V/µs per the datasheet and margin below the 29 V operating limit, including wiring overshoot. Check every other part on the rail against the measured peaks. Avoid live motor connection changes.
5. **Bench gate.** Start on a current-limited supply with unloaded shafts. Check 3.3 V, both 5VOUT nodes and VREF before enabling. Record isolated phase-current traces over a slow electrical cycle, at a held peak, after hold reduction and under reversals. Supply current cannot establish phase RMS. Check shunt and driver temperatures on a two-hour supervised batch and repeat with the covers fitted at the warmest intended ambient. Stop on abnormal heating or lost motion, and keep the machine supervised until thermal and stop tests pass.
