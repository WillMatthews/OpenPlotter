# Heat and power on the two custom controllers

**Start with passive cooling and instrument Motion U4 first.** At 23 °C, the ten-sheet model peaks at 70 °C in the 3.3 V regulator, 66 °C in the hotter stepper driver and 33 °C in the hotter transport bridge. At 35 °C the printed Y mount reaches 49 °C, close to the provisional 50 °C review point. If holding current stays high, the same mount reaches 54 °C. Verify standstill current before a long run.

![Warm shelf temperature histories and separate 3.3 V budgets](warm.svg)

These are **estimates for an unbuilt prototype**. The [model](model.py) replaces the generic controller, driver modules and internal buck in the [earlier cabinet study](../../docs/thermal.md) with the [Motion A2](../motion/) and [Transport Rev A](../transport/) boards in the [installed layout](../installed/). It assumes the 12 V and 5.1 V supplies are outside. There is no measured cooling performance, thermal qualification or approval for unattended use.

## Decide what to buy

- **No stick-on heatsinks or fan in the first order.** Inspect copper continuity and exposed-pad wetting first. U4 uses a grounded SOT223 tab. The TMC2209 and DRV8833 remove heat through their bottom pads. A top-mounted block adds clearance and retention risks above the electronics. There is no validated thermal path from those tops.
- **If U4 runs hot**, measure average radio current, supply voltage, nearby board temperature and retries with the antenna clear of metal and cables. For sustained high radio traffic, prioritise more grounded tab copper and thermal vias, or a dedicated efficient 3.3 V converter in a future revision. Verify switcher noise near the radio and sensors. Do not parallel regulator outputs. The 5.1 V pen supply shares J2, so reducing that voltage also consumes servo margin.
- **If both drivers or the bracket run hot**, check phase RMS, holding reduction, binding and the [current-setting constraints](../motion/current.md). Test tracking again after any change. If the whole lower bay remains hot, trial a ducted exhaust away from the paper. A local air jet can disturb the sheet. Do not qualify the machine by the lid temperature.

## Simulated loads

Peaks in °C from a cold start. U4 and the drivers are junction estimates. ESP and Pico are module temperature proxies. The last column is the loaded printed Y bracket. Each peak may occur at a different time.

| Workload | Room | Mean heat W | Lower air | Motion PCB | U4 | ESP | Hotter TMC | Transport PCB | Hotter DRV | Pico | Y mount |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hand feed, one hour drawing | 23 | 4.07 | 27.7 | 43.9 | 69.0 | 52.3 | 64.4 | — | — | — | 33.4 |
| Two hours holding | 23 | 3.34 | 26.8 | 38.3 | 61.1 | 45.9 | 49.6 | 28.7 | 29.4 | 36.3 | 28.9 |
| Ten short pages, 24 min | 23 | 5.15 | 26.1 | 40.3 | 65.0 | 48.5 | 60.3 | 27.4 | 30.0 | 34.8 | 28.2 |
| Ten pages, two hours | 23 | 5.36 | 29.1 | 45.3 | 70.4 | 53.8 | 65.9 | 30.6 | 33.3 | 38.2 | 36.1 |
| Same batch, warm room | 35 | 5.46 | 41.3 | 57.7 | 82.8 | 66.1 | 79.0 | 42.7 | 45.4 | 50.3 | 48.6 |
| Warm, no hold reduction | 35 | 6.56 | 42.7 | 61.8 | 86.9 | 70.2 | 86.7 | 43.9 | 46.5 | 51.5 | 53.8 |
| Warm, continuous TX | 35 | 6.05 | 42.2 | 64.3 | 109.6 | 80.2 | 86.0 | 43.5 | 46.2 | 51.1 | 49.4 |

A long page uses 20 seconds feeding, 660 drawing, 15 drying and 25 ejecting. A short one substitutes 84 seconds drawing. During drawing X moves 75% of the time, Y 55%, the pen servo 8% and the radio transmits 12%. Continuous TX deliberately holds the radio's high-power transmit load throughout. It takes about 10 minutes to reach 100 °C at U4 in that case. The warm mount with no current reduction first reaches 50 °C after about 59 minutes. These synthetic cycles give a comparison across uses. They cannot predict a particular SVG's timings.

### Two independent 3.3 V budgets

**Motion U4.** The [ESP32-WROOM-32E data sheet, tables 14 and 16](https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf#page=28) asks for 500 mA source capability. It reports 112 mA receiving with peripherals off and CPU idle, and 239 mA average with a 379 mA peak for high-power 802.11b transmission. Add a provisional 12 mA for VCC_IO on both drivers, panel LED, inputs and pulls. This gives **139 mA drawing average, 391 mA radio peak and a 512 mA source target**. A separate local J6 detector at an assumed 20 mA raises all three figures by 20 mA. Check actual processor and peripheral load. Keep the Pico-powered optical array on its own rail. J8 servo current bypasses U4.

At 5.1 V in, the [AP7361C-33E-13, pp. 4–6](https://www.diodes.com/assets/Datasheets/AP7361C.pdf#page=4) dissipates approximately (5.1 − 3.3) × output amperes plus 5.1 × 80 µA, using its no-load quiescent maximum as an allowance. That is 0.251 W drawing and 0.452 W transmitting continuously. Its 1 A output rating is thermally conditional. A sustained 512 mA load would already add about **101 K** on the manufacturer's 110 K/W minimum-pad example. Verify transient capability with the actual bypass capacitors and supply impedance. Never treat the radio peak as a continuous thermal requirement.

**Transport Pico WH.** [Raspberry Pi, p. 10](https://datasheets.raspberrypi.com/picow/pico-w-datasheet.pdf#page=10) recommends keeping the external 3V3 load below 300 mA, conditional on VSYS and processor activity. Internal Pico consumption enters the converter and J4 heat budget separately.

| External 3V3 load | Baseline mA | Stress mA | Basis |
|---|---:|---:|---|
| Eight IR emitters | 112.0 | 132.0 | [Five Reflect and three TX](../paper/), one 150 Ω resistor each |
| Four encoders | 26.0 | 40.0 | [AS5600 p. 5](https://cdn-learn.adafruit.com/assets/assets/000/138/130/original/Magnetic_Rotary_Position_Sensor_AS5600_Datasheet.pdf#page=5) 6.5 mA typical always on, 10 mA assumed stress per head |
| Light dividers and comparators | 3.0 | 4.0 | Six 10 kΩ and two 1 MΩ upper arms bounded at saturation, seven references, feedback and [LMV331](https://www.ti.com/lit/ds/symlink/lmv331.pdf) at 26 or assumed 150 µA each |
| Logic pulls | 3.3 | 10.1 | Ten or all 29 current paths through 10 kΩ, including signal pull-downs |
| Bus pulls | 2.3 | 6.3 | 1.5 or four equivalent 2.2 kΩ paths pulled low, one branch selected |
| Mux and expander | 1.0 | 2.0 | Estimated combined allowance |
| J7 seat adapter | 10.0 | 10.0 | Reservation only, replace with measured load |
| **External total** | **157.5** | **204.4** | **142.5 or 95.6 mA remaining to guidance** |

Baseline uses 3.30 V, assumed 1.20 V LED drop and nominal resistors. Stress uses 3.45 V, 1.0 V drop and −1% resistors together. The [Vishay pulsed curve](https://www.vishay.com/docs/81933/vsmb1940.pdf#page=3) gives context only. At nominal current each 150 Ω resistor dissipates about 29 mW and its emitter receives about 17 mW. At the stress corner resistor dissipation reaches 40 mW. Measure continuous current and local board temperature behind the optical masks. Changing all feeds to 220 Ω would save about 36 mA but reduce optical output by an uncertain amount. The long pocket beam already has [little optical margin](../paper/#test-the-optical-margin). Keep 150 Ω pending tests. Even a modest extra board can exhaust the remaining budget. A 120 mA J7 load pushes the stress total to 314 mA.

For a 5.1 V J4 supply, assume 0.35/0.45 V across D1, 85/78% Pico converter efficiency and 45/75 mA internal equivalent at 3V3. This gives **166/266 mA at J4**. Check VSYS and 3V3 during startup and radio activity. USB-only diagnostics have a different input path. J3 motor and servo current is separate. See the [actuator voltage-drop study](../../docs/aux-power.md) before loading any supply.

## Airflow and sensitivity

The [front and roof slots](../../cad/case.py) give roughly 850 and 5,171 mm² free area and an 87 mm vertical separation. Use the [relieved front support](../../cad/electrics.py) and a provisional 850 mm² internal passage around the deck, wiring and boards. No flow credit for the paper slot. The [installed layout](../installed/) locates both boards below the deck. Lamps, shelf obstructions, curls and wire bundles can change local cooling.

Balance buoyancy pressure ρgHΔT/T against a linear viscous term and a quadratic opening term. Use ρ = 1.18 kg/m³, viscosity 18.5 µPa·s, the mean of both air temperatures and discharge coefficient 0.55 at each of three restrictions in series. For the two 4 mm thick printed slot banks, add [rectangular duct resistance](https://knowledge.uchicago.edu/record/1560/files/Andrich_uchicago_0330D_14069.pdf#page=134) using equal-area widths. Fully developed flow in such short slots is a sensitivity assumption. Entrance losses may overlap the discharge coefficient. Compare the [simpler stack model](../../docs/thermal.md#geometry-and-heat-paths) and measure through-flow. The nominal mean here is only **0.032 L/s**. Most heat leaves through the housing and base.

| Change from 23 °C batch | Mean L/s | U4 °C | TMC °C | Y mount °C |
|---|---:|---:|---:|---:|
| Baseline | 0.032 | 70.4 | 65.9 | 36.1 |
| Original support exposing 6.5 of 16 inlet areas | 0.016 | 70.7 | 66.1 | 36.3 |
| Only 250 mm² inside passage | 0.016 | 70.7 | 66.1 | 36.3 |
| No through-flow | 0 | 70.9 | 66.3 | 36.5 |
| Delivered 0.50 L/s plus fan heat | 0.500 | 68.1 | 63.4 | 34.1 |
| Local package resistances reduced 30% | 0.032 | 62.8 | 59.3 | 36.1 |
| Local package resistances raised 30% | 0.032 | 78.1 | 72.7 | 36.2 |
| High current corner 0.630 A RMS | 0.037 | 75.7 | 78.9 | 41.2 |
| No holding reduction | 0.036 | 74.3 | 73.2 | 41.2 |

At 0.50 L/s the model needs about 1.46 Pa pressure, or 5.03 Pa with the inlet restricted and roof 60% free. For scale, the [Noctua NF-A4x10 5V](https://www.noctua.at/en/products/nf-a4x10-5v/specifications) specifies 2.28 L/s free delivery and 17.5 Pa shutoff at opposite ends of its curve. The simulation assumes delivered flow and 0.22 W fan heat, with no increase in local surface convection. Actual duct pressure, recirculation, local air speed, dust, acoustics, mounting and separate fan power need verification. No fan fit is implied.

**Combined adverse case.** Use 35 °C, the restricted openings, 75% local passive conductances, 130% local package resistance, high current without holding reduction, stressed electronics and 5.25 V at Motion J2. The drivers reach the 100 °C review point after about six minutes. Adding continuous TX brings U4 to the same point in about two minutes, even with 0.50 L/s. Reject these conditions. Ignore extrapolated temperatures after protection or a material limit would intervene. With otherwise nominal cooling at 35 °C and continuous TX, reducing package resistances by 30% takes U4 from 110 to 96 °C, while the ESP proxy still reaches 75 °C. Demonstrate margin at every device.

## Device and board model

The solver retains the earlier motor, mount, housing and air paths. The two PCB masses are 28 and 45 J/K and couple through both faces to lower air at 4.5 W/(m² K) and to the base at an effective 3.5 W/(m² K). For a given device, subtract the nominal common board resistance from its target single-device resistance before adding a local link. This avoids counting the board twice and allows one component to warm its neighbours. A board node represents spatially averaged copper. The [TI package thermal guide](https://www.ti.com/lit/an/spra953d/spra953d.pdf) explains why these metrics depend on layout and boundary conditions.

- Motion uses 110 K/W for U4, assumed 30 K/W for the ESP module and 60 K/W for each driver. [TMC2209 p. 80](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_Datasheet_rev1.09.pdf#page=80) gives 30 K/W on a larger test board and 1.4 W typical loss at 1 A RMS and 24 V. Extrapolate the [driver model](../motion/current.py) to 12 V, 0.516 A run, 17/32 hold and two 0.30 Ω shunts per axis. Short pauses may never enter reduced hold. Include 30 mW for other losses.
- Transport uses an assumed 35 K/W module path, 55 K/W per DRV8833 and 40 mW other losses. [TI DRV8833 pp. 5–6](https://www.ti.com/lit/ds/symlink/drv8833.pdf#page=5) reports 40.5 K/W for PWP and 325 + 275 mΩ at 85 °C and 5 V. Use 3 mA per IC plus 30 mW switching per active motor. Include 0.20 Ω external shunts. The assumed active counts are 1.2 and 0.6 on U2 and U3 during feed and 0.6 on U3 during ejection.
- A separate steady overload calculation at fixed 45 °C local air gives 52 °C with two 0.20 A motors on one IC, 81 °C at 0.70 A each and 115 °C at 1 A each. Shunt dissipation per motor rises from 8 to 98 to 200 mW. The fixed 85 °C resistance may underestimate very hot operation. Do not stall a motor to test this model.
- Allow 200 mA per moving motor or servo and 25 mA per holding servo. Three remote mechanisms include a separately powered grip. Assign full 5.1 V × motor current to exposed loads in addition to bridge losses, slightly overcounting total heat. The model does not locate individual actuator or sensor hotspots. Air mixing, shunt pulse heating, enclosure creep, solder voids and the unknown seat adapter require measurements.

## Supervised validation

![Probe map based on Motion and Transport placements](probes.svg)

1. Inspect solder and dry-fit probes with power isolated. Use insulated contact probes on package tops and adjacent copper. Add probes under the PCB, near the Y mount screws, at the air inlet and above the cover. Measure shield and board temperatures away from the antenna. Never equate package-top temperature with junction temperature.
2. Bring up logic alone on current-limited supplies. Scope the rails at the ESP32, Pico and farthest illuminated receiver. Capture startup, sustained data transfer, USB reconnect and each added sensor group. Compare supply and regulator input/output power. Characterise the actual J7 adapter separately.
3. Test standstill current, then a short supervised page and repeated reversals before a closed-cover batch. Record temperature, room conditions, phase RMS, rail voltage, radio traffic and job phase every five seconds. Shorter tests must retain margin. Stop for unexpected rise, unstable rails, lost motion, softening or faults. Review estimated junctions at 100 °C, ESP proxy at 75 °C and Y mount at 50 °C, or sooner for any lower applicable limit. These are engineering triggers. Do not wait for thermal shutdown.
4. Measure air velocity over multiple positions with the real harness, paper and shelf above. Fit measured power first, then thermal resistances and time constants. Validate with a different drawing and keep the model provisional until the new trace agrees.

From the repository root with Python and NumPy installed, run

```sh
python3 -m electronics.heat.model > /tmp/openplotter-heat.json
python3 -m electronics.heat.draw
python3 -m unittest electronics.heat.test_heat
```

The 22-node implicit solver uses 5 s steps and recomputes buoyancy at each step. At 1 s the nominal U4 peak changes by 0.002 °C and the bridge peak by about 0.12 °C. Numerical convergence cannot bound uncertainty in the thermal paths. The [tests](test_heat.py) check power accounting, boundary losses, single-device impedance, direct matrix agreement, airflow, energy conservation, fault scenarios and diagram reproducibility.
