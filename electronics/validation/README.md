# Electrical checks before building

**Hold the production order.** All eleven KiCad projects clear electrical rules, layout rules and schematic parity. The simulations identify three risks that could spoil a plot even on a correctly assembled board.

| Where to measure | What the model found | First test |
|---|---|---|
| Moving pen, across the servo connector | 4.826 V held but **4.789 V** minimum with a 10 µs edge on the 5 V hand build | Replay a load step at the end of the real lead. Record the rising and falling current edges. |
| Transport J3 and Pilot J6.3 | A forced 350 mV dip can cross the **4.742 V** high trip estimate with just one roller | Capture the converter, tap, GOOD and RUN simultaneously with a dummy load. Keep the restart protection intact. |
| Pocket RX collector | The [lower light estimate](../paper/#test-the-optical-margin) of **1.21 µA** can miss a modelled **1.49 µA** clearing threshold | Measure through the actual sleeve and film. Repeat under room light with the thinnest page. |

[![Voltage traces at the moving pen, Transport J3 and the disconnected Motion motor supply](traces.svg)](traces.svg)

[Simulator results](results.json) · [Netlist reader](netlist.py) · [Simulation source](run.py) · [Regression tests](test_validation.py)

## Run from the repository root

Use Python 3, KiCad CLI 9 and ngspice. The reference run used KiCad 9.0.8 and ngspice 45.2. No vendor model libraries, hardware connection or network access are required.

```sh
python3 electronics/validation/run.py --rules
python3 -m unittest electronics.validation.test_validation
```

The first command runs ERC and DRC including parity, exports fresh XML netlists, checks selected pin and passive connections and runs 61 ngspice circuits. It fails on a rule violation, missing measurement or change to the saved numbers. Numerical output can differ between solver versions. Use `--decks /tmp/plotter-circuits` with a new directory to keep the individual circuits, reports and netlists. Run `ngspice -b /tmp/plotter-circuits/hand.cir` for one example. Use `--write` only to regenerate results for review. The second command checks the saved results against independent equations and expected sensitivities. A green regression run includes known failing electrical scenarios.

### What is covered

The models use selected passive networks from each design. They impose currents, voltage disturbances and switch states. The driver ICs, regulators, processors and complete cutoff circuit have no transistor-level model here. The DLC32 option is represented only by its external pen supply. Correct symbol-to-footprint mapping, component sourcing, real cable properties, firmware timing, partial power, backfeed, motor torque, optical contrast, heating and safe shutdown still require separate checks.

See the [board drawings](../), [manufacturing readback](../copper/), [thermal study](../heat/), [power plan](../power/), [optical layout](../paper/), [encoder wiring](../routes/) and [Pilot A1](../../docs/pilot/). These checks cover different failure modes. No order or release is implied.

To regenerate the figure, keep the decks as above, then run `python3 electronics/validation/traces.py /tmp/plotter-circuits`. This replays six decks, exports time series and samples them for display. Review the legend values against the results when changing inputs. The numerical extrema come from the full simulation.

## Pen supply

The [FS90 listing](https://www.pololu.com/product/2818/specs) quotes performance at 4.8 V and a 600 mA stall measurement at 6 V. The project uses **4.8–5.3 V** as its trial window and 0.8 A as a stress load. No measured servo waveform is available. A short excursion outside that window flags a measurement priority. It cannot establish a reset or position error.

| Supply and lead | Edge | Effective capacity at pen | Forced dip | Minimum | Maximum |
|---|---:|---:|---:|---:|---:|
| [Hand](../../docs/hand-order/power.md) 5 V, 218 mΩ | 10 µs | 1 µF | 0 | 4.789 V | 5.036 V |
| [Lean A1](../../docs/lean/controller/) 5 V, 218 mΩ | 10 µs | 1 µF | 0 | 4.775 V | 5.026 V |
| Hand 5 V, 218 mΩ | 1 µs | 47 µF | 50 mV | 4.776 V | 5.000 V |
| Hand 5 V, 160 mΩ | 1 µs | 47 µF | 50 mV | 4.822 V | 5.000 V |
| Hand adjustable trial 5.1 V, 218 mΩ | 1 µs | 47 µF | 50 mV | 4.876 V | 5.100 V |
| [Motion A3](../power/) 5.16 V, 160 mΩ | 1 µs | 1 µF | 0 | 4.593 V | 5.467 V |
| Motion A3 5.16 V, 160 mΩ | 1 µs | 47 µF | 0 | 4.925 V | 5.136 V |

**Cheapest next step** is to measure the lead loop and contact drop before buying another converter. A larger capacitor cannot recover the steady drop. Even the 160 mΩ hand trial has only 22 mV spare with the forced dip. The 5.1 V option requires a different, adjustable supply. Leave the fixed module as supplied. Trial any local reservoir with a dummy load first and check inrush, regulation, shutdown, physical retention and moving mass before changing the build. No BOM or assembly file has changed.

The pulse starts at 100 µs and holds for 1 ms. The moving loop includes both conductors. At 0.2, 0.5 and 1 µH the first row bottoms at 4.812, 4.789 and 4.729 V. The inductance, 50 mΩ local ESR and 1 or 47 µF effective capacitance are sensitivity inputs. The hand voltage is specified at the converter terminals. Lean adds 30 mΩ and C3. Motion adds 86 mΩ, C8, the proposed 4,700 µF reservoir and a simultaneous 275 to 550 mA logic step. The board reservoirs use 80% capacitance and 30 mΩ combined ESR. Imposed dips have 5 µs edges and a 200 µs hold. Compare with the [independent delayed-response calculation](../power/#margins-to-measure) when qualifying the actual converter. The source model here recovers exactly as commanded and can absorb current.

## Transport and restart

[Pilot A1](../../docs/pilot/) has three external upper arms and R23 of **30 kΩ** on the PCB. Use the PCB guide for this variant. Sweeping the 1% dividers, 0.5% reference and ±10 mV input allowance gives equivalent trips of 8.289–8.681 V on X, 4.571–4.742 V on A and B, and 9.743–10.223 V on BUS. R17 and C8 cross half supply at 152.5 ms with an ideal step. These are static thresholds and a timing component check. Actual logic delay, contact bounce, precharge, wiring offsets and relay release require the [supervised pilot checks](../power/pilot.md).

| Simultaneous 0.7 A starts | J3 minimum with 200 mV dip | J3 minimum with 350 mV dip | Time below high trip at 350 mV | Minimum after board losses at 350 mV |
|---|---:|---:|---:|---:|
| One | 4.850 V | 4.725 V | 41 µs | 4.737 V |
| Two | 4.819 V | 4.693 V | 89 µs | 4.690 V |
| Four, fault only | 4.756 V | 4.630 V | 140 µs | 4.595 V |

Assume 5.05 V, 10 mA status coil, 60 mΩ to J3, 30 mΩ onward, 1,504 µF and 30 mΩ ESR. During the dip the capacitors can briefly support the board above J3. The pilot tap precedes the board losses. Its return is assumed ideal. A threshold crossing alone cannot predict an actual trip. **Start one roller at a time.** Keep motion disabled during load tests. Check propagation from J3 through the divider to GOOD and RUN with both supply orders. Reject unintended restart or missed trips.

## Paper detection

The DC sweeps force collector current and find equal comparator inputs with the output in its previous state. Each direction also has 512 analytical combinations of five independent ±1% resistors, 3.2 or 3.4 V, common ±250 nA bias, ±7 mV offset and 0 or 150 mV low output. These are sensitivity values drawn from the [TI LMV331 tables](https://www.ti.com/lit/ds/symlink/lmv331.pdf#page=5) at adjacent test voltages. They exclude differential bias, temperature extremes, leakage, pull-up tolerance, ambient light and propagation delay. Opposite endpoints can be different boards.

| Detector | Nominal assert → clear | Blocked or paper present target | Clear path or paper absent target |
|---|---|---|---|
| RX beam | 1.040 → 1.131 µA | Below 0.687 µA | Above 1.490 µA |
| Reflect | 114.6 → 107.7 µA | Above 126.1 µA | Below 96.8 µA |

Use extra margin beyond these rounded boundaries. For the [125 mm pocket beam](../paper/#test-the-optical-margin), the lower 1.21 µA example would need about 23% more photocurrent even before film losses. Improve alignment and shielding first. A more sensitive receiver can also mistake light transmitted by one sheet for a clear path. Test both states before changing resistors.

The analog board and Transport R3/C6 reach 1.15 V from 1.65 V with a 100 µA step. Allow about **276 µs** to settle to 1% for that ideal step. The eight 150 Ω emitter feeds draw an estimated 112 mA at 1.2 V forward drop. Confirm the loaded 3.3 V rail and record actual empty, single and double sheet bands.

## Motors, controls and feedback

* Both Motion references reach 1.689 V at 1 ms and 1.795 V at 5 ms after an ideal 5VOUT step. The [current model](../motion/current.md) gives 0.516 A RMS per phase. All four Transport shunts give a calculated 0.792–1.212 A trip range and 0.291 W upper threshold dissipation using the [DRV8833 assumptions](../transport/). This excludes chopper ripple, thermal derating and startup blanking.
* The [shutdown model](run.py) returns four 5.28 mH winding currents of 0.63 A to the isolated 160 µF bus. For the 300 rpm stress case both 54 g·cm² rotors also return all their kinetic energy over approximately 1 ms. With 2.3 Ω windings and generic return diodes, Motion rises from 12.6 to **16.51 V** and Lean from 24 to **26.31 V**. The nearly lossless runs agree with the energy balance to within 5 mV. This applies the same hypothetical motor load to both boards for comparison. It omits the TVS, driven mechanics, cable spikes and any real switching sequence. Scope each driver and the downstream buck. Never disconnect a live motor.
* Lean HOME measures 0.217 V closed and crosses 2.475 V around 620 µs after opening. The Panel draws 0.33 mA each for LOAD and PEN and 0.66 mA for PAUSE with Motion R9 in parallel. Mechanical bounce and boot behaviour remain untested.
* With one [encoder branch](../routes/) selected, the model uses both pull-ups at +1%, 15 Ω switch resistance, 100 Ω sinking device, 55 pF fixed at the root and 30 pF at the leaf including a 5 pF probe. At 50 pF/m the four 30–70% rises span 99–113 ns. At 100 pF/m only transfer clears the project's 120 ns target. Check the switch opening behaviour separately using the linked split-line model and measure both SDA and SCL on the installed harness.
