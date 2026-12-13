# Ten-sheet top feeder

[Run a dry batch by hand and log failed attempts](../host/commission/) · [Seven-page A4 forms](../host/commission/form.pdf)

![A4 top magazine and enlarged paper path through the turn](hardware/feed.jpg)

The removable magazine holds A4 landscape with **297 mm across the machine**. For the first trials use ten flat sheets of one 80 gsm stock and one pen. Remove finished sheets from the front tray. Retain manual loading for heavy paper, curled sheets and pens that need individual attention.

[Magazine STEP](../cad/out/feeder/feeder.step) · [Printable parts](../cad/out/feeder/) · [Parametric source](../cad/feeder.py) · [Batch rehearsal](../host/BATCH.md)

This is a mechanical layout and test plan. The rollers and three drive packages reserve space. They still need matching to donor hardware. The release linkage, sensors and electronics are outstanding. Leave automatic operation disabled until the feeder and tray have passed physical tests together.

The [spring follower and gate trial](../cad/pick_trial/) adds two adjustable pressure shoes and a real overlap at the throat. The original platen has no defined preload. Check one sheet passes and two are blocked across the full width before operating the picker.

## Reserve space on the shelf

| Measurement | Planning value |
|---|---:|
| Cabinet front to rear of magazine | 292 mm |
| Cabinet width | 418 mm plus left cable access |
| Shelf surface to top of loaded A4 | 347 mm |
| Suggested unobstructed shelf height for loading | 450 mm or more |
| Clear shelf depth to nearest wall rail | 300 mm minimum, 320 mm preferred |

The feet raise the base datum 17 mm above the shelf. The top of the front retainer is at 171 mm above that datum. A fresh stack above this bar needs 171 + 210 + 17 = 398 mm before allowing space for fingers. Slide it down in front of the taller backboard with the pressure plate retracted. The upper shelf must leave room for this action. Check reach with a cardboard mock-up before fixing rail heights. The rear of the unit stays closed around the feed guide. No paper travels towards the wall beyond the magazine. Allow separate space in front for the tray.

## How the feed works

All coordinates are in mm relative to the [drive rig](bench.md). Negative CAD Y is toward the operator.

| Stage | Proposed action | Verification required |
|---|---|---|
| Stack | A moving pressure plate presents the front sheet at Y 240. Set its lower edge on a shimmed rest at Z 120. | Measure a stack and divide by sheet count. The assumed thickness is 0.10. |
| Pick | Two D-shaped tyres at X ±80, Z 137 make one indexed rotation together. Their flats park facing the paper. | One sheet enters the separator. Sense the parked flat and prevent another rotation. |
| Separate | A second pair of tyres at Z 106 pull the first sheet past spring-backed friction pads. | Check for doubles independently. A paper-present signal cannot count two sheets together. |
| Turn | A 29.05 radius centreline turns the leading edge through 90° into a 1.25 channel. It exits above the rear of the existing deck. | No catching on seams, scuffing or excessive curl. |
| Transfer | Lower a linked pair of compliant rollers at Y +145. Match their surface speed to the separator and main drive. | The next station grips before the previous one releases. |
| Register | The leading edge crosses the existing sensor at Y +10. Feed another 22 toward the front, through the grit nip. | Confirm the leading edge at −12 and trailing edge at +198. Lift the transfer shaft 3.2 before plotting. |

The pad-to-grit path is **279.23 mm**, longer than a 210 mm sheet. The transfer divides it into 134.23 and 145 mm spans. Each handover therefore has at least 65 mm of overlap. With a 20 mm tyre the nominal circumference is 62.83 mm. At 20 mm/s start around 19 rpm and calibrate by measuring feed under load. Allow the upstream drive to overrun or slip under controlled pressure during crossover. Two rigid drives with slightly different feeds can buckle a sheet.

For controlled registration use the dual edge readings of two detectors spaced across X, or check both edge marks manually during tests. The current single sensor is a starting reference. The leading edge passes the grit nip **before** the final origin is set. Registration must take place in a dedicated loading state outside ordinary plot movement. The normal plot profile cannot perform this sequence on its own.

The pen line at Y −9 then starts 3 inside the leading edge. Over a 195 stroke the trailing edge reaches Y +3. The sheet clears the rear guide by at least 7.25 throughout the plot. A lowered transfer roller would rub the moving sheet on reversals. Require proof of release before lowering the pen.

## Build a hand-fed test module first

1. Regenerate with `.cad-env/bin/python cad/feeder.py` from the repository root using the [CAD environment](../README.md). Use both replacement back panels in place of the [standard cabinet](enclosure.md) backs. Keep the trimmed deck, rear riser and roof vents unchanged. Print one of each STL. The 248 mm magazine sides leave little room for a brim.
2. Bolt the magazine feet through the base at X ±163 and Y 183 and 198 with four M4 fasteners. The feet pass under the replacement back. Bolt the transfer towers at X ±158.5 and Y 137 and 153. Their 3.2 pilots are for M4 tapping. Check base hardware and the left power harness before drilling.
3. Join each guide pair with the smooth face inside the paper path. Keep the 0.3 centre gap parallel to travel. Support the outboard edges on the magazine sides. Retain one guide with removable clips for jam access. Smooth the lips. The outer exit ends at Y 205.25, with its upper surface 0.05 above the deck. Shim if the leading edge catches. Check the passage with a waste strip before fitting the drives.
4. Use cut stock for the long parts below. Keep the backboard fixed and spring-load the pressure plate from behind. Provide a release tab to pull the plate back for loading. Shim both sides equally for measured sheet width. The nominal 301 span gives 2 clearance per side before shimming.
5. Fit paired tyres to each common axle. Turn by hand first with the drive packages omitted. Adjust the rest and pads using actual stock. The model's 0.14 rest gap is a shim setting between one and two nominal sheet thicknesses. Printer tolerance alone cannot set it reliably. Use an adjustable stop. The pad support and rubber faces in CAD show their nominal contact position. Supply compliance in the hardware.
6. Test a manual lift of the transfer shaft in the two tower slots. It needs even spring pressure, a cross-linked lift, bearings, stops and a release sensor. The lowered CAD sample now reaches Z 64.20 at the axle. A 10 radius tyre touches the upper face of 0.10 stock on the Z 54.10 deck. Leave compliant travel for real preload. A rigid stop at Z 64.40 would leave 0.20 of air. Check the moving motor and wiring for clearance in both positions.

| Loose stock or drive | Nominal dimensions and quantities |
|---|---|
| Backboard and pressure plate | 301 × 174 × 2 and 296 × 149 × 2 |
| Front retainer, datum and separator bridge | 301 × 12 × 3, 301 × 28 × 2 and 301 × 18 × 4 |
| Datum cutouts | 24 × 20 centred at X ±80 and Z 137 |
| Adjustable rest | 301 × 8.86 × 2 nominal. Trim and shim on the bench |
| Axles | Two Ø8 × 316 and one Ø8 × 334 |
| Contact parts | Six Ø20 × 20 faces including two D profiles, two 20 × 15 pads |
| Drive allocation | Three 32 × 14 × 14 envelopes. Couplers, mounts and actual motors pending |

Test the paper path without buying three drives. A salvaged pickup and separator assembly may reduce tuning and cost. Measure the donor's shaft, radius, pad location and feed before changing the CAD. A wider motor, different roll diameter or thick coupler can invalidate the clearance checks.

## Checks and acceptance

See the [transport simulation](transport.md) for timing, skew and release checks, and the [bend and traction study](feed-physics.md) for the pressure and friction trials. Match the pickup to the loaded diameter. A perfectly rigid roller just tangent to the front datum may develop no picking force. Test a compliant tyre that stands slightly proud when unloaded and confirm its normal load with both one and ten sheets.

The generator checks solid validity, intersections against the cabinet, the full pickup rotation envelope, an ideal continuous paper path with transfer down, the loaded stack with transfer raised, both sheet limits and printed mesh closure and bed bounds. This does not simulate buckling, separation friction, motor torque or ink drying.

Commission one, then three, then ten sheets while present. Before each cycle verify empty transport, tray space, single pickup, straight registration and transfer release. Record jams, doubles, skipped sheets and left/right offsets per sheet. Interrupt one trial each for no stock, a blocked path and failure to release. Stop on every fault without automatic retry. For initial acceptance require three complete ten-sheet batches with no feed faults, origin within 0.5 mm, no visible skew, and 30 separate dry pages in the expected order. All tests remain outstanding.
