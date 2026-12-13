# Lift the transfer rollers together

![Transfer tower and separated spring, bearing, cam and cover](hardware/relay.jpg)

Turn the scalloped dial on the left wall through **127° clockwise when viewed from the left**. Two eccentrics raise the transfer shaft, both bearings, the slotted cradle and its motor. Reverse to feed. Springs set the pressure independently at either end. The motor moves with the right bearing block, keeping the D-shaped drive insert free of lifting duty.

[Assembly STEP](../cad/out/relay_lift/relay_lift.step) · [Print files](../cad/out/relay_lift/) · [Generator](../cad/relay_lift.py) · [Calculations](../cad/out/relay_lift/screen.json)

![Side section showing the spring-loaded slider with the orange cam lowered and raised](../cad/out/relay_lift/section.svg)

Use this optional module during supervised [magazine trials](feeder.md). Lower the transfer rollers before the leading edge reaches the station. Open the grit nip for loading. At registration establish grip on **both** grit wheels, stop feeding, then turn the dial to its raised stop. The transfer wheels should clear the paper by 3.2 mm throughout the return stroke. Confirm both sides before plotting. Stop for any rub, lost grip or disagreement between sides. Disconnect power and support the shaft before clearing a jam.

## Parts and assembly

Keep the [auxiliary motor and tube](../cad/auxiliary.py). Replace the original slotted towers. The four base holes stay at X ±158.5 and Y 137, 153. The two 2.5 mm pilot holes on each moving block are for M3 threads at Y 145 ±9.25. The right pair takes the motor cradle and the left pair is available for feedback.

| Part | Quantity |
|---|---|
| Printed `transferR`, `relay_blockR`, `relay_journalR`, `relay_camR`, `relay_capR` | Two of each. Turn the left tower and block around so the bearing seats face inward. Both cams point the same way. |
| Printed `relay_dial`, `dial_sleeve`, `spring_trimL` | One each. The 1 mm shim is a starting point for the motor side imbalance. |
| Printed left wall | One **sideL** for the dial alone, or **sideL_both** for the dial and [grit release](release.md). |
| M4 × 0.7 threaded steel rod | One 400 mm length. Six matching 7 AF × 3.2 nuts and three 10 OD × 0.8 washers. |
| Transfer shaft hardware | Two [688ZZ bearings](https://www.simplybearings.co.uk/products/688-zz-eu) 8 × 16 × 5. Two Ø8 bore, 14 OD × 5 collars with recessed screws and two inner-race shims 8.2 × 10.5 × 0.7. Check the real bearing face. |
| Compression springs | Two [Century 60816SCS](https://www.centuryspring.com/shop/60816scs) or measured equivalents. Nominal OD 4.78 mm, free length 15.88 mm and rate 0.18 N/mm. |
| Screws | Four M3 × 12 socket heads for the journals and four M3 × 10 countersunk for the caps. Use the two M3 × 10 cradle studs with 7 OD × 0.5 washers. For the dial stop use M3 × 20, two 9 OD × 0.5 washers and a 4 mm locking nut. |

The listed bearings were £3.18 each including VAT. Allow another £8–15 for rod, collars, shims and fasteners, then price the spring pair locally. The spring link gives dimensions. Delivery, filament, motor, drive and servo are additional. Check which fasteners are already covered by the batch allowance.

1. Print the parts in the exported orientations. Clear bridges in the grooves, check the 16.1 mm bearing recess with one bearing and tap the pilots. Test each empty slider for a free gravity return. Leave the top and side plates off. Keep guide faces flat and remove raised seams. The groove allows 0.2 mm per side and the slider has 0.25 mm at each end. Reduce play only after testing parallel travel.
2. Fit the 688 bearings in the inboard seats against their shoulders. Retain the outer races without pinching the shields. The seats are trial slip fits. Test retention before fitting the top springs. The shaft collars and shims go immediately inboard of the bearings. Set about 0.1 mm end play at each collar. Secure to the tube gently, avoiding distortion of the thin wall.
3. Trial-fit the cam rod, spanning X −228 to +172. Assemble it outside the cabinet. Start at the dial end. Work on the bench with the towers still open and the wall detached. The wall holes are at Y 145 and 159, Z 84.7, diameters 6 and 3.3. From the left cut end the dial key nut centre is 11.3 mm. Its outer washer and second nut lock against the key nut. Match the hex openings to the actual nuts. A loose key can lose several degrees.
4. From the right end, slide on the dial and bored left wall. Park the left slider outboard of the left cam position. Next fit the left locknut, washer, key nut, left eccentric, both journal plates, right eccentric, right key nut, washer and locknut, in that order. Leave room for spanners while positioning each nut pair. At each end lock the inner nut at |X| 158.3–161.5 against the outer nut at 162.3–165.5 through the washer. Use spanners on metal. Align the two key nuts and dial key with flats horizontal in the feed position. A sixth turn shifts an M4 nut 0.117 mm axially. Slide the eccentrics out onto the keys. At the feed stop both eccentric centres should be 2.36 mm behind and 1.10 mm below the rod. Mark the nuts and shaft against slip.
5. Slip the two sliders over the cams from the outside. Pass the lower transfer tube through both bearings with the tyres, collars and shims in place. Lower both blocks together into the open guides. Fasten the journal plates to the inboard sides of the stationary rails. Confirm the horizontal stud turns freely and cannot walk sideways. Fit springs in the opposing pockets and the shim above the left spring. Install the caps with flush heads. Only 0.8 mm separates them from the roof.
6. Fit the dial stop screw from inside the wall, then washer, 9 mm sleeve through the arc slot, washer and locknut. Tighten against the sleeve. Check both stops with the roof off. Centre the slotted motor cradle on the tube and **clamp it to the moving block**. The 0.5 washers take up the original sliding clearance. Check both motor leads with slack for at least 3.26 mm travel. Keep wires clear of the cam, guides and cover.

## Pressure and repeatability

The model estimates 78 g moving mass from nominal volumes, effective printed density 0.95 g/cm³ and allowances for the bearings, motor and wiring. It balances the two springs and assembly weight about the roller tracks at X ±80. At the feed stop the 0.44 mm free gap above each cam lets the springs bear on the sheet. Take up any axial play, measure both contact forces and adjust the shim. Adding a feedback head changes the balance.

| Nominal case | Left tyre | Right tyre |
|---|---:|---:|
| No shim | 0.77 N | 1.15 N |
| 1 mm left shim | 1.04 N | 1.07 N |
| Extra 15 g at X −171, no shim | 1.00 N | 1.07 N |

Measure the loaded shaft height on each side of a scrap sheet. At Y 145 the ideal shaft centres are Z 64.20 in feed and 67.40 in release. Peak lift is 3.257 at 115°, then the dial moves 12° past the peak. Minimum calculated spring length is 8.4 mm. A cam 14° late can appear fully raised yet spring back. Verify both witness marks pass the peak. Require at least 2.8 mm measured clearance per wheel and no more than 0.2 mm difference before accepting a trial.

Cycle 50 times by hand. Record both lift ranges, both nip pressures and the force needed to turn the rim. Repeat with the motor wiring dressed and the lid fitted. Reject a sticking return, slipping key, loose bearing or curled page that touches a wheel. Then run the [registration checks](transport.md) with a single sheet. The mechanism has no guaranteed position after a jam or loss of power. Independent lift confirmation is still required.

## Optional servo test

The [horn study](../cad/out/relay_lift/horn_envelope.step) places a separately supported servo coaxially outside the cabinet. It reserves about 60 mm beyond the left wall. The dial includes an optional 1.6 mm pilot on a 10 mm radius. For a bench fixture, tap M2 and use a 12 mm spacer and M2 × 18 screw through a slotted 2 mm trial arm. Check actual horn depth, spline, alignment and centre screw clearance. The servo bracket and spline are unmodelled. Confirm the unit can deliver the full arc before coupling it. Avoid pushing against the mechanical stops.

The calculation estimates 13.4 N mm peak torque or 24.1 N mm with higher sliding friction and cable drag. [TowerPro's SG90 Digital](https://towerpro.com.tw/product/sg90-7/) quotes 1.8 kgf cm stall torque and 0.1 s per 60° at 4.8 V. That is about 177 N mm at stall, with **0.212 s minimum ideal travel time**. Actual running torque, travel and speed require tests. Start with a 0.5 s move and wait for measured clearance. A timer alone cannot establish successful release.

## Reproduce

Run `.cad-env/bin/python cad/relay_lift.py` from the repository root. The generator checks dial positions at zero, half lift, peak and parked lift with the auxiliary motors, grit release, paper path, batch machine and servo envelope. It also tests both plot limits and reads back the STEP solids and meshes. For integration call `relay_lift.install(items, lift)` after fitting the auxiliary drives, before adding feedback.

The separate 0.1° sweep uses a circular eccentric with 2.6 mm offset and 8.2 mm radius under a flat follower. Minimum slot side clearance is 0.30 mm. Cam friction, slider friction and total extra drag are assumed to be 0.20, 0.15 and 0.10 N in the nominal case, or 0.40, 0.30 and 0.45 N in the sticky case. With an assumed 3.1 mm steel thread root, 79 GPa shear modulus and 7.1 mm hex openings on exact 7 mm nuts, the nominal differential lift estimate peaks at 0.14 mm during motion and falls to 0.03 mm at the stop. Temperature, guide distortion, contact wear, bolt seating and tolerance accumulation still need hardware measurements.
