# Did the sheet reach the bottom?

**Start with a cardboard depth gauge and ten numbered drawings.** Follow the [free corner check](../../docs/pocket-sensors.md) on a low bench. Expect the top edge 80 mm below a straightedge resting on both rods. Reject any point less than 72 mm below it. Try an intentionally raised corner, both empty and with nine sheets already in place.

![Isolated stand front and side views with three optical paths and the single-sheet trial timeline](trial.svg)

[Inspect the stand in STEP](stand.step) · [Parametric model and fit checks](rig.py) · [C classifier](scale.c) · [Controller tests](test_seat.py)

The second experiment measures how often one new sheet clears three beams and adds about 5 g. A sheet resting against a side can add its full weight. With a 20 mm tilt the centre can clear while one corner still obstructs the next drawing. The two extra beams detect that particular case. A curled tip in the last 13.5 mm can still escape detection. **Inspect both corners on every trial. Keep the rig separate from the plotter, with no drive power, automated feed or shelf installation.** Only CAD, compilation and synthetic traces have been checked.

## Build the isolated stand

Use the original [fabric pocket and sleeves](../../docs/fabric.md) on two 348 × Ø4 mm steel rods. Both ends of both rods must load the moving deck. The plotter’s existing side links would bypass the scale. Clamp the rigid base to a level low bench, away from the edge. Keep the entire frame clear of hands, walls and loose clothing during readings.

The [Zemic L6D](https://www.zemiceurope.com/en/l6d) single-point cell has a published 250 × 350 mm platform limit. Request a quote for **L6D-C3-3kg-0.40B**, standard 406 Ω version. Verify the 350 mm dimension runs transverse to the cell and check the tall frame, eccentricity and impact loads with the supplier before buying. The cheaper 1 kg option in the earlier study lacks capacity for this stand. The SparkFun SEN-13879 amplifier was listed at [£13.19 including VAT at RS](https://uk.rs-online.com/web/p/sensor-accessories/2836587). Allow separately for a Pico, optics, quiet supply, reference mass, fasteners, stand and wiring. This experiment is optional and outside the machine budget.

Dimensions below are in mm. The origin is on the fixed base top directly below the loaded bolt pair. Positive Y points rearward. Confirm all hole positions against the actual parts before drilling.

| Part | Cutting and fitting |
|---|---|
| Fixed plywood | 440 × 300 × 18 centred at X0 Y0. Glue two 30 × 300 × 12 runners below at X ±180. |
| Two aluminium shoes | Each uses an 80 × 50 × 6 plate and a 30 × 24 × 6 spacer. Fixed pair centred Y106, moving pair Y0. Drill each plate and spacer Ø6.6 at X ±7.5 on its centre line. Drill Ø14 access holes through the corresponding wood over those bolts. |
| Plate fixing | Through each plate and its wood drill four Ø4.5 holes at X ±30, Y ±16 from plate centre. Fit M4 bolts, washers and locknuts, about 35 long fixed and 25 moving. Check actual thread projection and clearance. |
| Cell | Lower plate Z0–6, spacer 6–12, cell 12–34, upper spacer 34–40, upper plate 40–46. Cable at fixed rear. Load arrow down at the free front. Fit two M6 × 25 with washers upwards from below and two downwards from above. Keep the flexing length clear. |
| Moving plywood | 340 × 190 × 9 centred at X0 Y0, top Z55. Glue 6 × 190 × 340 cheeks at X ±167, outer faces flush. Reinforce inside lower edges with 15 × 15 × 190 cleats. |
| Rods | Drill cheeks together Ø4.4 at Y ±75.5, 20 below top, Z375. Feed through both sleeves. Fit four push-on Ø4 retainers, nominal Ø10 × 2, on the 4 mm projecting ends. Check pull-off and fabric clearance. Clear width 328. Pocket floor Z87 leaves 32 to deck and 17 above cleats. |
| Four loose catches | At X ±130 and Y ±70 drill Ø6.6 in base and Ø14 in moving deck. Secure M6 studs to base with nuts above and below. Lock Ø24 washers on studs with top face at Z44 below deck and bottom face at Z58 above deck. Leave **2 below and 3 above** free throughout normal loading. Verify studs clear holes under corner loading. |

The [L6D drawing and specifications, pp. 1–3](https://www.zemiceurope.com/media/Documentation/L6D_Datasheet.pdf) give M6 class 8.8, oiled screw condition and 6 N·m for this capacity. Confirm torque, engagement and cable position on the supplied revision. Support the end being tightened so the mounting torque does not twist the flexure. The catches retain a displaced deck. Their gaps exceed the cell’s 0.5–0.6 mm rated deflection, so **they cannot protect against overload**. The STEP checks 325 pairs of rigid envelopes including a simplified sling. Beam lines are illustrative. Fastener details, cable loops, optical packages, deformation and actual retention require physical checks.

At 650 kg/m³ the moving wood weighs about 937 g. Add 76 g aluminium, 69 g rods, an estimated 64 g pocket, 150 g fixings, optics and glue, and 50 g for ten sheets. Weigh the real parts before assembly. The resulting estimate of **1.35 kg** leaves static headroom. A 5 g page falling freely through 400 mm and stopping in 5 mm would add roughly 400 g equivalent mean impact force by energy balance. A 1 mm stop raises that to 2 kg, exceeding capacity with the fixture. Peaks can be higher. Guide the first sheets gently, never drop weights or press on the platform, and establish impact limits separately before any free falls. An 80 Hz scale can miss peaks.

## Wiring a separate RP2040 Pico

Power the standalone **Pico** over USB. Disconnect power before rewiring. Keep [the transport carrier](../transport/README.md) disconnected. Use a common ground on the bench, short twisted bridge pairs and a quiet regulated 5.00 V analogue supply. Connect the cable screen at the amplifier end only. Keep the cell cable on the fixed side.

| Standalone Pico or supply | Connection |
|---|---|
| GP2, GP3 | HX711 DAT and CLK respectively. Add 10 kΩ CLK pull-down for reset. Select channel A, gain 128. Open the SparkFun RATE jumper for 80 samples/s and verify the period. |
| 3V3, GND | SparkFun VDD, GND and all three [paper TX/RX pairs](../paper/README.md). Allow roughly 42 mA for the emitters plus receivers, pull-ups and digital logic. Check loaded voltage. |
| Analogue 5 V and return | SparkFun VCC and cell red excitation positive directly to 5 V. Cell black to common ground, green to A+, white to A−. **Leave the breakout RED excitation output open. Never inject 5 V into that output or a Pico GPIO.** |
| GP4 | Hold-to-test switch to ground, internal pull-up. |
| GP5, GP6, GP7 | Centre, left, right RX outputs, each active low on obstruction with its own external 10 kΩ pull-up to 3V3. |
| GP18, GP19, GP22 | Candidate pulse, trial valid, ready for a sheet. Observe with a 3.3 V logic analyser. These numbers apply only to this separate Pico. |

Check the [SparkFun dual-supply hookup](https://learn.sparkfun.com/tutorials/load-cell-amplifier-hx711-breakout-hookup-guide/hardware-hookup-) and [v11 schematic](https://cdn.sparkfun.com/datasheets/Sensors/ForceFlex/SparkFun_HX711_Load_Cell_v11.pdf). The divider gives approximately 1.25 × (20 + 8.2) / 8.2 = 4.30 V at AVDD. Zemic recommends 5–12 V excitation, hence the direct 5 V bridge feed, about 12.3 mA. Measure both rails and the bridge common mode, nominal 2.50 V within 1.2 V to AVDD − 1.3 V. This arrangement loses ratiometric cancellation. **A 0.02% change in excitation relative to AVDD can imitate 0.27 g at 1.35 kg.** Log both through warm-up and beam switching. Reject unstable supplies or move to a converter referenced to the excitation.

The [HX711 data sheet, pp. 3–5](https://cdn.sparkfun.com/assets/b/f/5/a/e/hx711F_EN.pdf) gives an input span near ±16.8 mV at this AVDD and gain. With nominal 2 mV/V and 5 V excitation, 3 kg gives 10 mV. A4 at 80 g/m² adds 4.9896 g or 16.63 µV, about 8,300 counts. The quoted 90 nV RMS ADC noise corresponds to only 0.027 g. Cell C3 combined error can reach 0.6 g and 30-minute creep 0.735 g. Measure short-term differences on the assembled stand.

Mount three pairs opposite each other inside the lining at X 0, −135, +135 and Z311, 60 below the seam. This matches machine Z −166. The light crosses about 125 mm. Use smooth removable covers and strain relief on the moving frame with a soft slack loop to the fixed electronics. Reject any tension, snag, projection over 3 mm, or remaining width below 313 mm. Test each emitter individually with neighbours illuminated, then challenge dark, bright, blank and printed stock. Screen reflected light. An unplugged receiver can read clear. Verify actual transitions with each wire disconnected in turn. The [optical margin estimate](../paper/README.md#test-the-optical-margin) is small.

## Record and calibrate

From the repository root, use the [SDK 2.2.0 and picotool setup](../../firmware/diagnostic/README.md#build-and-test) through the tools install step. Keep its `work` and `PICO_SDK_PATH` variables. Build the data-only image first.

```sh
cmake -S electronics/seat -B "$work/seat-raw" -DCOUNTS_PER_G=0 -Dpicotool_DIR="$work/tools/lib/cmake/picotool"
cmake --build "$work/seat-raw" -j2
"$work/tools/bin/picotool" info "$work/seat-raw/seat_trial.uf2"
```

The default image leaves all three indications low. Capture USB CDC as raw text. On Linux, for example, set the correct port with `stty -F /dev/ttyACM0 raw -echo`, then `cat /dev/ttyACM0 > trial.csv`. Each line has eight fields without a header.

```text
time_us,sequence,raw,blocked_mask,fresh,phase,lost,fault
```

Only fresh rows represent new conversions. Mask bits 0–2 are centre, left and right. Phase numbers 0–7 mean baseline, armed, transit, quiet, pulse, dwell, done and failed. The acquisition core runs independently of USB. Queue overflow increments lost. A host disconnect or terminal timeout can also hide data. Discard incomplete logs. Use an analyser for exact edges.

1. Warm the assembled rig with optics powered. Verify continuous 9–18 ms read intervals and inspect DAT returning high after 25 clocks. [Acquisition](pico.c) requests 2 µs each half cycle in SRAM with interrupts masked on that core, checks for high between conversions and rejects transactions taking 250 µs or more. Scope the 0.2–50 µs high-time limit. Above 60 µs the ADC powers down.
2. Record three stationary windows after 0.5 s from boot, unloaded, then with a known 10–100 g reference gently centred on the deck, then unloaded again. Use at least 80 consecutive fresh rows per file, with no gaps or hand contact. Keep the full logs. The [calibration check](calibrate.py) requires each range ≤0.5 g and zero return within 0.25 g.
3. For a 50 g reference, build a separate image using the measured signed counts per gram. Never substitute the theoretical scale factor.

```sh
gain=$(python3 electronics/seat/calibrate.py 50 before.csv loaded.csv after.csv) &&
cmake -S electronics/seat -B "$work/seat-test" "$gain" -Dpicotool_DIR="$work/tools/lib/cmake/picotool" &&
cmake --build "$work/seat-test" -j2
```

Repeat at left, centre and right. Compare known 5 g steps and ten individual drawings with an independent balance. Reject corner bias, wiring forces or temperature shifts that consume the ±1 g allowance. Retest after any alteration.

## Single-shot trial

Release GP4 after reset, then hold it through the entire trial. Arming needs 50 ms pressed and 500 ms since boot. Wait for READY, introduce one dry sheet by hand, watch the corners and record through DONE. A failed or completed trial needs a reset. No automatic retry occurs.

| Stage | Conditions for continued evidence |
|---|---|
| Every scan | Nominal 1 ms, maximum gap 2 ms. Require permit, sequential fresh conversions every 9–18 ms, no saturation and fewer than eight identical successive codes. |
| Before | Ignore first 100 ms after arming. Eight readings must span ≤0.50 g and half-window means must agree within 0.15 g. Roll the window until first interruption and reject drift over 0.50 g from the initial mean. First obstruction required within 5 s of arming. |
| Passage | Each beam breaks once for 20–600 ms. First and last breaks must be within 40 ms of each other, likewise their clearances. Require all clear for 6 ms. |
| After | Allow 120 ms assumed mechanical settling and 50 ms guard. The latter is an ADC reset figure used provisionally. Measure actual step response. Test the **first** eight fresh readings for stability and a 3.990–5.990 g increment. Never search for a later passing window. |
| Pulse and retention | GP18 high for 20 ms nominal, completed within 470 ms of centre clearance. Keep monitoring for beam return or weight loss or gain over 0.50 g from the new mean through 780 ms from pulse start. GP19 falls on failure or completion. |

In the simulated trace the centre clears at 720 ms, all paths qualify at 734 ms, the pulse runs from 1000 to 1020 ms and monitoring finishes at 1780 ms. Test real flutter, simultaneous doubles, partial support, rejected corners, page removal during dwell, sheet ten, disconnections, reflections, knocks and thermal drift. Compare every indication with the manual gauge and actual count. Any false positive suspends the trial. A weight change caused by a cable, another object or an overlapping pair with partial support can look like a valid sheet.

## Why this cannot enable the next feed

The [pocket controller](../../docs/transport-control.md#hanging-pocket) requires a separate drop transition on transport GP19, stable seat assertion and clearance, and 500 ms final dwell inside 1,000 ms. The earlier 470 ms cutoff allows room for 4 ms debounce and up to 2 ms polling delay. A possible later pulse interface uses bench GP18 to **J7 pin 3** on transport GP10 and ground to pin 1. Leave 3V3 pin 2 and GP11 clock pin 4 open. Leave J32/J33 unplugged. Verify level margins through the 1 kΩ input and 10 kΩ pull-down, reset behaviour and back-power isolation before any connection. Never present raw HX711 DAT as seat.

**A pulse cannot retract a decision.** The [integration test](test_seat.py) explicitly calls [Transport.stop](../../firmware/transport_control.py) on an adapter fault, including loss after a good pulse. This independent fault path does not exist on the pulse wire. A future implementation needs supervised freshness, loss of validity causing an immediate hold, independent cutoff, continuous pocket fit and previous-stack clearance at P0.5/P0.6, and a separate way to verify both corners through occlusion. Never force those inputs true. The standalone VALID level cannot detect a frozen processor.

## Reproduce checks

```sh
python3 -m unittest electronics.seat.test_seat
python3 -m electronics.seat.draw
# With CadQuery installed in the selected environment
python3 electronics/seat/rig.py
```

The Linux suite compiles the actual C classifier with a C11 compiler. It varies gain sign, sample phase, rate and existing stack, injects noise, drift, stale, duplicate, missing, saturated and frozen data, checks optical ordering and late loss, then passes synthetic signals to the transport model. Only the single-sheet trace completes. Doubles, removal and a disconnected pulse hold the controller. Both recording and trial images cross-compiled for RP2040. No hardware was flashed or measured.
