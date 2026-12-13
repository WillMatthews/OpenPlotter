# Optical X home for OpenPlotter Motion

This option puts a fixed Vishay TCST2103 on the upper 2020 slot. A light shutter rides on the two left MGN12H carriage screws. There is no moving sensor cable, contact force or mechanical switch plunger to bottom out. **Use the active-high profile below with this fork.** The standard profile expects a contact that closes to ground. This option takes the spare local paper connector for LED power. It has no effect on the transport controller's paper sensors.

![Section through the fork, exact Motion harness and physical approach margin](home.svg)

[Carrier STL](carrier.stl) · [Shutter STL](flag.stl) · [STEP overlay at X −132](home.step) · [Model and checks](home.py) · [Profile generator](profile_optical.py)

For the [FS90 trial](../../docs/pen-drive.md), pass the generated Motion YAML as the source for this conversion. The combined settings are only for the custom Motion board.

## Parts and assembly

The [Vishay drawing, p. 5](https://www.vishay.com/docs/81147/tcst2103.pdf#page=5) gives a 3.1 mm slot, 1 mm aperture and two Ø3.3 holes on 19 mm centres. [DigiKey UK, TCST2103-ND](https://www.digikey.co.uk/en/products/detail/vishay-semiconductor-opto-division/TCST2103/2354849) listed £1.37 for one before VAT and delivery. Add the resistor, wire, sleeves, plugs, screws and two prints. Reuse the HOME connector budget and replace any planned contact switch. This is a design for physical qualification.

1. Print both parts in the supplied orientations. Use stiff, opaque black material for the shutter, solid across the blade. Check transmission at **950 nm** with the actual fork. Black appearance alone is insufficient. Clear the carrier's 6.4 × 12 wire opening and check the bridge over it. Chase the two Ø2.5 pilots M3, off the machine. Reject cracks or a web that twists under cable pull.
2. Slide two short M3 nuts into the **upper** slot of the [350 mm beam](../../docs/motion.md). Use nuts at most 11 mm long, matched to the extrusion. Start their centres at X −168 and −154, Y58. Use two M3 socket heads through the 4 mm plate, Ø5.5 × 3 head envelope. Start with M3 × 8 if the channel depth permits secure engagement. Check against the real nut and slot before tightening. The STEP omits the nuts and the shanks inside the solid beam envelope.
3. Fit the fork to the forward web with leads pointing forward and slot opening rearward. The mounting face is Y17. The optical centre is approximately (−160.5, 25.2, 84.1) mm. Fit two M3 × 8 socket screws from the rear at Z74.6 and 93.6 with Ø6.8 × 0.5 washers. Allow about 4.3 mm thread engagement. Assemble and wire the fork off the machine for tool access.
4. At the carriage, replace only the left two block fasteners. The 2 mm shutter flange lies against the plate's front at Y31. Fit two M3 × 10 socket screws each with a 1 mm shim of OD ≤6.6 mm. The 4 mm plate leaves 3 mm engagement in the block. Verify depth on the actual saddle. The STEP uses tapped core envelopes for threads. Fit the blade pointing left. Its edge is 28.5 mm left of the pen axis.
5. Centre the 1.2 mm blade vertically. In the 3.0 mm minimum slot the nominal side gaps are 0.90 mm. Require blade ≤1.30 and combined alignment error including flex ≤0.40 mm, leaving ≥0.45 mm each side. Gauge through the full approach by hand with power disconnected. Check at least 0.4 mm to the raised left pinch arm and window after assembly. The full 8° arm lift leaves only 0.68 mm from the web in the model. Service the arms at centre only.

## Harness change

The [Motion PCB](../motion/design.py) already has R6 10 kΩ to 3.3 V and C4 100 nF to ground on HOME_N. The connector names remain unchanged. Identify the emitter **E** and detector **D** and their positive leads from the case dots and [top view on p. 1](https://www.vishay.com/docs/81147/tcst2103.pdf). Looking from the leads reverses that view.

| Cable label | Motion end | Fork end |
|---|---|---|
| HOME-1 | A.J5.1 ground | D− transistor emitter |
| HOME-2 | A.J5.2 HOME_N, GPIO34 | D+ transistor collector |
| HOME-IR-1 | A.J6.1 ground | E− LED cathode |
| HOME-IR-2 | A.J6.2 3.3 V | 82 Ω 1% ¼ W in series to E+ LED anode |

Leave A.J6.3 empty. This overrides the [standard loom](../loom/) instruction to leave A.J6 unplugged. Reuse XHP-2 at J5 and add one XHP-3 with two SXH-001T-P0.6 contacts at J6. The loom's spare stock covers both. Mark J6 clearly to prevent swapping with UART J9. Use a separate signal/return pair and LED/return pair, e.g. stranded 26 AWG. Put the insulated resistor near the board. Sleeve each solder joint individually. The model reserves four Ø1.6 envelopes from Y17 to Y3 on 2.54 × 7.6 pitch. Secure the tails to the fixed support with slack at the solder joints. Dress left, away from the belt, arm, lid and motor leads. Measure onward routing and service loop on the build. No fixed wire length or full harness clearance is assumed.

At 3.3 V and an assumed 1.25 V LED drop the current is 25 mA. Allow this extra continuous load on the 3.3 V regulator and check heat with the logic running. For 3.25–3.35 V, assumed 1.0–1.6 V drop and ±1% resistance the screen gives 19.9–29.0 mA and under 70 mW resistor loss. Verify 20–29 mA in the installed circuit. The [Vishay limits and test conditions, pp. 2–3](https://www.vishay.com/docs/81147/tcst2103.pdf#page=2) give 0.4 V maximum saturation at 20 mA LED and 1 mA collector at 25 °C. The board pull-up needs under 0.34 mA. Nominal RC is 1 ms, about 1.39 ms from zero to 75% of the rail after full occlusion. The specified 8 µs typical device turn-off uses a different load. Neither figure bounds the entire response.

## Opt-in firmware and bench gates

From the repository root generate a **new file**. Use one route. The second keeps the FS90 trial's pulse choices. Both require OpenPlotter Motion. Do not use on DLC32.

```sh
python3 electronics/home/profile_optical.py motion-optical.yaml

python3 firmware/pen_profile.py motion fs90.yaml
python3 electronics/home/profile_optical.py --source fs90.yaml fs90-optical.yaml
```

The only configuration change from the selected source is `limit_neg_pin: gpio.34:high`. [FluidNC recognises this polarity](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Pins/GPIOPinDetail.cpp#L53-L61). Follow the [Motion commissioning procedure](../../firmware/motion.md), installing the chosen generated file as `config.yaml`. Apply these checks in order.

1. Disconnect all power before continuity checks. Then use logic power only, drives isolated and servo linkage detached. With a clear fork require J5.2 ≤0.4 V and no X indication in `?`. With the actual shutter fully inserted require ≥3.0 V and X asserted. Test with sunlight, lid open and closed, motors switching during the later decoupled test, and after warm-up. An open wire or failed LED can look like a trip. A short to ground or stray IR can hide one. Stop if either state is ambiguous. **Never home starting with the beam blocked.**
2. Hand slide with drives disconnected. Remove the insert, lower both pinch arms and leave out the pen. On a leftward approach set the repeatable electrical trip to physical pen X −132.0 ±0.10 mm. Translate the whole carrier up to ±0.75 along its slot and retighten. Move right if the trip is too far left. If it cannot be set, inspect the blade, light leakage and alignment. CAD centres the geometric edge on the beam. Vishay quotes 0.6 mm typical travel for a 10–90% transition. This gives no repeatability guarantee. Confirm a clear beam at −130 and full blockage at −133 by hand.
3. Verify the drive direction and interruption first with the belt decoupled. Reassemble unpowered. Start near the datum with a clear fork, pen out and drive power cut-off accessible. Use an external displacement gauge or high-speed recording with scale. Require **≤0.50 mm total travel past the static trip** on both approaches, including sensing lag, overshoot and rebound. Repeat at least 20 times cold and warm with different start positions. Require all physical return positions at −130 ±0.10 mm and no lost motion. Confirm full travel to +130 by incremental moves before a drawing. Recheck with a fitted [compatible pen](../../docs/sweep.md) and after any adjustment.
4. Full `$H` assigns Y0 without moving paper. Expect Idle at MPos 2,0,4. The 2 mm pull-off ends at physical X −130. [FluidNC assigns MPos after homing](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Machine/Homing.cpp#L294-L315). [Soft limits](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Limit.cpp#L136-L154) nominally span X2…262, mapping to −130…+130 mm. Keep `hard_limits: false` in this trial. The fork is a datum only and provides no emergency stop or end restraint.

### Approach budget

From the nominal trip to the left CAD check boundary there is 1 mm. Reserving 0.10 for setup and 0.50 for measured travel leaves 0.40 mm. The screening model adds 20 ms latency, constant physical deceleration of 250 mm/s² and one 80-step/mm increment, giving `v × 0.020 + v² / 500 + 0.0125` in mm.

| Condition | Speed | Predicted travel |
|---|---:|---:|
| Seek | 10 mm/s | 0.413 mm |
| Slow approach | 1.5 mm/s | 0.047 mm |
| Normal traverse | 40 mm/s | 4.013 mm, outside margin |

[LimitPin](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Machine/LimitPin.cpp#L53-L75) inhibits stepping during approach. The configured acceleration gives no guarantee of actual deceleration when pulses stop. Either 40 ms latency or 100 mm/s² braking already exceeds the seek allowance. The [300 ms settling delay](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Machine/Homing.cpp#L92-L112) follows stopping. Measure physical motion before relying on this design.

## Model coverage

The [travel check](home.py) uses the [existing conservative lift envelopes](../../docs/sweep.md), screw and washer sizes, the 12 mm reference pen, closed lid with the insert removed and both pinch arms down. It passed 621 interval checks from physical X −133.0 to +130.3, plus 16 against the new stationary hardware over an expanded **relative** range to include ±0.75 mm carrier adjustment. It separately checks the [FS90 seat and mast](../../cad/pen_drive.py) against the fork and shutter. The rolling lead and guide stay in another Y band. A 1 mm wide projected aperture is geometrically 100%, 50% and 0% obscured at −133, −132 and −130 respectively before adjustment.

At centre with the nominal mount, the independent 0–8° arm and 0–85° window sweeps passed 111 and 638 interval checks. These checks cover the core rail and case. Check any optional feeder, arm linkage or cable routing separately. Export checks the two print meshes for closed paired edges and bed placement, then reads back all 17 STEP solids. The overlay contains only the new components, including replacement screws and the four short insulated lead envelopes.

## Reproduce

```sh
python3 electronics/home/test_home.py
python3 electronics/home/home.py --export
python3 ../FluidNC/tools/validate_fluidnc_config.py --no-auto-install --json motion-optical.yaml
```

Tests use PyYAML. The CAD run uses the project's CadQuery environment. Omit `--export` for checks alone. The strict validator needs the [pinned checkout and jsonschema](../../docs/firmware-sim.md). Both generated optical profiles passed schema validation with zero errors and warnings. There has been no powered trial.
