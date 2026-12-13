# A hanging receiver for the shelf

**Preferred version** · [Sewn pocket, pattern and loaded checks](fabric.md). Use the original card pattern below for a quick fit trial.

![CAD study showing a long-grain sheet hanging over the pocket](basket.png)

**Worth a supervised bench trial with long-grain A4 and powered ejection. Gravity-only ejection fails the drag screen.** This optional layout trades 77 mm less rigid projection and two fewer moving supports for a pocket hanging 374 mm below the shelf top. It keeps the original cabinetry, the batch fascia position and the moving-paper grit drive. [OpenPrinter](https://www.opentools.studio/) supplied the idea of a hanging receiver. The dimensions, checks and folding pattern here are specific to OpenPlotter.

[STEP assembly](../cad/out/basket/basket.step) · [Six printable parts](../cad/out/basket/) · [Card pattern](../cad/out/basket/pattern.svg) · [Computation](../cad/basket.py) · [Results](../cad/out/basket/screen.json)

![Side elevation with predicted sheet shapes during plotting and ejection](../cad/out/basket/side.svg)

## What changes

[Drive shaft, sensor and manual lift](pocket-lift.md) · [Batch rehearsal](transport.md#fabric-pocket-mode)

[Paper entry and curl](entry.md) · [Fabric selection](textiles.md)

Replace both swinging wings, their floor and shoes with two fixed side links, four rods and a folded pocket. Reuse the 390 × 8 exit axle, two driven tyres, two free idlers and the [batch guards and fascia](tray.md). Two extra free wheels at Y −46 control lift just outside the case. Their 10 mm faces sit over the uninked margins at X ±140. The two smooth sleeves below the sheet support its unprinted back. The exit tyres stay raised while drawing, including on return strokes.

The [batch estimate](batch-bom.csv) loses two £5.30 wing servos and four £1.70 limit switches. Add a second £4.10 metre of 4 mm rod and allow £4 for card and tape. **Net saving £9.30** before filament, tools, delivery and any extra brackets. Keep the exit motor, lift and drop beam. A smaller bill alone gives little reason to switch. The smaller projection and simpler control sequence are more useful.

| Check | Nominal result and limit |
|---|---|
| Shelf | 600 × 300 × 25, top Z −17, front Y −40. Feet remain on the shelf. The 4 mm mounting tongues have only 1 mm underneath for error. Keep heads flush. |
| Receiver | 348 mm rod span, 318 mm pocket width, 170 mm projection past the cabinet. Allow 400 mm clear below shelf top and access from the front. Keep the working area below clear. |
| Active sheet | At full stroke the leading edge has passed 146 mm beyond the exit station. The roller-supported sheet has at least 2.35 mm to the hems and 76.35 mm to a seated stack under the stated allowances. |
| Powered runout | With the sheet still held at the exit, even a 210 mm vertical drop would leave 12.35 mm above a seated stack. A hung page 80 mm above its seat consumes the entire active allowance and overlaps the reach envelope by 3.65 mm. **Stop.** |
| Final fall | The new drawing can slide on earlier drawings as it settles. Dry the ink before ejection. If even dry contact or loss of page order is unacceptable, reject this pocket. |

Those isolation bounds assume uninterrupted support at Y −61, 4 mm of extra reach, a 4 mm radius around each suspension rod including its hem and 8 mm allowance for stack tilt and floor error. They do not cover a folded corner, a slipped grip or a sagging frame. A sheet that goes past the wrong side of a roller invalidates the model.

## Trial assembly

1. Restrain the cabinet at the edge of a low workbench. Start with card on independent supports and sacrificial sheets. The two printed mounting tongues are a positioning study. Their screw retention, creep and resistance to a pull on the pocket are untested. Provide independent retention before any elevated use.
2. Print the flat links on their sides, the Ø10 wheels and the two sleeves on end. Clear the transverse countersinks and check the sleeves for wobble. The exported links fit a 256 mm bed. Test the bores on a short length of stock first. Transfer the holes at X ±165 and Y −31, −12 to the base for four flush M3 fixings. Check the base material and pilot depth before drilling.
3. Cut four straight 348 × 4 rods. Deburr, check diameter and retain both ends. Place the lower idlers at X ±140, Y −61, Z 46.3 on a common rod, with two 130 mm sleeves centred at X ±66. Fit the smaller guide wheels at X ±140, Y −46, Z 59.9. Use shims and keepers outside the paper path. Check that each wheel spins independently. The upper shaft travels in the open slots from Z 62.4 to 67.4. Fit a removable keeper, matched light spring pressure and a positive lift. Actuation, shaft retention, spacers and fasteners remain to be detailed.
4. Use the [1:1 pattern](../cad/out/basket/pattern.svg) on a 500 × 650 mm blank or transfer dimensions by hand. Check the 100 mm witness line. Fold the 318 mm wide strip into a 286.7 mm back, 29 mm floor and 303.6 mm front. Join the two tapered ends with tape on the outside. The pattern uses inside dimensions and zero bend allowance. Trial thin smooth card first. The STEP shows a 1 mm shell without end panels or hems.
5. Hang the two edges from the bars at Y −51 and −202, both Z −102. Use thin external tape loops with a removable front fastening for access. Keep the top edges smooth. The inside floor belongs at Z −390. Check its position again with ten sheets and close the sides before testing. Withdraw the front lip and support the pocket by hand to empty it.

## Grip, reversal and release

At the final plot position Y195 the tail remains 3 mm behind the grit shaft. Pen up, centre the carriage and wait for the validated dry time. Check that the exit detector has seen paper, lower the exit drive and manually release the grit arms. Advance approximately 64 mm on the auxiliary drive alone. Use the [exit clearance and runout procedure](transport.md), then raise the shaft. The lower idlers stay fixed in this design. Require a clear exit, a raised shaft and independent evidence of a drop before the next sheet. Select [pocket mode](transport.md#fabric-pocket-mode) explicitly. The default wing sequence targets the flat alternative.

The updated beam target is Z −166, 6.35 below the deepest unreleased tip and 6 above the highest allowed stack. A beam aimed from outside through the opaque cloth would fail. Qualify the mounting and line of sight first. Check that it starts clear, breaks and clears again. A beam alone can miss a suspended corner. Verify that each page seats at the bottom, including after the ninth sheet. Reject a timeout, premature release, any rubbing during plotting, ink transfer, curled corner, torn edge or missed capture. Start with 20 slow full reversals over ten dry pages. Then try ten complete sets of ten drawings, checking order and both faces. Leave automation disabled until the mechanism, sensing and failure handling pass physical tests.

## How the screen works

Install the [CAD](../cad/requirements.txt) and [simulation](../sim/requirements.txt) requirements together. Run `.cad-env/bin/python cad/basket.py` from the repository root. It checks both shaft positions against the full case, gantry, rear magazine, covers, shelf, a flat bridge and a seated stack. It also validates the six STL meshes, reads back the 16 STEP solids and exercises the following independent calculations. The simulation is quasi-static. It does not solve the impact, flutter or settling of a falling page.

| 80 g/m² stock | EI, N mm² | Drop at full stroke | Peak reverse load | Nominal insertion on release | Least insertion in nine checks |
|---|---:|---:|---:|---:|---:|
| Soft 90 µm | 32.5 | 128.8 mm | 50.1 mN | 36.7 mm | 34.3 mm |
| Long grain 103 µm | 48.7 | 121.3 mm | 51.6 mN | 32.3 mm | 28.8 mm |
| Short grain 103 µm | 124.4 | 89.2 mm | 49.3 mN | 13.1 mm | 1.3 mm |

- **Bending.** Use the [same paper assumptions as the tray study](sag.md), with 1.8 or 4.6 GPa along the feed direction. Model a width-wide strip with rigidity B = Ebt³/12 and weight per length q = 0.233 mN/mm. Along the overhang of length L solve Bθ″ = −q(L − s) cos θ, using the launch angle at the support and free curvature at the tip. Integrate sine and cosine to get drop and reach. Supply the root moment to a small-deflection bridge clamped at the grit nip. Solve nonnegative reactions at the upper guide, lower roller and 1 mm deck stations. Iterate the roller slope. This treats the two edge wheels as a single line of support and may underestimate centre lift.
- **Entry and return.** A separate free-tip check spans the 22 mm from deck lip to idler. For long grain the horizontal approach clears the top guide by 0.70 mm and meets the lower wheel at about 16°. A kink with upward slope 0.20 and upward curvature 0.004/mm overlaps the guide by 0.90 mm. Reject that sheet. Across 15 supported positions, the nominal long-grain prediction at full extension changes from 0.39 mm pen-line lift without the guide pair to 0.024 mm downward with it. The reverse calculation reuses the elastic shapes and changes the sign of gravity relative to travel. Effective wheel resistance 0.10 and deck friction 0.15 are assumed. Verify actual traction, stopping drift, corner paths and pen pressure in both directions.
- **Gravity alone.** At a fixed launch angle the potential-energy pull is q times tip drop. For a horizontal launch with 146 mm free this is only 26.7 mN on long grain. Balance the hanging moment against the remaining flat tail and the 15 mm separation of the guide and idler. Apply effective resistance to the total normal load at 13 tail lengths from 64 to 15 mm. At coefficients 0.02, 0.10 and 0.20 the lowest long-grain margins are +22.7, +6.6 and **−21.6 mN**. Stiff paper already fails at 0.10. Sleeve drag, residual grip or static can use the remaining margin. Measure breakaway pull before assuming free release.
- **Last 15 mm.** The upper guide loses the tail, so the two-support force calculation ends. Sweep a straight residual tail tangent to the lower roller through 90° in 0.1° increments. With 0.5 mm remaining and the top shaft raised, the smallest clearance to either upper wheel is 4.98 mm. Releasing 12 mm early gives **1.40 mm interference**. This clearance check cannot prove the tail actually pivots or clears a stationary lower tyre.
- **Capture.** At 209.5 mm free, combine launch angles 0 and ±0.09 rad with initial curvatures 0 and ±0.002/mm. All 27 cases reach the opening with positive wall clearance. Raising the bars by 6 mm recovered a stiff-stock miss, but 1.3 mm is scant engagement. At −0.004/mm curl and −0.09 rad launch the stiff page misses by 8.1 mm. Require at least 10 mm measured insertion before adopting a stock. These cases describe sensitivities, not a success rate.

The rendering shows the computed long-grain drape at maximum stroke with illustrative ink, a sample shelf and wall standards. The rear magazine, receiver and cabinet are exported solids. The picture omits operating hardware such as motors at the exit station, wiring and fastening details. To regenerate, run `.cad-env/bin/python cad/pocket_scene.py` followed by `blender -b --python-exit-code 1 -P cad/studio.py -- basket`.
