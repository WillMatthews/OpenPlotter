# Batch accessory power and heat

![Removable controller and power lead arrangement](hardware/sled.jpg)

**Keep the batch converter at bench-candidate status.** With the example queue the tightest ordinary event starts 12.448 s into sheet one. The separator is running when the relay roller starts and the lift moves. Estimated demand is only 2.06 A, yet the reference case has just 84 mV of servo margin. A converter that actually produces 5.0 V misses the servo minimum in this model. Keep the proposed grip cam on a separately sized supply pending measurements.

## Reproduce offline

Run from the repository root with the host package and NumPy installed. These commands use simulated sensors and the virtual controller.

```sh
python -m sim.aux_power examples/batch.json > /tmp/aux-three.json
python -m sim.aux_power examples/batch.json --repeat-first 10 > /tmp/aux-ten.json
python -m unittest sim.test_aux_power
```

The first command uses all three sheets and takes 391.302 simulated seconds. The second repeats only the first job for 1,439.330 simulated seconds including drying, handling and carriage returns. JSON events give sheet, controller state and **start of the load interval** in seconds. Each case includes its assumptions, the peak current split, mean and RMS current, requested branch energy, time above the converter ceiling, estimated minimum voltage and peak temperatures.

| Ten sheets | Peak A | Mean A | Minimum V | Peak converter °C | Hottest actuator °C |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reference | 2.060 | 0.480 | 4.884 | 42.6 | 40.7 exit lift |
| Output at 5.0 V | 2.060 | 0.480 | 4.684 | 42.3 | 40.5 exit lift |
| Only 470 µF | 2.060 | 0.480 | 4.407 | 42.6 | 40.7 exit lift |
| Shared grip cam | 2.435 | 0.601 | 4.7998 | 44.6 | 60.8 cam |
| Adverse | 2.700 | 1.075 | 3.839 | 88.6 | 78.2 exit lift |
| Adverse with shared cam | 3.000 | 1.196 | 3.486 | 94.2 | 84.8 cam |

Below 4.8 V, continued transport and the resulting heat are conditional stress estimates. The extra decimal for the shared cam shows how close the arithmetic is to the threshold. The inputs cannot support that precision in hardware. These scenarios vary assumptions, with no statistical confidence interval.

## Inputs and what still needs measuring

The [batch worksheet](batch-bom.csv) supplies the component choices. Typical loads, timing of current peaks and thermal paths below are assumptions unless explicitly sourced.

- The [Kunkune converter listing](https://kunkune.co.uk/shop/dc-to-dc-converters/dc-dc-24v-12v-to-5v-5a-step-down-power-supply/) gives overlapping ratings at 24 V input. Use the lower 5.2 V, 5 A and 25 W figures together. The optimistic ceiling is the smaller of 5 A and 25 W / 5.2 V, or 4.81 A. Continuous hot performance and transient response remain unknown.
- Four [298:1 N20s](https://thepihut.com/products/micro-metal-gearmotor?variant=35654648273) have listed free and stall currents of 40 and 700 mA at 6 V. Retain 700 mA for startup and stall stress on this lower rail. Each of the [two Adafruit DRV8833 boards](https://learn.adafruit.com/adafruit-drv8833-dc-stepper-motor-driver-breakout-board/pinouts) uses two bridges, each set for approximately 1 A with its factory sense resistor. The motor supply range is 2.7–10.8 V. Flag motor peaks over 1 A for review. PWM winding and input currents can differ substantially.
- Two lifts, two wings and the pen use a common servo proxy. The [A076 listing](https://thepihut.com/products/m5stack-sg90-servo) gives 4.8–6 V. The [related A076-B](https://docs.m5stack.com/en/accessory/Servo_Kit_180) gives 750 mA stall. Use that as a trial peak and verify each purchased variant, especially under sustained spring load. A separate sensitivity case adds the unsized grip cam at 0.10 A holding, 0.80 A moving and 2 A starting.
- Assume seven [IR emitters](https://thepihut.com/collections/motion-sensors/products/ir-break-beam-sensor-3mm-leds) at 20 mA each at 5 V, including the two extra [transport sensors](transport-control.md). Budget four [AS5600](https://www.mouser.com/pdfdocs/AMS_AS5600_Datasheet_EN.PDF#page=5) chips at 6.5 mA typical each in always-on mode for [feedback](feedback.md), counting their 3.3 V current directly against the auxiliary rail. Allow another 44 mA for receivers, conditioning, expanders, thickness sensing and bridge overhead. Check actual branch and 3.3 V regulator loads.
- The [Pico W datasheet, section 2.3](https://datasheets.raspberrypi.com/picow/pico-w-datasheet.pdf#page=14) specifies 1.8–5.5 V on VSYS. This assumes a common connector supply to VSYS. Voltage flags compare operating ranges only. Reset thresholds, USB power paths, 3.3 V dips, radio bursts, logic errors and sensor dropouts need independent checks.

| Unmeasured quantity | Reference | Adverse |
| --- | ---: | ---: |
| Converter output, assumed current ceiling before power limit | 5.2 V, 5 A | 5.0 V, 3 A |
| Common feed and return resistance | 70 mΩ | 150 mΩ |
| Effective reservoir and ESR | 2,200 µF, 30 mΩ | 1,000 µF, 60 mΩ |
| Converter response delay | 0.20 ms | 0.50 ms |
| Pico W plus other electronics | 100 + 210 mA | 220 + 280 mA |
| Running N20 per drive | 200 mA | 350 mA |
| Holding and moving per servo | 25 and 250 mA | 100 and 450 mA |
| Assumed conversion efficiency | 86% | 80% |
| Fixed local sink, conductance multiplier | 35 °C, 1 | 40 °C, 0.5 |

## Event and heat accounting

The [simulator](../sim/aux_power.py) samples the [transport controller](../firmware/transport_control.py) through the [2 ms sensor bench](../sim/feeder_trial.py). Motor starts follow forward requests. Servo movement spans the corresponding actuator step including confirmation. The pen uses every Z move in the host's [virtual execution](virtual.md). Servo holds persist between movements. No extra time is inserted between sheets. Each rising activation draws peak current for up to 40 ms, including across successive states that keep a motor running. Stalled devices stay at peak. Assumed simultaneous starts within a step are deliberate. The simulation starts with a charged rail and parked actuators. Boot, PWM ripple, regenerative spikes and regulator stability remain unmodelled.

For a rising step the reservoir supplies the extra current until the response delay expires. Thereafter spare converter capacity repays the accumulated charge deficit. Voltage drop includes total current times common resistance, charge deficit divided by capacitance and reservoir current times ESR. At relay engagement 2.06 A flows, with a 1.425 A increase. The calculated drop is 0.1442 V in the path plus 0.1723 V in the reservoir. A zero result indicates loss of regulation. Converter foldback and actual collapse waveforms are unknown.

Wire loss is RMS current squared times path resistance. Converter loss uses nominal voltage times capped current times `(1 / efficiency - 1)`. Branch watt-hours use requested currents. The thermal screen integrates each constant-load interval exponentially against the local sink. It reuses the [enclosure study](thermal.md) converter capacity of 9 J/K, combined conductance of 0.055 W/K and 70 °C review point. The N20 proxy uses 6 J/K and 0.035 W/K, the servo proxy 7 J/K and 0.025 W/K. Assign the entire requested actuator branch input to its body for a heating stress case. Internal winding, driver junction and connector temperatures can be much higher. The enclosure study includes overlapping loads, so keep these comparisons separate.

## Faults and bench gates

- Freeze picker motion and index. The controller enters hold after 200 ms of commanded motion on its speed check. Freeze the left wing open confirmation and assume a jam. The open step times out after 1.002 s. Both simulations stop at hold.
- A separate failed-cutoff case leaves that wing stalled another 60 s after hold. Estimated left wing body temperature rises from 37.5 to 67.1 °C. Verify independent removal of drive power even if a processor resets or a PWM source freezes.
- A synthetic 200 ms concurrent stall of four motors and five servos requests 6.86 A including electronics, exceeding the 4.81 A ceiling and exhausting the reservoir. This electrical stress case lies outside the state machine. Never reproduce it by mechanically blocking the machine.

Before release, qualify the converter with controlled substitute loads and the intended harness. Record input voltage, part revisions, enclosure temperature, cold start and warm operation. Capture simultaneous converter and far-end voltage, actuator current, 3.3 V stability and overshoot on a scope. Check the relay step, matched wing starts and pen reversals. Reject evidence of out-of-range operation, resets, missed sensor transitions or unexpected motion. Measure converter, bridge, actuator and connector temperatures during supervised short trials, then compare against a separate ten-sheet trace only after establishing margin. Replace assumptions with recorded values and retain the manifest and JSON alongside those traces. No physical qualification has been performed.
