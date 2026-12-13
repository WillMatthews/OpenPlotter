# Hand feed · 350 mm beam

[Get the complete Rail 350 kit with lever and screen](../fitted/) · Includes the matching assembly guide, print beds and cost sheets for either cabinet.

**Before printing the sides and cheeks**, choose how to load paper. For a closed front use the [paired release lever and pusher](../hand_lever/). The basic bench build needs access to both pinch arms with the cover off. The assembly book shows the basic version. [Five cut panels](../panels/rail350/) save about 49 hours of printing. A [smoked front screen](../visor/) fits either shell.

[Download the 17-page A4 build book](assembly.pdf) · Six illustrated sheets, two base templates, eight print maps and a parts checklist. Verify both scale bars on the timber page before marking.

[Buying checklist and partial costs](../../docs/hand-order/) · [Power and lead options](../../docs/hand-order/power.md)

[Installed STEP and timber parts](rail350.zip) · [44 prints on eight beds](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/rail350.zip) · [Bed maps](../printset/rail350.pdf) · [Print manifest](../printset/rail350.csv) · [Full-size base templates](../manual/base.pdf)

![Hand-fed rail machine with a removable face, raised glass and the actual servo loop](rail350.png)

**A prototype for a first full machine.** Validate a matched wheel pair on the [small jig](../../docs/jig.md) first. The render shows the assembled CAD with illustrative ink and markings. This version takes landscape A4 by hand, with 260 × 195 mm usable, a 10 mm pen, both grit wheels on one shaft, a 3:1 reduction, MGN12H on a 350 mm beam, a positional FS90 and an MKS DLC32 V2.1. It has no magazine, tray, front buttons or automatic loading. Use a restrained low bench while testing. Allow space in front for paper, above for the pen and below for service screws.

## Choose one set of parts

The STEP archive contains the registered assembly, base, deck and revised front timber. The **3MF archive is complete for this version**. Do not add separate hand, square, glazing, controller or wire beds. The [PrusaSlicer comparison](../printset/usage-rail350.csv) estimates 746.14 g including supports and 75 h 6 min on a 256 mm square bed. That is £14.92 at £20/kg, before failed prints or electricity. Review the [slicer settings](../printset/README.md#what-the-checks-cover) and check actual travel limits before printing. A machine with a 220 mm bed cannot print these sides as laid out.

| Stage | Work and checks |
|---|---|
| 1 · Bare drive | Use the [base markings](../manual/#mark-the-base), including the two adjustable clevises. Dry fit both bearing seats and both wheels. Prove the [200-return test](../../docs/measurements.md) on real A4 before printing the cabinet. |
| 2 · Frame | Install the [rail and belt](../../docs/motion.md), using the two identical stands and the separate motor and idler shelves. Fit the [contact switch](../hand_home/) to the upper beam slot before closing the ends. Use the [DLC32 sled](../../docs/electrics.md). Follow the new front details below. |
| 3 · Pen | Replace the strapped carriage with the [FS90 seat](../../docs/pen-drive.md). Tap the ears and belt fittings on the bench. This version needs the reversed pulse trial. Verify with the servo horn and pen removed. The tip must float freely in the down position. |
| 4 · Body | Fit the [raised glazing](../glazing/) using the **bored right lip** supplied here and the plain left lip. Use the 357 × 99 × 3 rear pane. Omit the narrow storage strip with the upright installed. Fit the two notched roof halves, verify the [key fit](../square/), then remove both keys. |
| 5 · Prove | Confirm the physical switch, 2 mm pull-off, overtravel, emergency interruption, servo power, travel, clearance and pressure separately. Check [commissioning](../../firmware/) and [drying](../../host/ink/) before attempting a full plot. |

## Service from the front

The two new faces each combine the apron, throat, end and upper trim. The 312 × 7 slot must stay straight and free of glue, burrs and warping. Bond only to the removable wood using three 30 × 34 × 1 pads at X −70, 0, +100 and Z23. Bridge the middle of the lower joint. Trial fit the 0.4 mm centre seam and check the upper edges stay flush without contacting the carriage. **Leave both faces free of the fixed shell, sill and deck.** Ease the outer edges to a sliding fit. Check deflection and snagging at both ends of the paper stroke.

Keep the [left vent notch](../../docs/electrics.md) and also remove **20 mm from the right end over the bottom 18 mm**, all the way through the 12 mm thickness. Use the included `riser_-30.step`. X is measured right from the machine centre, Y towards the wall from the shaft, Z from the top of the base. The right notch starts at X128. It allows the front to slide past the supply and signal branch.

Isolate power including USB. Remove the sheet and keys. Support the unit, release the three riser screws from below, hold the timber and pull the whole face forward 40 mm. Keep hands off the upper strips. Unplug and park the leads before removing the four sled screws and pulling the sled forward 160 mm. The nominal path leaves 4 mm at the parked DC plug and 8.4 mm at the shaft. Check the actual plug, slack, ties and tool access. Avoid any strain on the moving loop.

## Fit the short return

![The right-hand servo power return with the front, trim and buttons hidden](return.png)

The fixed guide and lower clamp now print into the sill. Use the [moving mast, rack, tab, both caps and strap instructions](../pen_wire/#check-before-printing) through the lower clamp. Both legs of the flexible loop leave to the left. The two 11 mm lands are outside the 233.69 mm rolling length. Keep the wires free to slide on their backing. Set the stock plug and pigtail on the moving upright, clear of the window.

1. From the lower clamp route the gathered wires **right** at Y−29 Z102. Use soft flat lacing through the two slots at X70 and 145. The channel floor drops to Z99.85 for a 3.8 mm bundle. A first flat-strip channel fouled the round bundle. Check the revised 0.25 mm floor allowance and smooth the entrances.
2. Turn down at X193 with a nominal R6 static bend. Sleeve the Ø8 vertical passage in the right lip. Check against the belt, right arm and window tabs. This replaces the long left-hand return to the custom Motion controller.
3. The inside of the right wall carries a slotted mounting plate. Reserve 33 × 16 × 5.7 mm for the [Waveshare board-only regulator](https://www.waveshare.com/wiki/DC5-36-TO-DC3V3-5) and 2 mm behind it for insulation and trimmed joints. Orient the output up. Trial flat lacing through the four holes and a separate insulating support. Keep the switching components clear. Confirm terminal access, heat, electrical isolation and restraint on the actual module before installing it. The STEP uses rectangular envelopes.
4. Take the protected low-voltage supply and PWM branch past the right clevis on the face side. At Z9.5 the centreline is Y−33.75. A Ø3.8 bundle has only 0.35 mm nominal space each side. Turn at X136 towards the wall through the new notch. Retain the branch to the base clear of the moving face. The model stops in the loom space at X98 Y12. Final connections, fusing, strain relief and the separate disconnect still require layout on real parts. Follow the [DLC32 pin map](../../firmware/). Keep regulator output off the controller supply. Verify common ground.
5. The centreline uses 110 mm on the moving upright, 234 mm of flex and 220 mm from the lower clamp to the module, plus the 200 mm factory lead. Allow tails and verify with cord before cutting. For a 650 mm extension at 0.060 Ω/m per power conductor, 0.15 Ω/m stock and 0.08 Ω contacts, 5.00 V at the board gives **4.826 V** at 0.8 A. A 50 mV drop at source would put this below 4.8 V. Measure under load at the moving servo. Reject any dip below its specification, rubbing, loosening, broken strands or hot mounting points. Wire flex life and supply stability are unknown.

## Evidence and reproduction

The assembly passed solid intersection checks at centre with both keys loaded and in one drawing pose. STEP readback counted 192 valid solids. All 44 print volumes matched the corresponding installed geometry within 0.042%. The [audit](audit.py) checks both vertical key pulls, face and sled sweeps, and 186 translation intervals on the lead, seat and adjacent structures. It uses a rigid return, checks selected tool positions and leaves the compliant bend to the [separate model](../pen_wire/). The numbers exclude build tolerances. The paper and regulator are envelopes. The switch trip, warm voltage, retention, paper tracking and actual drawing quality remain unmeasured.

Run from the repository root in the [CAD and simulation environment](../../docs/simulation.md). The mesh cache is local. The last command needs ReportLab and Poppler’s `pdfunite`.

```sh
export PYTHONPATH=cad
python -m hand.export
python -m hand.audit
python cad/printset/changes.py rail350
python cad/printset/slice.py --rail350
blender -b --factory-startup --python-exit-code 1 --python cad/studio.py -- hand
python cad/hand/book.py
```
