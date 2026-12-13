# Check both ends of the exit lift

![Two carrier heights and the normally open switches in series on transport J9](series.svg)

[Printable shoe](shoe.stl) · [3MF bed](../../cad/printset/passive.zip) · [Two-strip grip test](../../docs/exit-grip/) · [Left assembly at full lift](left.step) · [140° cam](../../cad/exit_cam/) · [Original end switches](../limits/) · [Transport controller](../transport/)

The right motor can rise while the left cam slips on its rod. This trial adds **one normally open switch in series with the existing upper contact**. The plunger reads the top of the rigid [AS5600 carrier](../../docs/feedback.md) bolted to the passive slide. It never rides on the shaft, magnet or circuit board. There is a nominal **4.02 mm gap when lowered**. The down switch and its spring on the motor side stay as fitted.

Use the [sequence replay](../../cad/exit_cam/sequence.py) to see the failure. With a 60° lag, a single motor-side switch can allow settling with only 1.15 mm of lift on the left. Both upper switches in series withhold that indication. A bypassed switch defeats the check. This is a bench prototype. Keep actuator power isolated during fitting and do not rely on contact closure to prove paper grip, mechanical locking or safe unattended operation.

## Parts

* One Panasonic ESE-11SV1, for example [DigiKey UK P8062S-ND](https://www.digikey.co.uk/en/products/detail/panasonic-electronic-components/ESE-11SV1/137809). The [original nine-switch trial](../limits/) already allowed one spare. Using it brings the fitted count to ten.
* One printed [shoe](shoe.stl) and two M2 × 6 pan heads, maximum Ø3.8 × 1.6 head. There are two blind pilots to drill in the existing [left cam link](../../cad/exit_cam/linkL.stl). No replacement slide, cover, PCB or new connector cavity.
* Two lengths of fine insulated stranded wire. Allow 450 mm each before trimming. Aim for ≤1.2 mm outside diameter each in a Ø2.5 pair envelope. Use compatible offcuts from the [26 AWG loom](../loom/) if they fit. [Alpha 5853](https://uk.farnell.com/alpha-wire/5853-sl005/wire-slt-26awg-7-34awg-30-5m/dp/2812792) at Ø1.02 is a size reference. Check the actual insulation and allowable bend, including strain relief. Add insulating sleeves, low-profile removable retention tape and a means to hold the switch in the shoe.

## Fit the left shoe

![Plan and rear view of the shoe with its mounting pattern](mount.svg)

Coordinates are millimetres in the installed machine. Negative X is left as seen from the front. The cover, front panel, leads and tooling are omitted from the local STEP. The 12 solids include the two M2 thread cores, drilled link, moving parts, shoe and switch envelopes.

1. Isolate all power including USB. Support the roller independently on a low bench. Remove the cover and fascia as needed. Check the [two service bores](../../cad/exit_cam/#parts-and-assembly) with the slides supported at 2.2 mm lift. Withdraw the driver before changing height. Check both cam witness lines.
2. Install the left encoder carrier with both original M3 mounts, then check its top flat for burrs. Measure the actual down and up faces at **X−179 Y−52**. Expected Z is 71.40 down and 76.40 up. Verify 5.00 mm travel independently at each end. Fix lost motion, binding or a loose carrier first. The carrier must remain installed.
3. Print the shoe roof-down as supplied. Its mounting tongue is 1.60 thick. Check the four terminal holes and locating hole against the sample. The [Panasonic drawing, p. 2](https://industrial.panasonic.com/cdbs/www-data/pdf/ATB0000/ATB0000C14.pdf#page=2) gives the mounting pattern. Hand-finish the trial Ø1.15 and Ø1.30 openings if necessary. Mount the switch under the tongue, pin tails up and plunger down. Its long body overhang points towards negative X. Retain it mechanically by the tabs and a small compatible adhesive fillet clear of the moving plunger. Insulate the solder tails separately and keep the complete joint below Z87.92. Check that the body sits flat.
4. Hold the shoe against the outside rear corner of the left guide. The long mounting foot seats at **Y−43**, with its two holes on the broad inboard land. The short return faces X−176.1 with 0.20 nominal clearance. At full rise aim for 7.52 from the carrier flat to the underside of the switch tongue, nominal **Z83.92**. Use a gauge block beside the plunger or a height gauge. Check actual continuity and plunger travel while clamped before marking either hole.
5. Transfer the two centres through the shoe, nominal **X−164.25, Z79.65 and 83.75**. Remove the link and clear moving parts before drilling towards the front (−Y). Finish Ø1.65 pilots to 4.3 cylindrical depth and tap M2. The guide is only 4.7 deep here. Allow for the drill point, finish flat-bottomed where needed and keep the surfaces of the adjacent slide channel intact. Use a depth stop, a bottoming tap and test on a coupon first. Refit with the 2 mm foot and 4 mm nominal thread engagement. Verify screw length and seat gently. Recheck closure after tightening. The shoe can be unscrewed for slide service with the link on the bench.
6. Confirm that the contact lands wholly on the plastic. The 1.27 tip has at least 1.565 nominal edge margin to the rounded transition at the rear of the flat. The CAD test offsets the contact ±0.5 in both X and Y. Verify that slide play, guide wear and fastener clearance do not invalidate this on your build.

## Wire the series pair

Use **board B, J9**, the transport board. Board A J9 is unrelated. This modifies the [LIFT-E tails](../loom/wires.csv) after the plug. Keep the same XHP-3, expander, pull-ups and active-low firmware.

| Pin | Path |
|---|---|
| 1 | Ground to the existing common splice |
| 2 | E_UP to right upper NO contact, then left upper NO contact, then common splice |
| 3 | E_DOWN to the original right lower NO contact, then common splice |

Remove the direct return from the right upper contact to common. Extend the two resulting ends to opposite poles of the new switch. Do **not** leave that return in place or connect either pole to the carrier. Identify the electrically separate terminals with a meter. Use the [Panasonic ratings](https://industrial.panasonic.com/cdbs/www-data/pdf/ATB0000/ATB0000C14.pdf) for this low-current circuit. The 3.3 V / 10 kΩ pull-up gives about 330 µA through the pair, within the 50 µA at 3 V to 10 mA at 5 V resistive range. The switches in series carry the same current. With both open, the voltage division is uncontrolled. Check contact behaviour over repeated cycles.

The model reserves a 394.6 mm path for the two wires together. Run from the left solder joints towards the rear, across behind the slides at Y−41.5 Z88.5 and back to the right joints. The nominal turns are R4.5 in plan and R4 into the right contact. Keep the pair against the underside of the removable exit covers using thin insulating standoffs and peelable tape. There is 1.25 above the envelope and only **0.25 beside the fixed guide rails**. Check the real fit. Keep both leads together and clear of the springs, upper travel and encoder connector. Leave accessible tape ends. Release the cable before lifting the cover. Reserve end dressing at the switch ends after measuring. The routing solid excludes tape, service slack and individual solder fan-outs. If the wires can sag or be pinched, do not operate the mechanism.

## Set and challenge the indication

| Trial quantity | Millimetres |
|---|---:|
| Free lever / nominal onset / full travel from switch plane | 8.50 / 7.75 / 6.10 |
| First touch / nominal make in the 5 mm lift | 4.02 / 4.77 |
| After-make travel / remaining to switch bottom | 0.23 / 1.42 |

The nominal 0.23 allowance is small. An assembly gap 0.25 too large can miss altogether. A gap too small reports early. As a sensitivity check, combined installed gap error ±0.10 and contact onset shift ±0.05 give makes at 4.62–4.92, with 0.08 remaining in the late case. Another 0.15 of excess lift would still leave 1.17 to bottom in the closest case. These are selected perturbations, not supplier tolerances. Measure trip and release heights and repeatability on the actual mechanism. Allow for shoe flex and movement of the carrier. Do not use the switch as a hard stop.

* With J9 unplugged, check continuity from pins 2 to 1 only when both upper switches close. Hold one closed with a nonconductive tool and release the other, then exchange ends. Check that 3 to 1 still reads the motor end down independently. Open a lead on the bench and confirm no upper indication.
* For a logic-only trial use the [Pico diagnostic](../../firmware/diagnostic/) with actuator power isolated. Verify TCA9535 P0.3, bit 3 of the grounded-contact mask, clears when either upper contact opens. Bit 4 stays independent. Record the rising and falling edges over multiple cycles, including a supported short stroke. Do not force the two ends of the assembled shaft to different heights.
* The additional upper switch can add up to 0.35 N near the lifted position. Its 14.75 mm offset from the screw line would apply 5.16 N mm to the mount. Mark the screw heads and check for rotation, cracks or a change in trip height after cycling. Repeat [pull tests](../../cad/exit_trial/) and the [cam load and timing checks](../../cad/exit_cam/#timing-and-false-confirmations). No second lower switch is fitted. A jam on the left during descent, a bent shaft, loose carrier, switch bypass, ground fault or early contact can still be missed. The series signal cannot identify which end opened.

## Rebuild and verify

Run from the repository root in the CAD and simulation environment, with the exported KiCad board assemblies available for the installed audit.

```sh
python checks/run.py --strict electronics/far_exit
python electronics/far_exit/audit.py
python -m cad.exit_cam.sequence
```

[Hardware](hardware.py) exports one mesh and the left STEP. The [audit](audit.py) projects the actual drilled slides to the service height, checks the 80 × Ø2 front driver against the new hardware and both access bores, screens both cam swept cylinders and bounds moving parts through 0–5 mm translation. The free plunger envelope contains all the pressed positions. Its intended contact is checked separately. Six positions sample the actual lift law. [Tests](test_contact.py) cover the series truth table and a bypass, threshold changes, contact placement, pilot depth and the earlier foot that fouled the slide. The revised shoe has 0.80 nominal clearance to the slide. Each Ø2 driver has 1.10 radial clearance in its bores and more than 14 mm clearance to the additions. Checks are geometric and electrical models. Physical fit, strength, noise, contact life and safe operation remain unverified.
