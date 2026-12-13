# Front panel cable

[![Plan and section of the six-way panel cable, with adjustable return lengths](route.svg)](route.svg)

[STEP overlay](fascia.step) · [Left apron](apronL.stl) · [Retainer, print three](retainer.stl) · [Panel assembly](../panel/) · [Wire schedule](../loom/)

The cable drops behind the left end of the fascia, passes through the removable apron and returns under the X motor to the motion board. This keeps it below the [optional USB cable](../installed/#optional-side-exit-for-pico-usb) and clear of the [encoder branches](../routes/) in four stationary CAD poses. The only change to an existing part is one hole in the left apron. No new holes in the wooden base are needed.

## Choose the cable before fixing the return

Use one 1 mm pitch, six-way SH lead from **D.J1 to A.J7**, pin for pin. With both ends disconnected, check continuity by number and check for shorts. Pins 1 through 6 are GND, 3V3, LOAD_N, PAUSE_N, PEN_N and STATUS. Ignore wire colours. The [panel guide](../panel/#electrical-interface) identifies pin 1. Never apply 5 V to this cable.

* Try the previously specified 600 mm single-layer cable first if available. Use [JST SHR-06V-S housings](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf#page=2) with matching contacts on both ends.
* A preassembled candidate is [Pololu 5547](https://www.pololu.com/product/5547), a 630 mm SH-style six-way lead with [28 AWG wires](https://www.pololu.com/product/5547/specs). The [drawing on page 2](https://www.pololu.com/file/0J2160/jst_sh-style_cables_dimensions.pdf#page=2) measures between housing backs. It comes twisted. Check mating, polarity and insulation diameter before committing to it. Use only if it can be laid flat through the fascia clips without loading the crimps or twisting a housing. No sample has been fitted.

The existing strip between X53 and X−193 uses 246.15 mm. Add the new section below, then measure how much wire sits inside the two plug reservations. Those boxes extend 17.7 and 13.6 mm along the lead. Their combined 31.3 mm is a conservative straight allowance if both wire exits lie within the boxes.

| Return Y (mm) | Added section | Between boxes | Including both full boxes |
|---:|---:|---:|---:|
| 72 | 307.88 | 554.03 | 585.33 |
| 82 | 327.88 | 574.03 | 605.33 |
| 94 (pictured) | 351.88 | 598.03 | 629.33 |
| 99 | 361.88 | 608.03 | 639.33 |

Start at **Y72 for 600 mm** or **Y82 for 630 mm**. Each millimetre farther back absorbs 2 mm of cable. The pictured Y94 position could leave less than 1 mm on a nominal 630 mm cable. Measure the actual exits before using it. Allow for individual conductors taking different paths through the bends. A wire 3.2 mm outside the centreline of a quarter turn needs another 5 mm. Aim to leave at least 10–15 mm free after laying out the wires, with slack secured clear of the mechanism. Check by unplugging both ends separately. Shorten the return or change the cable if the housings take any tension.

## Install with all power disconnected

All coordinates are in millimetres in the [installed assembly](../installed/). Y increases towards the wall and the top of the base is Z0.

1. Print the supplied left apron or remove the original and drill Ø12.5 through its 4 mm thickness along Y at X−190.5, Z10.5. The centre is 13.5 mm from the left edge at X−204. Deburr both sides. Check passage with a loose plug and fit split edge protection around the wire after feeding. Never pull on the crimps.
2. Fit the four original fascia clips over a single 6.4 × 1.2 layer as in the [panel instructions](../panel/#mechanical-fit). At X−193 turn towards the rear and down around the left end, keeping the layer flat. The model uses centreline radii 4.5 and 9 mm. Gather the wires between Z56 and Z48 at X−197.5, Y−67.4. Keep the bundle within Ø3.5. Two R7 bends shift it 7 mm right, then an R8 bend turns it rearward through the apron at Z10.5.
3. Trial the three 12 × 10 × 10.3 retainers on 0.2 mm insulating adhesive. The first two grooves run along Y at **(−190.5, −22)** and **(−190.5, 53)**. Turn the third 90° at **(−166, chosen return Y)** so its groove runs across the shelf. Thread a narrow tie through each 3.1 × 2.2 slot before bonding. Check head clearance and adhesive grip on the real base. Secure gently without compressing the insulation.
4. Keep both R9 return corners low. Pass between the stand and the front USB saddle at **X−148.75**, then turn right at Y43 on R5. Spread back to 6.4 × 1.2 over the last 11.5 mm to enter the motion plug reservation at X−126, Y39, Z10.5. Check the cable manufacturer's permitted bends and the plug insertion path. Do not force the cable to match the model.
5. Hand-cycle the lift, grip and rollers through their full travel with the covers fitted. Check the tray, pocket, paper path, cables and tie heads for contact. Confirm the sleeve stays seated, the cable cannot wander into the mechanism and both plugs remain unloaded. Release restraints and disconnect by the housing before moving the sled, apron or fascia. Check for false button events during later supervised motor tests.

## Clearance check

Overlay the STEP at machine zero on the installed assembly with `Shelf/apronL` hidden. Apply the USB saddle and encoder panel substitutions described in their guides. The eight solids here are the drilled apron, three retainers, the cable extension, the fascia strip and two plug allowances.

| Neighbour | Smallest nominal gap to new cable (mm) |
|---|---:|
| Left fascia | 0.50 |
| Left stand and front USB saddle | 1.00 each |
| Exit cover | 2.40 |
| Exit rod | 4.21 |
| Bare apron bore | 4.50 radial |
| USB lead | 7.75 |
| Exit encoder lead | 8.90 |

[The check](fit.py) uses the actual installed component solids, connector reservations and both cable overlays. It tests four return positions in draw, registered, handoff and eject poses. The last omits the discharged sheet. It measures the swept strip and transitions directly and subtracts the bundle radius from distances to straight and circular centreline sections. The two intentional end contacts must meet without overlapping. Each retainer is checked separately against the machine. The Ø4 grooves allow only 0.25 mm radial clearance.

These static measurements exclude print variation, moving slack, tie heads, edge lining, individual wire stiffness and any unmodelled harnesses. They cannot establish continuous travel, retention or service life. Rebuild from the repository root with the [CAD environment](../../cad/) and the board STEP files in place.

```sh
python -m unittest electronics.fascia.test_fit
python electronics/fascia/fit.py
python electronics/fascia/drawing.py
```
