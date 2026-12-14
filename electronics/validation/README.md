# Electrical checks before building

**Hold the production order.** All eleven KiCad projects clear electrical rules, layout rules and schematic parity. The simulations identify three risks that could spoil a plot even on a correctly assembled board.

| Where to measure | What the model found | First test |
|---|---|---|
| Moving pen, across the servo connector | 4.826 V held but **4.789 V** minimum with a 10 µs edge on the 5 V hand build | Replay a load step at the end of the real lead. Record the rising and falling current edges. |
| Transport J3 and Pilot J6.3 | A forced 350 mV dip can cross the **4.742 V** high trip estimate with just one roller | Capture the converter, tap, GOOD and RUN simultaneously with a dummy load. Keep the restart protection intact. |
| Pocket RX collector | The [lower light estimate](../paper/#test-the-optical-margin) of **1.21 µA** can miss a modelled **1.49 µA** clearing threshold | Measure through the actual sleeve and film. Repeat under room light with the thinnest page. |

[Measured quantities from the simulator](results.json) · [Netlist reader](netlist.py) · [Simulation source](run.py) · [Regression tests](test_validation.py)

## Run from the repository root

Use Python 3, KiCad CLI 9 and ngspice. The reference run used KiCad 9.0.8 and ngspice 45.2. No vendor model libraries, hardware connection or network access are required.

```sh
python3 electronics/validation/run.py --rules
python3 -m unittest electronics.validation.test_validation
```

The first command runs ERC and DRC including parity, exports fresh XML netlists, checks selected pin and passive connections and runs 51 ngspice circuits. It fails on a rule violation, missing measurement or change to the saved numbers. Numerical output can differ between solver versions. Use `--decks /tmp/plotter-circuits` with a new directory to keep the individual circuits, reports and netlists. Run `ngspice -b /tmp/plotter-circuits/hand.cir` for one example. Use `--write` only to regenerate results for review. The second command checks the saved results against independent equations and expected sensitivities. A green regression run includes known failing electrical scenarios.

### What is covered

The models use selected passive networks from each design. They impose currents, voltage disturbances and switch states. The driver ICs, regulators, processors and complete cutoff circuit have no transistor-level model here. The DLC32 option is represented only by its external pen supply. Correct symbol-to-footprint mapping, component sourcing, real cable properties, firmware timing, partial power, backfeed, motor torque, optical contrast, heating and safe shutdown still require separate checks.

See the [board drawings](../), [manufacturing readback](../copper/), [thermal study](../heat/), [power plan](../power/), [optical layout](../paper/), [encoder wiring](../routes/) and [Pilot A1](../../docs/pilot/). These checks cover different failure modes. No order or release is implied.
