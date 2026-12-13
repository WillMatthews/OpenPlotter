# Powered exit for the hanging pocket

[Compare the original eccentrics with the 140° exit cams](../cad/exit_cam/) before printing the two links and slides. Check [both ends of the lift](../electronics/far_exit/) and [grip on both tyres](exit-grip/) independently.

![Powered roller lowered onto its free idler](hardware/exit.jpg)

[Receiver assembly](../cad/out/pocket_lift/pocket_lift.step) · [Four replacement prints](../cad/out/pocket_lift/) · [Load cases](../cad/out/pocket_lift/load.json) · [Generator](../cad/pocket_lift.py)

**Bench prototype.** A geared motor drives the top roller. The left knob lifts both ends of the drive shaft together, and a removable pin holds the position. The lower rollers stay put. The pocket hangs from two more stationary rods. This gives the operator a reversible paper path without swinging a tray below the page. Keep the machine attended and check the drop by hand.

If the roller slips, measure idler resistance first. The [weighted exit trial](../cad/exit_trial/) compares the aluminium tube with a brass replacement and includes a shaft drawing and printable supports.

## Choose one set of parts

- Begin with the [assisted machine](assisted.md). Omit the two tray floors, shoes, hinges, wings, pins and wing idlers. Keep the motor, cradle, sensor kit, guards, cam components and shaft assembly.
- Print **one each** of [linkL](../cad/out/pocket_lift/linkL.stl), [linkR](../cad/out/pocket_lift/linkR.stl), [exit_slideL](../cad/out/pocket_lift/exit_slideL.stl) and [exit_slideR](../cad/out/pocket_lift/exit_slideR.stl). These replace the original pocket links and the two assisted slides. The original slide tongues would hit the guide rod.
- Reuse the [pocket sleeves and upper guides](../cad/out/basket/), two free Ø16 × 11 lower wheels for a Ø4 spindle, spacers and removable retainers. Choose free-running wheel bores or bearings. The nominal Ø4 ID solid in STEP is an envelope. Check actual running clearance and rolling drag on scrap.
- Cut the powered shaft from Ø8 × 1 tube to **358 mm**. Leave out the 390 mm solid axle from the initial pocket study. Cut **four 348 mm** straight Ø4 rods and **one 396 mm** Ø4 cam rod. Allow saw kerfs. A single 2 m length works, as do 1.2 m and 0.75 m lengths cut in groups of three and two. If limited to 1 m lengths, order three. Three 348 mm pieces exceed one metre.
- Use the [sewn receiver](textiles.md) or the [card trial](basket.md). The STEP includes a plain folded envelope and omits the gussets, loops, wiring, small wheel spacers and fixing details.

## Fit from the inside out

1. Print the links flat on their inboard faces as exported. The footprint is about 206 × 199 mm. Check the slicer for support under the outside guide lips, slide tongues and countersinks. Clear supports carefully. Check a test fit before tapping the outward-facing slide pilots M3. The relieved guide tongue goes towards the cabinet, with the rounded relief open at the bottom.
2. Clamp the cabinet to a low bench. Fit the links at X ±165 with four flush M3 fixings at Y −31 and −12. Transfer the base holes from the links and choose anchors to suit the base. The shelf starts at Y −40, Z −17. Only 1 mm remains below the mounting tongues. Support the receiver independently while testing. Check fastener pull-out, guard restraint, creep and shelf anchorage before mounting anything over a desk.
3. Slide the lower Ø4 spindle through the links at Y −61, Z 46.3. Thread on the two sleeves centred at X ±66 and two idlers centred at X ±140. At Y −46, Z 59.9 fit the second spindle with the two Ø10 hold-down rollers at X ±140. Deburr and space the rollers to rotate freely. Use narrow removable stops inboard of the cheeks, outside the page edges. Keep the ends of the upper spindle at X ±174, recessed inside the outer rail envelope. Check retainer fit separately.
4. Insert both slides from above. The Ø5 rounded cutout gives 0.5 mm nominal radial clearance around the stationary Ø4 guide rod when down. The relief opens below so the rod clears throughout the lift. Slide guides have 0.30 mm nominal side clearance. Assemble the bushes, tube, collars, hubs, motor and shaft sensor as in [steps 2–6 of the assisted exit](assisted.md#assemble-the-exit-by-hand). Fit the eccentric rod with both lobes aligned. Secure both guards before using the locking pin. Check the two ends move freely together through 5 mm with the leads connected.
5. Thread the last two rods through the rear and front suspension loops at Y −51 and −202, Z −102. Retain the projecting ends. Confirm the 151 mm opening, 318 mm clear width and inside floor at Z −390, including with ten pages. Leave at least 400 mm free below the shelf top. Keep the loaded pocket away from knees and snag points.

## Check the real load before powering the shaft

The [exit force model](../cad/exit_load.py) uses the modified slide volumes and estimates 69.66 g moving mass. It assumes 80 g/m² A4 accelerated at 200 mm/s² and 0.02 N rolling resistance per idler. The assumed losses and friction coefficients need measurement on the finished assembly.

| Case | Slide loss per end | Tread friction | Paper resistance | Left / right pull margin | Peak cam torque |
|---|---:|---:|---:|---:|---:|
| Nominal | 0.04 N | 0.40 | 0.06 N | +55 / +85 mN | 3.28 N mm |
| Binding | 0.22 N | 0.25 | 0.15 N | −75 / −56 mN | 6.28 N mm |

Nominal paper normal loads are 0.263 and 0.340 N. The binding case fails even with adequate motor torque. With power disconnected, measure each side using separate strips of the intended paper and a low-range force gauge. Check repeatability after lifting, after rotating through several tyre positions and after routing the motor cable. Measure roll resistance and page pull in both directions. Investigate any side that stalls or skews.

The lower spindle is a 330 mm simply supported beam with assumed steel modulus 200 GPa and density 7.85 g/cm³. The calculation adds self-weight, solid steel idler envelopes, the estimated paper normal loads and the printed sleeve weight shared at each sleeve's two end lands. Downward displacement is about **0.039 mm at each wheel and 0.154 mm at midspan**. The sleeve radius is already 0.10 mm below the idlers. Check centre support with a straightedge and feelers. Bore play, top shaft bending, wheel compression, wear, print shrinkage and link compliance can dominate the estimate. The 0.6 mm free cam motion does not guarantee contact.

## Commission the handoff

With the exit pinned raised, run a scrap page forwards and backwards under the guides. Reject rubbing, ink transfer or a leading corner that misses the support. Let ink dry, park the pen and confirm paper at the exit before lowering the drive. Release the grit wheels and use the powered rollers for the last 64 mm. Follow the [pocket runout checks](basket.md#grip-reversal-and-release). Pin the drive up and verify both a clear exit and a seated page before advancing the next sheet. Stop on a missed transition, binding, a partially suspended page or a displaced rod. Disconnect power and support the lift before clearing a jam. A successful shaft rotation alone cannot establish that the paper moved.

## Reproduce the checks

Install the CAD and simulation dependencies together. Run `.cad-env/bin/python cad/pocket_lift.py` from the repository root. In Python, `pocket_lift.install(integration.build(**pose))` returns a copy with the receiver exchanged. It preserves the existing sheet and substitutes nine seated vertical copies for the horizontal stack. The 385-solid draw and eject checks retain a flat active sheet to check nip fit. See the [bending and capture study](basket.md#how-the-screen-works) for the unsupported paper.

The script checks both end states against the installed machine, a separate 90° cam pose, the 56-solid STEP readback and each printable mesh. It bounds the moving carriage against fixed obstacles through the full 5 mm stroke in 172 interval checks. It checks each cam's swept cylinder against the pocket parts. The turning knob, follower contact, paper contact, intentional fits and flexible parts require separate checks. These are nominal CAD results. The physical drop and repeatability remain unverified.
