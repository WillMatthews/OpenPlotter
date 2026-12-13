# Test the top pickup before building the whole feeder

![Pressure spring, balance fixture and overlap of the lip with the stack rest](pick.svg)

**Try one spring on the bench first.** This is an optional, unbuilt change to the [A4 magazine](../../docs/feeder.md). The current [feeder CAD](../feeder.py) positions a loose platen, while the [turn calculation](../../docs/feed-physics.md) assumes 0.45 N pushing the stack forward. The round portion of the pickup tyre only just reaches the front datum. A slightly small wheel could turn without ever carrying that load. Also the datum ends at Z123 and the rest begins at Z120. Their nominal 0.14 mm horizontal offset leaves a 3 mm vertical opening, so the two parts cannot gauge thickness together.

This trial replaces the platen with two independent steel leaves and gives the lip and rest 0.5 mm of vertical overlap. The pressure shoes press through the paper against the datum either side of each tyre window while the flat faces the pack. The round tread then displaces the paper **0.20 mm** away from the datum to take up the spring force. The pack can rock about its bottom edge. Check that it actually does, because a flexible sheet can bow into the window or hang up on the retainer. No extra motor, shaft bearings, wiring or wall depth. Keep the original separator pads, driven transfer and independent double-sheet detection.

## Start with the balance fixture

[Balance STEP](balance.step) shows the one-sheet setting. Print two [feet](foot.stl), one [anvil](anvil.stl) and one set of [wedge](wedge.stl), [clamp](clamp.stl) and [shoe](shoe.stl). Use stiff prints with solid material around the pilots. Smooth the entire shoe crown and ease the edges without flattening the radius. A seam, glue ridge or exposed metal edge can scuff the last sheet.

1. Use a flat aluminium offcut 50 × 122 × 2 mm. Measure along its length from the free end, with X across the width from centre. Drill Ø3.4 through at X ±19, distances 85 and 115 for the feet, and at X ±10.5, distance 102 for the clamp. Tap the printed feet M3 from the top, fit four M3 × 12 screws and turn one foot 180° on the bench so both flanges face out. Fasten the feet to a low, level bench. Leave the free end over the scale.
2. Use two straight, deburred **12.7 × 0.30 mm** spring strips, approximately 99.2 mm long, one per wheel. [Moore & Wright 126M030](https://www.bowersgroup.co.uk/products/moore-and-wright-feeler-strip-126m-series) lists one 300 mm strip at £6.60, enough for both. This establishes dimensions and indicative cost only. Confirm temper and spring suitability with the supplier, or arrange to have [1.1274 hardened spring steel gauge stock](https://www.shimstock.co.uk/products/0-30mm-feeler-gauge-stock-roll-cs) cut to size. The latter is listed at £9 for 5 m before delivery. Keep sharp edges covered and restrain the leaf when loosening the clamp. No drilling or permanent bending of the strip.
3. Weigh the bare strip and then the bonded assembly. Centre the 34 × 13 mm R12 shoe across the blade, crown outwards, 7 mm from the free end. Allow 0.20 mm for a thin uniform bond between shoe and steel. Use an adhesive compatible with both materials and let it cure fully. Mark 85 mm from the free end. Clamp at the mark, with 14 mm gripped and the shallow wedge against the plate. The strip tilts **toward the scale** by 5.80°. Use two M3 × 12 countersunk screws and locking nuts, seated evenly. Inspect for cracked prints, proud heads, blade movement and bond lift.
4. The CAD balance envelope is 76 × 94 with its pan 26 mm above the bench. Use a verified 0.1 g or finer balance and adapt the height with hard shims. Centre the loose 22 × 20 × 4.1 anvil under the crown, 17 mm from the coupon's free end. Tare the anvil and any foil **with the shoe clear**. Lower the fixture onto its stops, clamp the feet and verify the actual loaded gap between the underside of the plate and anvil top. Target **8.90 mm** for one sheet, **8.00 mm** for ten. A removable 0.90 mm shim on the anvil changes between them. Check to ±0.05 mm, including scale travel and flex. Confirm no foot touches the balance.
5. Record the settled reading at each step after five seconds. Run one, ten, one three times on each spring. Tare correctly after every shim change. Weigh before and after reseating the clamp. If the measurement depends on clamp tightening, correct the seating before changing spring geometry. Recheck after a night loaded to ten sheets. Mark a witness line to reveal sliding in the clamp.

Use [model.py](model.py) to remove the downward weight of the shoe and a fraction of the strip. The moving blade mass is about 85/99.2 of the weighed strip. The weighting comes from integrating the beam displacement under a unit tip force. Only the overhang contributes. An illustrative 24.0 g reading with a 1.0 g shoe including glue and 2.5 g moving blade gives **0.215 N**.

```python
from cad.pick_trial.model import corrected_force, screen_pair

force = corrected_force(read_g=24, pad_g=1, blade_g=2.5)
# Example inputs in corrected newtons, replace all six cycles with real readings.
left = [(0.208, 0.242, 0.210)] * 3
right = [(0.214, 0.246, 0.213)] * 3
print(screen_pair(left, right))
```

Provisional acceptance for the **fixture only** is 0.18–0.27 N per shoe, 0.02–0.05 N rise from single to full, ≤0.015 N return difference and repeat spread, ≤0.02 N left/right mismatch. Reject missing readings. Treat measurements too close to a limit to resolve as inconclusive. Match blades by thickness and free length first. A 0.10 mm parallel shim behind a wedge adds only about 0.0036 N and reduces the loading gap by the shim thickness. Recheck clearances after any change. Do not attempt to compensate for an undersize roller by increasing pressure.

## Transfer to the magazine

[Pickup STEP](pickup.step) contains the replacement hardware and reference stock and tyres at full engagement. Use the existing cheek panels, stack rest, front retainer, axle, index cam, stock detector and [pad detector](../../electronics/paper/). Repeat the three station prints for the second side. The following dimensions use the [installed feeder coordinates](../feeder.py), in mm. Y increases toward the wall.

| Part | Operations |
|---|---|
| Backplate | Replace the 301 × 174 × 2 back with flat aluminium at Y249–251, Z120–294. Seat squarely between the cheeks and bond along supported edges. Through holes Ø3.4 at Z222, X ±69.5 and ±90.5. Stand each leaf vertically at X ±80. The steel centre at the clamp exit is Y245.60, Z215. The screws end at Y255.5. |
| Face | Replace the stock datum with 301 × 31.5 × 1.5 aluminium. File and polish two 24 × 20 windows centred at X ±80, Z137. Set the paper side at **Y240.00 at Z119.5**, Y239.80 at Z137, rising to Z151. The slope is 0.2/17.5. The 34 mm shoe spans the opening with 5 mm support either side. |
| Rail | Support the plate across its width with a 301 × 20 × 5 aluminium bar, Y218.3–238.3, Z119.5–124.5. Cut the rear notch X28–46 from Y231 for the optical arm. Fit the plate on a flat jig with a thin gap-filling bond. Allow approximately 0.14–0.20 mm bond line. Bridge the original sensor arm to the plate with 14 × 7 × 0.5 shim stock at X30–44, Z125–132 and adhesive. Preserve the beam. |
| Rail mounting | At both ends, drill along X at Y222 and 233, Z122. Use Ø3.4 clearance through the 5 mm cheeks and Ø2.5 pilots 9 mm deep tapped M3 in the bar. Four M3 × 12 socket screws engage about 7 mm. Use a bottom tap, confirm full engagement and lock the alignment after gauging. CAD screw shanks in tapped holes show core diameter. |
| Rest | Keep the original ledge face at Y240.14 starting at Z120. Use smooth, straight stock with a square gauge edge, no protruding glue or burrs. Fixture it against precision shim stock before bonding to the supported back and sides. Do not use a printed edge to set the final gap. |

With the D flats parked, slide a **220 × 228 × 1** smooth PET card down the centre behind the stack position to retract the shoes. Ease the entering edge and mark the stop so the lower edge stays at Z124. Place up to ten flat 297 × 210 sheets in front, keep hold of their top edges until aligned and withdraw the card. The card misses the stock beam at X−136. Its top reaches Z352 when seated. To clear the Z171 front bar allow at least 171 + 228 + 17 = **416 mm above the shelf** plus fingers. Try 450 mm and confirm reach with a mock-up. The paper top moves about 2.4 mm as the tyres engage. If the loader catches, the first sheet drops, or the shoe marks the pack, stop and revert to manual feed.

## Measurements that decide whether to proceed

Keep drives disconnected and remove drive packages for hand checks. Start with the magazine on a low bench. Do not test above a desk until parts and tools are retained.

1. Measure individual calipers, including thin outliers. At both ends, both tyre tracks and centre, check the loaded throat with strips from the ream. One must slide without catching and two must stop without forcing. Repeat across the width with whole sheets. Check the gap under both spring loads, then after repeated assembly. A 0.10 mm page with a ±0.01 mm setting error has just **0.030 mm** spare at the minimum gap. The widest mouth is 0.146 mm nominal. A 0.05 mm shift can block a single sheet. Reject an inconsistent gap, burr, curl or rearward migration of the bottom edge. Never use a passing gauge alone as double-feed evidence.
2. Mark the tyres and the top corners of two sacrificial sheets. With one and ten sheets, hold parked for a minute. There should be no drop. Slowly turn the common shaft through one cycle. Verify the contact transfer on **each** side using a narrow strip at the window edge, free when the tyre has taken over and held when parked. Check side-to-side advance, slip, crease, marking, actual index angle and clean release. Stop before an empty pickup can rub a shoe. The index switch alone cannot prove sheet motion.
3. Confirm that the leading sheet covers the **14 mm** from rest to separator before the tread lets go. Maintain driven separator overlap as the transfer takes over. Match actual feed per revolution under load and check for compression and buckling through the R29.05 turn. Preserve pad compliance and verify its assumed 2 N separately. A stationary separator is a demanding failure case.
4. Record at least three complete ten-to-one descents, each with sheet number, humidity, gap extremes, phase, left and right advance, pad arrival, transfer arrival, count and marks. Include a last-sheet hold test and a deliberate two-sheet challenge with drives removed. Any miss, double, scrape, buckle, post-release creep or ambiguous sensor result blocks automation. This small trial cannot demonstrate unattended reliability.

## What the calculations establish

The cantilever model uses E = 200 GPa as an assumption, I = width × thickness³ / 12 and 78 mm projected root-to-contact distance. The final 7 mm before contact is treated as rigid under the bonded shoe. The horizontal rate 3EI/(78³ − 7³) is 0.03615 N/mm. The solution accounts for the changing tangent of the R12 crown. Peak predicted root stress is 114 MPa with the loader inserted and ten sheets. Verify the actual steel, clamp concentration, creep and fatigue. CAD uses projected lengths. The calculation omits axial shortening, squeeze, local paper bending and adhesive compliance.

| Sheets | Parked N per side | Feeding N per side | Transfer reserve with separator driving | Reserve if stalled |
|---:|---:|---:|---:|---:|
| 1 | 0.202 | 0.209 | 1.417 N | 0.048 N |
| 10 | 0.234 | 0.241 | 1.395 N | 0.026 N |

The [regression test](test_trial.py) puts twice each station force into [feed_physics.analyse](../feed_physics.py) at 20 mm/s, using parked force for platen drag. Changing only sheet friction from 0.25 to 0.40 drives the ten-sheet stalled reserve to **−0.071 N**. The last sheet slides on the shoe, so measure its friction separately. These friction values are hypothetical.

Other checks intentionally break assumptions. A 0.34 mm strip exceeds the trial force range. Removing the 0.20 mm relief loses contact with 0.08 mm loaded radius loss and 0.04 mm runout. Two 0.075 mm pages may enter a wide throat. At 0.05 static friction on each face, a 4.99 g sheet can descend while parked. Rubber friction 0.40 against 0.33 backing friction fails a separate pickup screen allowing 0.06 N parasitic drag and no gravity assistance. These bounds assume full load transfer and omit any snag. The rail matters too. Under 0.5 N centred on a simply supported 301 mm span, a bare 1.5 mm plate gives about 0.465 mm deflection versus 0.00124 mm for an intact 20 × 5 bar using E = 69 GPa. That comparison omits the cutout, windows, support rotation and bond.

## Reproduce

From the repository root with the CAD environment and the installed electronics STEP assets available, run

```sh
.cad-env/bin/python cad/pick_trial/model.py
.cad-env/bin/python -m unittest cad.pick_trial.test_trial
.cad-env/bin/python cad/pick_trial/fit.py
```

The last command writes two STEP assemblies and five STLs here. It reads back solid counts, checks closed meshes, checks both fixture heights and screens the replacement parts against the [installed electronics and loom](../../electronics/fascia/fit.py), locally drilled cheeks and [pickup switch](../../electronics/limits/fit.py). It samples one and ten sheets parked and engaged, plus ten with the loading card, and checks the optical paths. A separate Ø20 sweep and straight departing sheet test the new fixed parts. Shapes internal to the existing tyre assembly keep their own [tread checks](../treads.py). These are nominal solid checks. Continuous loader insertion, sheet deformation, switch wiring slack and real manufacturing tolerances still need the bench.
