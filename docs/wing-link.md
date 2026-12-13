# One hand bar for the rigid tray

This alternative to the [hanging pocket](basket.md) couples both tray wings. Its timber front bar moves down 28 mm and two opposed slots rotate the wings through 90°. Two removable M3 screws lock the plates at either end. **Use only on a supported bench.** With the bar, the tray projects 267 mm past the cabinet face, 20 mm more than the original. The pocket takes less room in front.

[Tray STEP](../cad/out/wing_link/wing_link.step) · [Print files](../cad/out/wing_link/) · [Full-size drilling guide](../cad/out/wing_link/template.svg) · [Generator](../cad/wing_link.py) · [Results](../cad/out/wing_link/checks.json)

![Front view of the wings, lift bar, sliding plates and locking screws](../cad/out/wing_link/positions.svg)

## Operation

Keep the bar up and **both locks installed** during plotting, drying and ejection. After the [exit drive](assisted.md) has finished and the page is free, raise the drive and insert its lock. Support the bar in the middle, remove both wing locks and ease it down until both plates reach the stops. Refit both locks. Wait for a flat, settled page. Support the bar again, unlock, lift and re-lock before feeding. Stop if either side binds or the lock holes disagree. Keep fingers clear of slots and hinges. The CAD rejects motion while engaged. The physical prototype has no automatic interlock.

## Build

- Substitute the two revised floors and wings for their [originals](tray.md). The pivot, exit station and roller positions are unchanged. Use the exit cam components from the assisted build. The revised front pillars have a small drive window and three tapped M3 positions each. A tapped pilot for an M3 × 4 retaining screw is on top of each rear pillar. Lightly retain the original 4 × 240 pivot rods there, with the wings still free. Check for any shift in hinge height.
- Print two each of `wing_slideR`, `wing_plugR`, `wing_driverR` and `wing_lock_spacerR`, plus four each of `guide_post0R` and `guide_collar0R`. Flip one front plate over for the other hand. Smooth every slot edge. Stock bushings can replace the printed sleeves.
- Use two [8 × 8 × 1 × 200 aluminium tubes](https://www.harfington.com/en-gb/products/p-1872221) and a straight 260 × 18 × 10 timber bar. Check the 100 mm scale on the template. Drill through both tube walls at 14, 102 and 182 from each front end. Fit the 5.8 square plug flush in the front of each tube. Tap its lengthwise 2.5 pilot M3. The nearest vertical fastener captures the plug.
- Fit each tube under a wing on the X ±140 line, flush at the front. Use three M3 × 16 countersunk screws from above with locking nuts underneath. Seat heads flush or slightly low. Avoid crushing the tube. Check for snags with a strip. Retain the free idler and its original pin.
- Fit two M3 × 16 guide screws per side. From the front, stack a 9 OD × 0.5 washer, a 10.5 long Ø5 post through the straight slot and a 3.5 collar around the post behind the plate. Tighten onto the post. Bond the 4 mm lock spacer to the stationary pillar over the lock hole so it stays put when the lock comes out. Use one M3 × 16 thumb screw with an 8 OD × 0.5 washer and head no larger than Ø10 per side.
- Each sloping slot takes an M3 × 25 drive screw, a 9 OD × 0.5 washer and a 17.5 long Ø6 sleeve. Engage the front of the plug. Confirm free sliding through both pillar windows. Fit both locks with the wings level. Transfer-mark the bar at the four holes, drill through Ø3.4 and attach with four M3 × 16 screws into tapped plates. The central bar slot is optional.
- Allow £10–18 for tubing, offcut and extra hardware as a planning estimate, excluding filament and shipping. Check local stock and cost before committing.

## Alignment and force

The [model](../cad/wing_link.py) samples each direction every 0.1°. The right follower starts 16 mm inboard and 2.9 below its pivot. It travels outward 18.9 and down 13.1. The slot rises 14.9 over 18.9 so the bar travels 28. The two projections stay monotonic throughout the swing.

| Estimate | Nominal | Sticky |
|---|---:|---:|
| Upward hand force to close | 3.46 N | 5.00 N |
| Downward push to open | 1.03 N | 4.10 N |
| Peak torque at optional crank | 52.4 N mm | 78.5 N mm |

The calculation resolves gravity from CAD volumes with estimated densities and a 5 g idler. It uses slot friction 0.20 or 0.35, guide friction 0.15 or 0.30, 1 or 2 N extra bar resistance and 1.5 or 3 N mm hinge friction per side. Dry rubbing at a coefficient above 0.53 can wedge the mechanism near full opening. The 0.60 fault case is rejected. Dirt, off-centre pulling and racking may cause a jam earlier.

Locking at the front puts torque through nearly the full leaf. A simple torsion screen with the [gravity-loaded exit](assisted.md) estimates 0.28 mm drop at the rear roller using only the printed hinge barrel, or 0.034 mm with a stiffener. It assumes shear modulus 650 MPa for the print and 26 GPa for aluminium, and credits half the ideal closed-tube stiffness over 200 mm. Hole clearance and the three screw joints are untested. **Slot and lock clearance alone can add about 0.25 mm.** This estimate excludes hinge play. Measure both rear rollers with a straightedge before and after applying the drive. Adjust sleeve fits and lock positions to hold level under load. Do not rely on a flat unloaded wing.

## Trial and automation limits

Run `.cad-env/bin/python cad/wing_link.py` from the CAD environment. The script samples the down drive with paper, checks a falling page, tests the moving tray and a ten-sheet stack, bounds the swing against fixed hardware and checks the follower paths analytically. It reads back both STEP models and verifies the STLs. Try 50 hand cycles with no power, then repeat the [full tray tests](tray.md). Reject any snag, unequal drop, seized slot, loose screw or change in grip.

The [optional crank](../cad/out/wing_link/crank.step) reserves a 40 × 40 × 20 motor envelope on an independent front support. A 16 mm crank radius gives about 122° rotation and a 28 mm stroke using a Ø4 roller through the horizontal slot. It adds projection to 321 mm. The model omits support hardware and the spline. Never drive against fitted locks. Automated use would require a powered or self-locking restraint, separate confirmation on each side, overload detection and changes to the two-wing controller. A central actuator cannot detect a detached follower by its own position.
