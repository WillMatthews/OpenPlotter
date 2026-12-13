# Heat on a wall shelf

For the custom boards, see [Motion and transport temperatures, power budgets and probe map](../electronics/heat/). This page covers the earlier controller configuration.

**Check the printed Y motor mount before committing to ten sheets.** In the standard geometry, the model puts it at 45 °C after an hour, 50 °C after two hours and 52 °C under the equivalent steady load. The outside cover averages only 26 °C at two hours. A cool lid can hide a hot bracket.

The headline case assumes clear inlets. A projection through the original deck support leaves only 6.5 of 16 slot areas in direct view. Applying that ratio gives a 51.2 °C Y mount and 65.8 °C driver after two hours. A local notch restores the aperture in CAD. Flow can turn around obstructions, and aperture alone cannot establish heat transfer.

As a separate sensitivity check, restrict intake to 6/16, reduce local passive cooling by 25% and halve the driver-to-carrier conductance. The model now reaches **96.6 °C at the driver and 58.9 °C at the Y mount**. At 0.50 A under the same assumptions those peaks fall to 74.4 and 45.2 °C. Driver cooling and actual hold current deserve measurements even with the notch. These are adverse assumptions, not measurements.

The cheapest experiment is to test whether the drive has enough torque at a lower current. Using 0.50 A RMS in place of 0.65 A reduces the predicted two-hour Y mount temperature from 50.4 to 40.3 °C. Check both currents against the actual hardware documentation before testing. The model cannot determine a safe current setting, predict tracking under load or qualify unattended operation.

![Temperatures over two hours, starting from a 23 degree room](thermal-transient.svg)

## Two hours from a cold start

Temperatures in the table are **modelled peaks in °C**, except for the last column. The curves above label the final readings. Driver refers to either of the two identical modelled stepper dies. The board, die, motor shell, winding and local printed mount are separate temperatures.

| Test | Heat, mean W | X mount | Y mount | Y winding | Driver | ESP32 | Lower air | Y mount at steady mean load |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ten sheets | 8.33 | 46.2 | 50.4 | 57.7 | 64.6 | 53.4 | 32.9 | 52.0 |
| Both axes continuously moving | 8.47 | 46.7 | 51.6 | 59.2 | 64.9 | 53.9 | 33.1 | 53.4 |
| Both axes holding | 7.85 | 45.0 | 48.8 | 55.9 | 64.0 | 52.1 | 32.6 | 50.4 |
| Holding at half current | 3.72 | 29.3 | 31.0 | 32.6 | 43.9 | 43.7 | 27.9 | 31.5 |
| Ten sheets at 0.50 A RMS | 6.00 | 37.3 | 40.3 | 44.5 | 53.3 | 48.7 | 30.4 | 41.3 |
| No through-flow | 8.34 | 46.5 | 51.9 | 59.2 | 66.9 | 55.4 | 35.4 | 54.3 |
| Room at 35 °C | 8.58 | 59.2 | 63.5 | 71.1 | 77.9 | 65.9 | 45.2 | 65.2 |
| 35 °C, no flow, 0.90 A RMS | 14.77 | 83.6 | 94.0 | 110.1 | 113.5 | 82.6 | 57.2 | 100.0 |
| Economy A4988 substitution | 8.74 | 46.5 | 50.9 | 58.2 | 72.6 | 55.9 | 33.6 | 52.6 |

Unless varied above, assume 23 °C room air, 0.65 A RMS per phase, TMC2209 modules, full holding current, passive slots and all proposed accessories. The economy row changes just the driver loss model in the shared case. The combined stress case deliberately extrapolates beyond the intended use. Keep vents clear on the real hardware. Blocking them in the simulation leaves heat transfer through the walls intact. An actual obstruction could also insulate the outside or recirculate warm air.

Each example page takes 20 s feeding, 660 s drawing, 15 s drying and 25 s ejecting. During drawing X moves 75% of the time, Y 55%, the pen servo 8% and Wi-Fi transmits 12%. These are synthetic loads for comparison. They establish neither throughput nor drying time. The [machine-readable results](thermal.json) include every phase assumption, temperature, first threshold crossing, steady solution, energy balance and a 30 s trace. A short feed or lift can fall between samples. Peaks and checks use the solver steps.

## What to try first

![Comparison of eight changes to steady temperatures at mean batch duty](thermal-sensitivity.svg)

1. Establish the lowest current with repeatable homing, full-speed reversals, pen drag and no skipped steps or paper creep. Repeat [the tracking test](bench.md) warm. The assumed motor's ±10% winding resistance alone moves the steady Y mount estimate by about ±2.6 °C.
2. Check actual standstill current. The [profile](../firmware/config.yaml) uses `idle_ms: 255`. [FluidNC keeps the steppers enabled](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Stepping.cpp#L255-L262). Standalone TMC2209 hardware can separately reduce current depending on PDN_UART wiring. Verify reduction, delay and registration before relying on it. Half current during every pause is optimistic for short stops. A pause at full current provides very little cooling.
3. Leave the apron intake, rear roof and shelf space above them open. If mount temperatures stay high, test a bracket that spreads heat into metal and recheck the nearby print under belt tension. If a driver runs hot, check contact with its carrier and the board's copper layout first. Halving the assumed carrier conductance raises the predicted die temperature by 18.5 °C.
4. Only price a fan after measuring. Adding 0.5 L/s of effective through-flow reduces the predicted steady Y mount by 4.4 °C. This assumes measured extra air through the cabinet, excludes fan heat and ignores local air jets. Check noise, dust, paper motion and ink drying before adopting it.

The sensitivity plot varies one input at a time against the mean batch load. Local cooling includes motor convection, radiation and links into the case and other members. Its uncertainty dominates small changes such as a few more slots. The ±25% study is an engineering perturbation with no statistical confidence attached.

## How the calculation works

[The NumPy model](../sim/thermal.py) divides the machine into 20 well-mixed thermal masses. For each temperature rise θ above room it solves

```text
Cᵢ dθᵢ/dt = Pᵢ(Tᵢ, mode) + Σ Gᵢⱼ (θⱼ − θᵢ) − Gᵢ,room θᵢ + air transport
```

Capacities C are in J/K and conductances G in W/K. Each step uses backward Euler with temperature-dependent losses and iterates airflow to convergence. The step ends at every change of phase. The steady solution removes storage and averages the power coefficients over a cycle. It approximates long-run mean temperatures and omits the peaks of a repeating cycle.

### Loads and reference points

- **Motors.** Use [STEPPERONLINE 17HS15-1504S-X1](https://www.omc-stepperonline.com/download/17HS15-1504S-X1.pdf) as a 39 mm body reference for the 40 mm motor envelopes, 2.30 Ω per phase at 25 °C. Confirm dimensions, leads, shaft and actual cold resistance separately. With sine and cosine phases and RMS current I, peak phase current is √2 I. For motion fraction d and holding ratio h, winding heat is `2 R(T) I² [d + (1 − d) h²]`. At full hold this is 1.94 W per motor at 25 °C. Use the [NIST copper coefficient](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31e2.pdf#page=18) of 0.00393/K at 20 °C, converted to 0.00385/K at 25 °C. Allow another 0.15 W on X and 0.25 W on Y at full motion for uncertain core and mechanical losses.
- **Drivers.** The [TMC2209 data sheet, p. 80](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf#page=80) gives typical 24 V losses of 1.4 W at 1 A RMS and 2.8 W at 1.4 A RMS at different package temperatures. Fit `0.14 + 1.26 I² [1 + 0.005 (T − 25)] / 1.225` W, substituting the effective mean square current above. Using the die estimate for package temperature biases the fit upwards. For [A4988, p. 4](https://www.allegromicro.com/~/media/files/datasheets/a4988-datasheet.pdf#page=4) start from the typical 0.32 Ω each for source and sink, assume the same temperature slope and add 0.20 W switching and fixed losses. Allow 0.10 Ω per sense resistor for both options. These approximations need carrier-specific measurements.
- **Logic.** The [ESP32 radio table, p. 52](https://documentation.espressif.com/esp32_datasheet_en.pdf#page=52) gives representative receive and transmit currents. Count all of 3.3 V × 100 mA receiving or 240 mA transmitting as heat. Add 0.35 W for the main board and its regulator losses. The assumed electronics bay is in the lower half. Its placement still needs verification.
- **Accessories.** The [batch parts](batch-bom.csv) add four N20 motors and four micro servos to the pen servo. On 5 V assume 200 mA per moving actuator, 25 mA per holding servo and 0.65 W for auxiliary logic, sensors and bridges. Feed averages 1.8 powered gearmotors and 0.2 moving accessory servos. Eject averages 0.6 and 0.45 respectively. Assign actuator power to the transport and pen, treating mechanical work as local heat. Combine buck losses at 86% efficiency. The external brick is outside the cabinet. Individual gearmotor, H-bridge and servo hot spots, jams, stall current and short power surges need separate testing.

### Geometry and heat paths

The conductances are estimates. Two motor windings couple to shells at 0.65 W/K each, then to local mounts at 0.12 W/K. A roughly 0.01 m² motor surface times an assumed 4 W/(m² K) gives about 0.04 W/K to internal air, plus a similar radiation path to nearby structure. X also loses heat via the shelf and beam, Y via the cheek and base. Each driver has an assumed 8 K/W die-to-carrier path, 30 K/W from carrier into the main board and 0.016 W/K directly from carrier to air. [TI explains the board dependence of package thermal metrics](https://www.ti.com/lit/an/spra953d/spra953d.pdf). The actual plug-in carrier and its heatsink can depart substantially from the manufacturer test PCB.

The [motor shelf](../cad/out/motion/left_shelf.stl) encloses 5.18 cm³. The [drive cheek](../cad/out/right_cheek.stl) has 15.53 cm³ more material than its opposite number. With a working polymer capacity of 1.5 J/(cm³ K), use 11 J/K for the shelf with nearby screws and 19 J/K for the partially filled cheek extension. Model the 400 × 250 × 12 mm base including nearby deck hardware at 1,480 J/K and the printed shell with window at 730 J/K. The two 5 J/K air volumes represent about 8.4 L combined. Weigh the actual parts and revise these assumptions. External conductance is 1.22 W/K for the cover, 0.55 for the shelf-facing base and 0.13 for exposed transport parts. These include approximate radiation.

The [case](../cad/case.py) has 16 rounded 21 × 2.6 mm front slots at Z23 and 38 rounded 46 × 3 mm roof slots at Z110. Their areas are 850 and 5,171 mm². For two openings A and B in series use `Aeff = AB / √(A² + B²)`. Adapt the [EnergyPlus stack-flow approximation](https://energyplus.net/assets/nrel_custom/pdfs/pdfs_v24.1.0/EngineeringReference.pdf#page=452) to `Q = 0.55 Aeff √(2 g H ΔT / T)` m³/s, with H = 0.087 m, mean air rise ΔT and absolute internal temperature T. Apply the resulting ρ cp Q successively from room to lower air, upper air and room. Density and specific heat are assumed 1.18 kg/m³ and 1,006 J/(kg K).

The steady nominal flow is roughly 0.10 L/s. Lower air is warmer because most electronics are placed there in the model. The air volumes are a coarse approximation to mixing. The open pen insert, paper throat, internal partitions, passing sheets, external drafts and the feed assembly can all redirect the actual flow. The calculation gives no credit for the extra openings. It cannot predict a stagnant pocket behind a PCB.

## Bench validation

Treat the following as provisional **stop-and-review temperatures** for a supervised prototype. They are engineering choices and confer no hardware rating. Use the most restrictive applicable component, wiring, adhesive and material limits. For example, [Prusa's PETG guidance](https://help.prusa3d.com/article/petg_2059) does not quantify long-term creep at the motor screws under belt load.

| Location | Review at | How to check |
|---|---:|---|
| Both local printed mounts | 50 °C | Insulated contact probes beside the loaded motor screws. Check screw seating, belt tension and shaft alignment again after cooling. |
| Winding estimate | 90 °C | Log shell temperature. With power isolated, compare cold and hot lead-corrected winding resistance promptly and correct for cooling delay. |
| Stepper die estimate | 100 °C | Compare package and carrier probes with a validated die estimate or available device telemetry. A package reading alone underestimates die temperature. |
| ESP32 and 5 V converter | 75 and 70 °C | Monitor the module and regulator hot spots. Check the lower rating of the board components and connectors. |
| Either internal air zone | 45 °C | Suspend small shielded probes clear of solids. Log room air just outside the inlet separately. |

1. Record board variants, current definition, actual running and holding currents, cold resistance, ambient, probe offsets and enclosure configuration. Attach insulated probes with power removed. Keep sensor leads away from the drive and airflow openings. Use a consistent high-emissivity patch if comparing infrared readings on shiny cases.
2. Log temperatures every 5–10 s along with supply power, phase, elapsed time and errors. Begin with a short low-current hold, then one sheet, then loaded reversals. Stop on any limit, feed jam, thermal warning, softening or loss of registration. Never reproduce the blocked or combined stress scenarios on the powered machine.
3. Measure cooling after switch-off as well as warm-up. Fit the heat paths against measured idle power and temperature rise. Use the warm-up and cooldown rates to refine capacities. For resistance thermometry estimate `T_hot = (R_hot / R_cold) × (234.5 + T_cold) − 234.5` in °C. Check probe uncertainty and include a margin for inaccessible hot spots.
4. Reserve a different drawing for validation. Progress to a supervised ten-sheet run only after shorter tests retain margin. Compare that trace against the calibrated prediction at the measured room temperature. Investigate any error above 5 °C at a mount or carrier before relying on the model. Recheck tracking and screw preload after several thermal cycles. Keep unattended operation disabled.

## Reproduce

From the repository root use Python with NumPy, available in the [simulation environment](../sim/requirements.txt).

```sh
python3 -m unittest sim.test_thermal
python3 -m sim.thermal --write-docs
```

Omit `--write-docs` for JSON on standard output. To compare a different current or job in Python, use

```python
from sim.thermal import Inputs, run_case

summary, points = run_case(Inputs(current_a=0.50), sample_s=30)
print(summary["peak_c"]["y_mount"])
print([(p["time_s"], p["temperatures_c"]["y_mount"]) for p in points])
```

[Tests](../sim/test_thermal.py) check the analytic single-mass solution, energy conservation, driver fit, airflow, mode changes, input validation, sampling and exports. Over two hours the nominal 59.96 kJ of heat divides into 33.70 kJ through the structure, 3.20 kJ via ventilation and 23.06 kJ stored. Halving the 5 s step changes the largest nominal peak-temperature estimate by less than 0.01 °C. That checks numerical resolution only. The unmeasured physical parameters carry much greater uncertainty.
