# A weighted exit tube for the hanging pocket

[![Cutaway of the shaft, cups and spacers above a comparison of the minimum pull reserve](trial.svg)](trial.svg)

[Shaft STEP](shaft.step) · [Cup × 2](cup.stl) · [Spacer × 3](spacer.stl) · [Calculated loads](loads.json) · [Original pocket lift](../../docs/pocket-lift.md)

**Try the original shaft first.** Clean the guides and rollers, release cable tension and check that both idlers turn easily. Keep the lighter shaft if it pulls reliably. The weighted version increases normal force at the cost of heavier contact, extra lift torque and greater spindle sag. It is a bench option for an otherwise free-running mechanism. No physical tests have been run.

The new tube has the same external dimensions, hollow ends and removable wheels. The brass core sits 36 mm left of centre to counter the motor. The core and its plastic supports are captive between the original magnet cap and D insert. No exposed springs, extra guard openings or new attachments to the shelf are needed.

## Trial parts

| Item | Quantity | UK listing |
|---|---:|---|
| Ø8 OD × 6 ID brass tube, 500 mm | 1 | [Rapid 17-3691, Reely RE-7083918](https://www.rapidonline.com/reely-re-7083918-brass-tube-rod-8mmx500mm-inside-diameter-6mm-1pc-s-17-3691), £5.57 ex VAT |
| Ø5 solid brass bar, 250 mm | 1 | [Metals4U CZ121](https://www.metals4u.co.uk/materials/brass/brass-round/59921-p), £1.81 inc VAT, listed cut tolerance +0 to +3 mm |
| Printed locating pieces | 5 | Two cups and three spacers, supplied upright |

About **£8.49 for both lengths** at 20% VAT, before delivery and printing, based on listings checked 13 December 2026. This replaces the aluminium exit tube. Confirm stock, straightness, diameter and fit first. The [CW614N material sheet](https://static-content.cromwell.co.uk/pdfs/s/Medusa_Attachments/IND/473/CW614N%20CZ121%20Brass%20Bar%20Specification.pdf#page=1) lists 8.47 g/cm³ and 2.5–3.5% lead. Request a finished deburred core and leave it enclosed. Adapt the printed spacer to the delivered length. Prefer lead-free stock where available and weigh the delivered parts. The tube listing does not establish alloy, shaft finish or bearing tolerance.

## Assemble off the machine

1. Prepare a straight 358 mm tube, with clean square ends. Confirm the Ø8 bushes slide freely over the full intended bearing surfaces, the Ø5.85 insert stems fit and the internal bore is free of burrs. Check for runout before adding weight. Trial the printed fits in the offcut.
2. Print the cups opening upwards. Each has a Ø5.1 × 4 socket, a **0.40 mm wall** around the bar and a Ø5.9 outside. Verify that the slicer prints a continuous wall. Print the Ø5.85 spacers upright. Reject cracked rims, resistance, excessive side play or loose debris. Nothing inside may scrape, seize or rattle as it rotates.
3. First dry-fit the [magnet cap](../../docs/feedback.md) at the left and measure its insertion depth, nominally 8 mm. The [drive insert](../../docs/auxiliary.md) goes 11 mm into the right. From the right, slide in the two opposing cups already seated on the bar, then the three hollow spacers. Each cup adds 9.5 mm beyond the bar end. The core runs from X−161 to X+89 before taking up end float. **All three spacers go at the motor end.**
4. Measure the actual axial stack. The nominal 339 mm between plugs holds 250 + 19 + 69 = 338 mm, leaving 1 mm total internal float. To preserve that allowance, set the last spacer's Z length in the slicer to the measured distance between seated plugs minus the assembled bar with cups, the first two spacers and 1 mm. A 253 mm bar with otherwise nominal parts needs a **20 mm** last spacer. Verify that the end fittings seat independently, without preload or hammering. Check end retention and adhesive compatibility on an offcut. Reject plug movement, noise or vibration. The core adds no structural strength in the calculations.
5. Follow the [assisted assembly](../../docs/assisted.md#assemble-the-exit-by-hand). Feed the bare tube through the bushes, wheels and collars before finally retaining the plugs. Contain the internal stack while threading. Keep adhesive off bearings and tread surfaces. Check the original **external** 0.15 mm end float per side independently of the internal allowance. Check encoder signal and free rotation again. Leave the original shaft available for comparison. Clean the accessible rings as before. Support the roller before removing the pin or servicing the drive.

## What changes under load

The [calculation](load.py) uses the pocket slides and the [existing exit model](../exit_load.py). The moving assembly rises from 69.66 to **158.93 g** with the weight. The calculated centre of mass moves from X+15.63 to X−1.57. Empty brass alone leaves the weaker wheel short by 0.019 N in the binding case.

| Case | Normal force L / R, N | Pull reserve L / R, N | Peak lift, N mm |
|---|---:|---:|---:|
| Free slides | 0.748 / 0.731 | +0.249 / +0.242 | 7.04 |
| Binding slides | 0.568 / 0.551 | +0.047 / +0.042 | 11.18 |
| Light sensor and heavy motor | 0.611 / 0.738 | +0.072 / +0.104 | 7.51 |
| Binding and unequal masses | 0.491 / 0.618 | +0.027 / +0.059 | 11.13 |
| Same, tight idlers | 0.491 / 0.618 | **−0.013** / +0.019 | 11.13 |

Reserve per wheel is friction coefficient × remaining normal force, less idler resistance and half the page demand. The model assumes 80 gsm A4 at 200 mm/s². Free, binding and unequal cases use the [original losses and friction](../../docs/assisted.md#check-contact-before-driving). The combined case uses 4 g at X−183, 15 g at X195, 0.22 N slider loss per side, friction 0.25 and 0.15 N page drag. It needs **0.382 N per wheel** with 0.02 N resistance at each idler. Only 0.027 N extra drag on the left would consume the calculated reserve. Raising idler drag to 0.06 N each fails. Extra torque cannot recover lost friction. The calculation assumes equal demand at the two edges. Measure asymmetric drag and test the actual combination of paper, tyres and alignment.

The brass assumption is 8.5 g/cm³, printed trim 1.15 g/cm³. At 8.3 g/cm³ for both metal pieces, the combined left reserve drops to 0.024 N. The tube, core and spacers add about 0.018 N mm of acceleration torque over aluminium at the assumed acceleration. The binding page and idlers require 1.53 N mm at the roller before shaft inertia, bearing and gearbox losses. At the lift's 7 mm pin radius, 11.18 N mm amounts to about 1.60 N tangentially under quasi-static loading. This does not rate the pin, guard, shaft bond or end stops. Keep positive support and control the descent.

The [external actuator fixture](../../docs/actuators.md) model gives **700 ms** for 180° and **1,260 ms** at 55% speed and torque. The slow case exceeds the 1,200 ms deadline. Use separate tests for the manual pin and the drive dog. Never engage both. Independent position evidence and loaded timing are still required. Do not run an unattended batch.

## Fit, marking and test record

* [Geometry](fit.py) checks the six internal solids against each other and the hanging shelf in registered, handoff, drawing and eject positions. The eject pose omits the released sheet. The STEP shows the raised shaft at machine coordinates. Hide the original exit shaft when overlaying. The local control check uses both manual lock positions and the actuator at five angles. The shaft exterior, magnet and D interface have unchanged dimensions. The exit sensor, bracket and sight window use the [optical allowances](../../electronics/paper/). The rigid gap to the sensor is 5.95 mm raised and **0.95 mm down**.
* At zero slider loss the simply supported Ø4 steel spindle sags about **0.219 mm** centrally and 0.057 mm at the idlers. The model uses E = 200 GPa for steel and 100 GPa for the brass tube. It includes the lower spacers, sleeves and solid steel idler envelopes. The upper tube rests on the two tyres and carries the bar at its cups. Upper bending and idler settlement reduce predicted sensor clearance to about **0.886 mm**. The 0.6 mm free cam travel must accommodate settlement, tread compression, manufacturing variation and runout. Confirm actual gaps over a full revolution. Deflection, adhesive strength, wire drag, assembly tolerances and continuous motion have no physical qualification.
* The 10 mm tread envelopes centred at X±140 start at |X|135. The centred 260 mm drawing leaves **5 mm** between the outermost pen centreline and the inner edge of this envelope. Deduct half the wet stroke width, lateral registration error, side play and skew. Preserve an uninked wheel path. Under free slides, the left load becomes about 2.84 times the original. Contact stress depends on rubber compression and the number of rings sharing the load. A dry sheet can still emboss. Test each paper grade with a dense border, a blank following page and different dry intervals. Reject gloss tracks, dents, colour transfer, rubbing at the sensor or a hanging tail.
* With power isolated, check both slides settle unassisted and the mechanism remains clear over the whole stroke. With the shaft restrained against rotation, pull separate equal paper strips at a steady speed, measuring the running force on each side while the idlers turn. A locked-shaft pull measures tyre friction **plus** idler resistance, whereas driven feed has tyre friction **minus** idler resistance. Estimate each idler’s drag separately under the same normal load with a freely rolling reference wheel of known resistance. Subtract twice the measured idler drag from the locked-shaft pull before comparing with half the separately measured page demand, including acceleration. Confirm by measuring actual driven pull in a guarded fixture before relying on the estimate. Repeat after lifting, with leads attached and at several wheel angles. Log shaft mass, left/right contact forces, strip pulls, full page drag, clearances, paper, pen, dry interval, skew and marks for both shafts. Stop if either end has no repeatable reserve or the drive leaves marks. Recheck the reflective sensor on blank and dense plots before powered trials.

## Reproduce

Run in the combined CAD and simulation environment from the repository root.

```sh
python cad/exit_trial/fit.py
python cad/exit_trial/load.py
python cad/exit_trial/drawing.py
python -m unittest cad.exit_trial.test_trial
```
