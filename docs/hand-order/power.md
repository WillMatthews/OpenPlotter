# Pen power for the hand-fed trial

[Cable transient simulations](../../electronics/validation/#pen-supply) put the 5 V trial below the pen target on a 10 µs load step. Check both edges before committing to the converter.

**Measure at the moving servo.** The 24 V hand-fed machine budgets a separate 5 V converter. The FS90 has a [4.8 V lower operating point](https://www.pololu.com/product/2818/specs). With a 650 mm one-way extension the trial resistance limit leaves only **26 mV** above that point. A slightly low converter, warm wiring or an extra connector can consume it. No combination here has passed a physical load or endurance test.

[Return to the checklist](README.md) · [FS90 pulse direction and lead](../pen-drive.md) · [Moving geometry](../../cad/hand/model.py) · [Voltage and budget arithmetic](audit.py)

## Trial candidates for a 24 V input

UK prices viewed 13 December 2026. Check dispatch cost, parts actually supplied and terminal clearances. Choose one converter. No alternative below has verified mounting in the WAV envelope.

| Converter | Price before carriage | Board size in mm | Decision |
|---|---:|---|---|
| [Waveshare WAV-29035](https://thepihut.com/collections/voltage-regulators-buck-converters/products/dc-dc-buck-mini-module-3-3v-5v) | £2.80 in both budgets | 33 × 16 × 5.7, board only | [Default 5 V from 6–36 V](https://www.waveshare.com/product/dc5-36-to-dc3v3-5.htm). The other solder setting is 3.3 V. Try on a dummy load first. Reserve insulation, wire bends, solder and retention separately. |
| [Kunkune MP1584EN](https://kunkune.co.uk/shop/dc-to-dc-converters/small-adjustable-power-supply-step-down-module-mp1584en/) | £0.95 | 22 × 17, height unspecified | Adjustable 0.8–20 V, supply 4.5–28 V. Fits the nominal voltage range. The seller cautions against very light loads and the [IC](https://www.monolithicpower.com/en/mp1584.html) has just 4 V operating headroom above 24 V. Idle, startup, ripple, braking peaks and module quality need resolving. No blind substitution. |
| [Pi Hut 104980](https://thepihut.com/products/20w-adjustable-dc-dc-buck-converter-with-digital-display) | £4.70 | 66 × 36 × 12 | Larger external bench alternative, adjustable from 1.25 V. Seller recommends 4–35 V in. Allow room for terminals. Verify with a meter independently of its display. |
| [Pololu 4854](https://thepihut.com/products/4-2-15v-3-3a-fine-adjust-step-down-voltage-regulator-with-adjustable-low-voltage-cutoff-d30v33mascma) | £38.40 | 30.5 × 22.9 × 7.7 | [Fine adjustment 4.2–15 V, 45 V input ceiling](https://www.pololu.com/product/4854/specs). Compact higher-cost trial with adjustable cutoff. Costs £35.60 above the allowance. |

The [DFR1025](https://thepihut.com/products/60w-adjustable-dc-dc-buck-converter-module) from the separate 12 V study accepts **9–15 V only**. Keep it off the hand-fed 24 V bus. The [Lean A1](../lean/controller/) has its own 5 V logic and return connections. Keep these alternatives confined to a separate servo rail on the DLC32 trial. Use its verified logic signal and common ground. Never connect the converter output to another supply output.

For an adjustable prototype, set and verify 5.1 V unloaded and under dummy load with the servo disconnected, then secure adjustment. Check for drift or overshoot and verify the servo voltage range independently. Stop on unstable/no-load behaviour. Keep the fused DC cutoff accessible. Confirm actual bus peaks against **all** installed parts including the [28 V driver modules](../drivetrain.md#controller-compatibility).

## Wire and bend test

[Autowiring 22 AWG thin wall](https://autowiring.co.uk/collections/autowiring/products/0-35mm-thin-wall-single-core-cable-22-awg-7-amps) lists 0.35 mm² plain copper in 12 strands of 0.20 mm, PVC outside diameter ≤1.4 mm and **0.0544 Ω/m at 20 °C**. Length choices start at 5 m and the listing starts at £1.95. Allow £3.90 for separate red and black at that tier plus delivery, subject to variant confirmation. Add a distinct signal colour, crimps, matching plugs, backing and lacing. Count this against the £9 wiring allowance before adding any shortfall. Check crimp barrels accept both 22 AWG copper and the insulation diameter. The [sensor loom](../../electronics/loom/) uses other contacts.

* This is an electrical and size **sample**, with no published dynamic bend radius or cycle life on the listing. Three 1.4 mm wires laid flat on 0.40 mm PET occupy up to 4.2 × 1.8 mm before restraint, within the [5.2 × 2 study](../pen-drive.md#dress-the-lead). Check the actual assembled stack. A 1.70 mm single wire plus the backing already exceeds 2 mm. Never put a terminal, tie head or solder wick in the rolling bend.
* The [flex model](../../sim/pen_lead.py) uses R19 mm. A 0.20 mm strand bent as an individual round wire gives an outer-fibre strain estimate of 0.20/(2 × 19) ≈ 0.53%. R6 mm gives 1.67%. Neither value predicts fatigue life. Keep small turns fixed, allow the wires to slide on the backing, and check for a changing bend radius at both ends of travel.
* If stiffness dominates, [PowerBox Premium 1009/1000](https://nexusmodels.co.uk/products/powerbox-premium-servo-cable-wire-10m-taken-off-the-roll-1009-1000) is a finer-strand candidate at £20.40 for 10 m. The [manufacturer catalogue, p. 90](https://cms.powerbox-systems.com/uploads/Katalog_2024_EN_205cb33fc9.pdf#page=90) gives 3 × 0.35 mm². Confirm individual diameter, measured resistance and cyclic suitability first.
* Mock up the actual length including tails. Log end-to-end resistance with a known test current and voltage taps, then exercise an isolated sample through repeated full travel. Monitor continuity during the bend. As an initial screen inspect after 100 and 1,000 reversals for drift, kinks, tight spots, chafe, broken strands or a pulled connector. Compare at the same temperature. Reject any intermittent reading or permanent damage. A short test cannot establish service life.

## Voltage budget

The [comparison model](../../cad/pen_wire/README.md) suggests a 200 mm stock lead at 0.15 Ω/m per conductor, total contact resistance 0.08 Ω and a test current of 0.8 A. These are trial assumptions. With extension length L in metres and resistance r per metre for each of two power wires, subtract **I × (0.08 + 2 × (0.20 × 0.15 + L × r))** from the actual voltage at the converter output. Include the full moving and stationary lead lengths. The servo input and extension connector both count.

The [right-hand return](../../cad/hand/power.py) gives about 564 mm of extension before dressing. Trial **650 mm** plus the original 200 mm lead. At 0.060 Ω/m and 0.8 A the predicted 5.00 V supply drops to **4.826 V**. At 0.0544 Ω/m that improves to 4.831 V. Measure before cutting. The table checks a longer routing allowance.

| 750 mm extension, Ω/m per wire | 5.00 V, 0.8 A | 5.10 V, 0.8 A | 5.00 V, 1 A |
|---|---:|---:|---:|
| 0.0544 at 20 °C | 4.823 V | 4.923 V | 4.778 V |
| 0.060 trial limit | 4.816 V | 4.916 V | 4.770 V |
| 0.095 earlier flexible-wire assumption | 4.774 V | 4.874 V | 4.718 V |

For 750 mm at 0.060 Ω/m the converter must stay at or above 4.984 V even before adding measurement margin. A 4.95 V output gives 4.766 V. The 1 A column is a stress case. Check minimum and maximum with a scope at both ends under simultaneous motion, reset and pen lifts, cold and warm. Reject any undervoltage, twitch or reset. Revisit the cable, contacts, supply and actual load before operating.
