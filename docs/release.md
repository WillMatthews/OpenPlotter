# One lever for both grit wheels

![Locations of the three left controls and close-up of the grit release](hardware/controls.jpg)

The assisted version uses a revised [lever](../cad/out/release/lever.stl). Its grip starts 24° below horizontal so the raised end clears the exit dial. Keep the same 30° sweep, hex indexing and 54 mm hand radius. Replace the earlier straight lever when adding the exit lift.

Lift the short lever on the **left side** to open the two pinch wheels together. Lower it to restore independent spring pressure. A single M6 threaded rod runs under the deck. Two small cams push up on the heads of the existing spring screws, so the release needs no linkage across the moving paper. This is an optional hand-operated bench prototype for the [batch handoff](transport.md).

![Cam and arm from the side in the two handle positions](../cad/out/release/positions.svg)

[Drive STEP](../cad/out/release/release.step) · [Print files and coupon](../cad/out/release/) · [CAD and calculation](../cad/release.py) · [Force and fault results](../cad/out/release/screen.json)

## When to use it

1. During loading, centre the carriage, lift the pen and open both pinch wheels before passing paper through the grit nip. Keep the incoming sheet held at the transfer rollers until both pinch wheels grip it. Lower the lever gently. Confirm pressure on both sides and raise the transfer rollers before moving either plot axis.
2. For ejection, stop at Y195 and centre the raised pen. Wait for ink to dry. Confirm the exit detector sees paper and the exit rollers have taken the sheet. Lift the handle through 30° to its stop. Both sides must pass peak lift and each wheel must clear the sheet by at least 1.5 mm. Check both sides by sight or with separate gauges.
3. Turn the exit drive through the [remaining travel](tray.md). Keep the main drive still. Once the sheet is clear, follow the selected receiver's drop procedure. Keep the arms open for the next load or lower gently after clearing the path. Leave both arms down for homing or any X travel.

The open stop lies **5.45° past peak lift**. With the ideal springs the cams tend to stay at that stop. Power loss, a slipping nut or a stiff hinge can leave the wheels in **any** position. The lever cannot confirm grip or clearance. If one wheel stays down, stop all drives, support the paper, remove power and relieve the spring load before clearing it. Never pull a trapped sheet against a loaded wheel. Keep hands away from the cams and the moving pinch points.

## What to build

Keep the existing M1 arms, independent pivots, grit shaft, pinch rollers, 3.5 mm pinch spacers and spring layout. Use the two **release cheeks** and **release sideL** in place of the ordinary prints. The STEP includes the modified base and drive, with the rest of the machine omitted for access. The 16 STLs include a fit coupon and small spacers that can be replaced by stock parts.

| Added hardware | Quantity and fit |
|---|---|
| M6 × 1 steel threaded rod | One straight 410 mm length. Cut from 500 mm, deburr and run a nut over the entire thread |
| M6 plain full nuts | Six matching nuts, nominally 10 across flats and 5 thick. Measure both before printing |
| M6 washers | Two 12 OD × 1 and one 14 OD × 1, all 6.4 bore |
| Handle stop | M4 × 25 socket head, two 12 OD × 1 washers, 5 mm high locking nut, Ø6 × 9 spacer with 4.25 bore |
| Rod journals | Two Ø8 × 10 sleeves, 6.3 bore. Printed sleeves are trial parts. Check for wear from the threads |

Allow **£6–10 extra** for the rod and release hardware over the spring-loaded M1, excluding shipping and filament. This is a planning allowance. There is no motor in this allowance or STEP.

Each side also uses an M5 × 35 pivot with locknut and 6 mm bush, an M4 × 30 pinch axle with inner-race washer and locknut, an M3 × 14 **cylindrical socket head** spring pin with locknut, an M3 × 10 tapped lower pin and an M4 × 25 adjustable anchor with a captive M4 nut. The [jig](jig.md) shows the spring arrangement. The longer base screw and reversed upper pin direction here matter. Fit the M3 head outside the arm, facing the cheek. A countersunk or button head changes the lift.

### Print and drill

- First print the key coupon flat. Starting at the witness hole the hex openings are 9.95, 10.05, 10.15 and 10.25 across flats. Choose a free sliding fit with little angular play and set `AF` in the generator as needed. The default is 10.10. Measure actual play on all three keys. Keep it below about 1° each side of centre. Check nut thickness and adjust washer stacks before fixing their locations.
- Print each cam and the handle flat on the supplied face. Smooth the round toes without changing the profile. Print the clevises upright and verify the nut slots. The side panel takes 250 mm on the bed. Allow space for any brim. Check the cheek bearing recesses and clear any supports.
- In the 400 × 250 base, add two Ø4.5 through holes at **44 and 356 from the left, 15 from the front**. Counterbore Ø8.4 × 4 deep from below. This adds the spring anchor holes to the [M1 drilling template](base.pdf). Use flush heads.
- The replacement cheeks add Ø8.2 bores 7.5 behind their front edges and 40.5 above their feet. The left enclosure panel adds a Ø9 pass hole 24.5 behind the front and a Ø4.3 stop hole 50.5 behind the front, both 52.5 above the lower edge. Distances reference the straight edges before corner fillets. Leave about 70 mm accessible beyond the left panel for fingers and tools.

### Assemble from the left

1. Work off the shelf with the deck, side covers and springs removed. At the left end of the stud, arrange an outer nut, Ø14 washer and key nut. Jam the nuts together against the washer, keeping the outside nut 4 mm from the cut end. The key nut centre is 12.5 mm from this end. Hold the metal flats with spanners. Avoid tightening through the print.
2. Slide the lever on from the long end, engaging the hex socket on the inner nut. Follow it with the bored left wall, left cheek with sleeve and the first cam. The cam's round toe points up and towards the front. Slip the cheek and cam far enough left for spanner access.
3. Fit the two keyed nut stacks. In machine X coordinates, from the centre towards **each** side, fit a jam nut at |X| 154–159, Ø12 washer at 159–160 and key nut at 160–165. The stud spans X −229 to +181. Make the three key nuts parallel with one flat horizontal at the lower stop with the grip pointing 24° below horizontal. A sixth turn changes position by 0.167 mm. Adjust each nut to the nearest matching flat before locking its mate. Mark witness lines across the nuts and stud.
4. Engage both cams over the outer nuts and fit the second cheek with its sleeve. Each 5.35 thick cam fits between its washer and cheek. Confirm slight axial freedom, clear rotation and at least 2 mm overlap with the M3 head. The cams must remain free of the arms themselves. Fit the side wall and lever stop. From the inside, pass the M4 screw through the panel, washer, sleeve inside the lever slot, washer and locknut. Tighten on the sleeve. The handle must reach both ends without binding.
5. Fit the wheel axles and pivots as on the jig. The axle head goes outside, the locknut inside. The pivot head goes inside. Check the axle nut against the pen at both ends of X. Install each clevis with its screw from below and the M3 pin through both tapped ears. Set the gap below each clevis to 4 mm initially. Limit it to **0–4.5 mm** because the rod hardware sits above the clevis. Adjust unloaded.
6. Use extension springs with coils no larger than Ø6 and narrow hooks fitting the 3 mm slots. Aim for 5.2 N at 35.4 mm installed pin spacing, then reduce to the least force that tracks. The maximum stroke adds 4.46 mm. At zero clevis gap the springs must accommodate nearly 44 mm between pins. Check actual rated travel, hook clearance and pressure on each side before refitting the deck.

## What the model predicts

| Quantity | Nominal | High preload and drag |
|---|---:|---:|
| Initial pressure per wheel | 10.0 N | 13.5 N |
| Peak spring tension per arm | 6.76 N | 9.67 N |
| Peak normal force at one screw head | 10.85 N | 18.30 N |
| Peak torque opening / closing | 0.344 / 0.301 N m | 0.581 / 0.652 N m |
| Peak hand force at 54 mm radius | 6.37 N | 12.07 N |
| Estimated maximum rod twist | 1.13° | 2.14° |

The calculation samples 601 handle positions in each direction. The toe centre travels on a 21.2 mm radius. When the toe touches the screw, the distance between their centres is 4 + 2.75 mm. Solving that condition gives the arm angle. The wheel rises by 27 times the sine of this angle. Each cam starts with 1.71 mm clearance, takes load at about 4.75°, lifts the wheel 2.31 mm at 24.55° and settles at 2.04 mm at the 30° stop.

Balance the spring moment about the arm pivot against the normal and sliding friction at the contact point. Then take that contact moment about the stud and include journal friction. Nominal spring rate, cam friction and journal friction are assumed to be 0.35 N/mm, 0.20 and 0.12. The high case uses 7 N initial pull, 0.60 N/mm, 0.35 and 0.25. Replace these assumptions with pull-scale data. Pivot drag, hook deformation and plastic creep need physical checks.

For the steel stud assume 4.7 mm effective thread root, shear modulus 79 GPa and elastic modulus 200 GPa. Apply total torque over the first 54 mm and half torque over the next 325 mm. At nominal load the first estimate of midspan deflection is 0.27 mm plus 0.08 mm self weight. Controller service space under the stud starts at 37.5 mm above the base before deflection. With exact 10 mm nuts, two hex fits, slot play and estimated nominal twist consume about 3.36° of the 5.45° over-centre allowance. Loose hardware can consume the rest.

**An important fault** occurs when one cam lags 6°. That wheel is up 2.31 mm but has yet to pass the crest. It can fall back. A missing stop and 5° excess travel instead leave only 0.94 mm. The diagnostic also rejects one completely stuck side. A future powered module needs independent evidence of each arm's release and return, along with travel limits, timeout and stall handling. As a sizing example, a 4:1 reduction with 75% efficiency and 120° input travel would require about 0.23 N m nominal or 0.44 N m in the high case at the motor with a factor of two. Use available running torque at speed and retain the mechanical stop. The actuator, feedback and control sequence are unbuilt.

## Verification

Run `.cad-env/bin/python cad/release.py` from the repository root. The generator reads back 62 STEP solids and checks the meshes. It tests the batch case, magazine, tray, shelf and centred raised carriage in closed, peak and open positions, then checks the full X stroke with the grip closed. Separate rotation checks bound the arm and cam sweeps against stationary parts. Mating surfaces, the cam-to-screw contact, the spring hooks and moving pairs rely on the linkage geometry and sampled poses. This does not establish real fit or wear.

Before applying power, mark both toes at peak and at the stop. Cycle by hand 50 times. Check loaded and released gaps with a gauge on **each** side, independent wheel pressure, witness lines and free return. Stop for a rising force, any nut movement or a cam that misses its peak. Hand-feed ten strips, then repeat the full-width [tracking test](bench.md) with the handle down. Only then trial the handoff with a sacrificial page.
