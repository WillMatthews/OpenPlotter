# Do both exit tyres grip?

**Leave the motor disconnected.** Put one dry strip of the intended paper under each tyre. Compare how freely each strip moves with the lift up and down. If either still slips freely with the other gripped, stop. The [exit switch](../../electronics/limits/README.md#roller-lifts) only sees the motor end. In the nominal model it can close with **0.23 mm of air above a 0.10 mm sheet**. The opposite slide could also be stuck.

[Print the three A4 bench cards](bench.pdf) · [Calculator](grip.py) · [Example readings](examples.csv) · [Pocket exit assembly](../pocket-lift.md)

![Pull two independent coupons and measure the rolling resistance of the lower wheel](grip.svg)

This is an unbuilt bench method for the hanging pocket. The first check uses only a cut sheet, ruler and pencil. The quantitative trial adds a light force gauge, flat scrap and a second free roller on a separate stand. It estimates whether to proceed to a guarded, supervised **single-sheet** trial. No signal is overridden and the machine cannot infer grip from this test.

## 1   Two strips before every trial

1. Work on a low bench with the machine clamped, pocket supported and empty. Disconnect all feeds including USB. Support the lift before changing the pin. Use the [manual pin arrangement](../assisted.md) with the actuator dog disengaged. If the powered fixture obstructs the pin, isolate and remove that fixture first. Keep the guard in place. Never push down on a slide to make it pass.
2. Print at actual size, measure the 100 mm line and rotate the template 90° before transferring the outline onto **unprinted** stock. Cut a pair of 14 × 128 mm strips, 128 along the short A4 direction, same face up. Leave the tyre tracks clean. Mark just the side edge 5 and 9 mm from the end that enters the machine. Tiny pencil marks on the visible hub and lower wheel flank help distinguish rolling from sliding. Do not mark the tread.
3. Pin up. From the front, centre strips on X −140 and +140 mm, 8.5 mm inside each edge of a centred landscape A4 sheet. Align the 9 mm marks with the axle at Y −61. The tips now lie at Y −52, clear of the next guide. Aim for ±0.5 mm lateral centring. Keep the tails level with the idler tops at Z 54.3. Confirm free pull up, reseat both strips, lower gently and pin. Wait for both ends to settle. Leave the loom, helper spring and contacts just as they will be used.
4. Pull one tail **straight towards you** through 4 mm until the 5 mm mark reaches the axle. Leave the other strip slack in its nip. Watch the upper tyre stay still and the lower idler turn. A 4 mm stroke turns a Ø16 mm idler about 29°. Lift before resetting. Repeat on the other side, alternating which goes first. Compare with the raised state again. If desired, read continuity on the **unplugged switch harness** J9 pins 1 and 3. Test the actual contacts only with the harness separated from the board.
5. Reject any free side, dragging raised strip, stalled or skidding idler, rough spot, similar up/down behaviour, visible marking, changed wheel position, or response that depends on tugging a lead. If the shaft turns during a pull, the result includes gearbox effects. Stop and obtain a suitable restraint or use a guarded driven fixture. Do not force the N20 backwards. Keep fingers clear of the nip and remove scraps only with the lift supported.

The quickest check distinguishes free passage from resistance. **Resistance alone can be misleading.** An idler with a tight bore increases hand pull yet leaves less grip for delivery. Run the checks below at commissioning, after service or changes in stock, and whenever grip is doubtful.

## 2   Calibrate a light pull gauge

![A cantilever gauge under gravity calibration and in plan view while pulling paper](gauge.svg)

Use an available low-range force gauge if possible. For a scrap-built comparator, clamp the first 20 mm of a 20 × 65 mm flat springy plastic strip between two stiff offcuts. Try a 0.5 mm packaging sheet. Fasten fine thread across its width at the 40 mm free-length mark, leaving 5 mm at the tip. Mount the printed mm scale on a stiff arm fixed to the handle, clear of the moving tip. Read the thread position from square on. The scale measures **deflection**. Different plastics and thicknesses need their own calibration.

* Clamp the handle with the leaf horizontal and its broad face up. Hang a tiny bag from the thread over a tray. Weigh the **complete** hanging load, including the bag and thread. Using [standard gravity](https://physics.nist.gov/cuu/pdf/adopted_1998.pdf#page=1), one gram applies 9.80665 mN. A [modern UK 5p](https://www.royalmint.com/discover/uk-coins/coin-design-and-specifications/five-pence-coin/) nominally adds 3.25 g or 31.9 mN. Coins help check scale. Weigh finer increments for actual readings, especially below 3 g. Never hang a mass directly over the idler. The bend would change the wheel load and wrap angle.
* Zero unloaded. Record rising and falling readings at several loads spanning the expected range, repeat three times and check intermediate masses. For aluminium try 0–20 g initially. The weighted tube may require a stiffer leaf and a wider range. Reject rubbing, twist, permanent set, ambiguous readings, creep, slow response and any excursion outside calibration. Stay within about 10 mm deflection, adjust stiffness and recalibrate as necessary.
* Rotate the tool around the leaf axis for a level pull and zero afresh. Allow for the change of gravity on the leaf, tail and thread. Cross-check against a second gauge in the actual orientation if available. Use a light taped thread tab out at the strip tail. Keep both the strip and the line horizontal within 1° and centred. At 150 mN even 1° creates 2.6 mN vertical force. Check both small positive and negative slopes and include the spread. Do not pull across an edge.
* Bound the **one-reading error** in gram equivalents. Include mass uncertainty, zero return, interpolation, loading versus unloading, repeat spread, orientation, alignment, dynamic response and resolution. Use enclosing calibration points or a verified interpolation. Add the bounds conservatively. For example ±0.10 g weighing, ±0.25 g reading and ±0.15 g other errors already total ±0.50 g. The 3.25 g coin interval on its own cannot resolve a ±0.2 g result. Treat an unbounded error as inconclusive.

Use a helper or slow-motion phone video to watch the scale, marks and wheel rotation together. Take the **running** reading through the middle 2 mm, excluding breakaway and braking. Start slowly, for example 2 mm/s over this interval gives one second to read. Match the speed between tests. The nominal 20 mm/s would give 0.1 s, requiring validated dynamic response. Use a level roller to support long tails at both settings. Take the lowest closed reading and highest open reading. Repeat after at least three independent closures per side, and at multiple accessible tread and idler phases. Record phase on the card. Only re-index when the mechanism can be turned without driving the gearbox backwards. One sampled sector leaves the rest untested.

## 3   Separate rolling drag from grip

Use the second card to mark out a **14 × 140 mm** stiff, straight runner. A narrow metal rule or flat rigid offcut with the same paper fixed smoothly underneath can work. Deburr it. Keep the finished thickness at most 2 mm. Keep adhesive away from the wheel tracks. Test with the upper shaft **pinned up** throughout.

* Support the rear on the actual lower wheel. Set the 0 mark over its axle. Support the front on a freely turning roller, centred **100 mm forward** at Y −161, with the same tangent height. A spare Ø16 roller on a smooth fixed axle in a clamped scrap fork works. Use an independent stand. Check level and both rollers for free turning. The same roller can support the strips.
* Secure a compact weight centrally over the +36 mm mark, within 20 mm across, 20 along and 60 high including retention. Prefer a short solid load to a loose stack. Use a catch tray. Weigh the entire moving assembly and find its balance point on a narrow edge off the machine. Include runner, paper, weight, retention and attachment. Reject tipping, sag, shifted load, sliding at either roller or contact with guards. Pull at the support plane with a light thread.
* Let **M** be total grams and **d** the measured balance point forward of the exit axle at the start. Static moments give exit reaction in mN as **9.80665 M × (1 − (d + travel)/100)**. This assumes a level runner with no extra vertical force or acceleration. Use actual dimensions. A 60 g runner balanced at +40 mm applies 353 mN initially and 330 mN at 4 mm. A 46 g runner at the same balance spans 271 to 253 mN. One mm balance error at 60 g changes the estimate by 5.9 mN. Include actual spacing, pull height, support heights and mass errors.
* Sweep the credible wheel load range and record the **largest** running force at either side's relevant loads and phases. Test the installed idler on each side separately. The [detector and spring study](../../electronics/limits/README.md#roller-lifts) predicts 261 and 349 mN on aluminium with helper and maximum detector force. A lighter switch can increase the right load substantially. The [brass option](../../cad/exit_trial/) changes both reactions. Verify the range on the build. If a safe, stable runner cannot bracket it, obtain a suitable fixture. The force includes the extra support's drag. Leaving that term in penalises the estimate. Never subtract an assumed bearing loss to turn a rejection into a pass.

Keep speed steady. Accelerating the 60 g tool at 200 mm/s² adds 12 mN, comparable to the decision margin. Speed changes can also understate rolling loss. Reject inconsistent strokes. The runner is a proxy for the driven contact. The paper backing stiffness, direction, local deformation and actual normal forces can differ.

## 4   Decide from the weaker edge

While pulling with the upper tyre stationary, the tread and idler both oppose the hand. During delivery the tread drives and the idler opposes it. Subtract rolling drag **twice**, as in the [weighted exit analysis](../../cad/exit_trial/README.md#fit-marking-and-test-record).

1. Lower estimate of useful pull per side = minimum closed pull − maximum raised baseline − 2 × maximum loaded runner pull. Subtract the reading error from the first value and add it to both opposing values. Each extra ±1 g costs about **39 mN** of estimated margin. The calculator also projects the closed force through 1°.
2. Subtract the worst plausible edge share of page drag plus acceleration. A4 at 80 g/m² weighs 4.99 g, so 200 mm/s² adds 1.00 mN. The [original 60 mN page drag](../pocket-lift.md#check-the-real-load-before-powering-the-shaft) is a model input. Check separately with the drive lifted and grits released over the actual transfer travel. Include the guides, stock, maximum pocket fill and wiring. A hanging sheet can assist a hand pull by up to its weight, about 49 mN. Add that bound if the assistance is unknown. Never count it as guaranteed help. Include uncertainty in the page figure. Leaving unloaded idler drag in that figure is conservative.
3. The examples independently allow up to 60% of total demand at **either** edge. Use 100% if distribution is unknown. Demand must include any unmodelled speed, direction and path differences. Require repeatable margin above a provisional **10 mN per edge** after all allowances. This is a screening choice, with no measured reliability attached.

| Synthetic case | Left / right margin | Decision |
|---|---:|---|
| Closed 12 / 15 g, raised 0.4 g, rolling 2.4 g, ±0.2 g error, 60 mN page drag | +22 / +52 mN | Candidate for supervised testing |
| Right closed 0.5 g although E_DOWN indicates | +22 / −90 mN | No reliable right contact |
| Left rises to 15 g closed but rolling rises to 6.5 g | −29 / +52 mN | Tight idler |
| Error increases to ±1 g | −9 / +20 mN | Insufficient resolution |
| Page drag increases to 150 mN | −32 / −2 mN | Neither side meets demand |

Use [examples.csv](examples.csv) as a **format**. Replace all example rows. For each setup and side enter the minimum running closed pull, maximum open pull, maximum loaded roller pull and error in gram equivalents. Repeated rows within one case and side combine the smallest closed reading with the largest of every adverse term. Set the full page drag in mN and the edge share. Each case needs both sides. Missing observations, invalid geometry or uncertain calibration always block progression even if arithmetic is favourable.

Remove all test fixtures and loose material. Inspect both slides, bushings, tyre rings, retention, loom and switch force. Fix binding before adding weight. Repeat after each change. A favourable result still needs [guarded driven pull, skew and complete handoff checks](../pocket-lift.md#commission-the-handoff) at working speed with real paper. A hand pull cannot establish motor torque, dynamic slip, reliable unloading or automatic restart behaviour.

## Reproduce

From this directory use Python 3 for the estimates and tests. The drawing generator uses ReportLab. The optional fit check uses the repository CAD and simulation dependencies.

```sh
python grip.py
python grip.py my-readings.csv
python -m unittest test_grip
python drawing.py
python fit.py
```

[Fit check](fit.py) uses the nominal pocket, exit covers, switches and local detector. It sweeps the full 4 mm by taking the union of the translated rectangular envelopes. The 0.10 mm strip touches all three tyre rings and the idler when seated. At the nominal switch threshold the ring clearance is 0.23 mm on the parallel shaft. With the lift raised, both 2 mm runners clear the guide rollers by approximately 2.00 mm. The +36 mm ballast location gives 5.0 mm to each guard over the stroke. Moving it back to +30 mm would overlap the guard by 1 mm. Actual paper, roller compliance, assembly tolerances, loose wires, support stand, clips, finger access and the operator's pull tool need independent inspection.
