# Test the three controls on a low bench

[140° cam trial for the pocket](../cad/exit_cam/) · [Cam setup and timing sheet](../cad/exit_cam/timing.pdf)

![Geared grip pinion and direct transfer servo on removable stands](hardware/actuators.jpg)

[Assembly overlay](../cad/out/actuators/bench.step) · [Six printable parts](../cad/out/actuators/) · [A4 stand template](../cad/out/actuators/guide.svg) · [Force and travel model](../sim/servo_trial.py)

**Trial one borrowed or purchased servo on each stand in turn.** The three stands are a development fixture for a restrained low test board. The full-size arrangement occupies almost all of the 600 mm width. Keep the original cabinet and manual controls for the hand-fed machine. The new stands have no guards, independent shaft sensors or mechanical catch for a raised exit. Do not operate them on the overhead shelf or run a batch.

## One actuator size

A [DSS-M15S, SER0044](https://thepihut.com/products/dss-m15s-270-15kg-df-metal-servo-with-analogue-feedback) was listed at £15.30 including VAT. Three would cost £45.90 before horns, wiring, supplies and hardware. Its 270° travel covers all three applications. The fourth wire reports the **servo** position. It cannot confirm wheel clearance, a sheared key or a disconnected linkage.

Check the [dimension drawing, page 7](https://media.digikey.com/pdf/Data%20Sheets/DFRobot%20PDFs/SER0044_Web.pdf#page=7) against one delivered unit. The CAD uses 39.6 × 19.6 mm across the body, 53.6 across the flange, 49.5 × 10 mount spacing and 44.9 overall depth. The [manufacturer's specification](https://wiki.dfrobot.com/ser0044) also gives a larger overall envelope, so print one stand and verify it before duplicating hardware. The 41.2 wide opening gives only 0.8 mm per side at nominal size. Insert the body from the machine side of the detached stand, with the output shaft towards the front of the fixture along Y and pointing inwards along +X. The taller part of the mounting opening stays clear for wiring. Allow additional space for the cable where it leaves the case.

The horn is an **interface requirement**. The model assumes a Ø20 round disc with four M3 threads on a Ø14 circle, face 20 mm forward of the mounting plane, 3.5 mm threaded thickness and space for a Ø6 × 2.5 centre head. [ASS-1078](https://www.handsontec.com/dataspecs/accessory/25T%20Servo%20Disc.pdf) illustrates this hole layout. Its stated aperture is 5.5 mm. DFRobot calls out 25T/5.80. The tooth count alone does not prove fit. Verify the spline, screw, face offset, thread engagement and runout on the loose servo. Never force a mismatched horn. Adjust the stand positions along X for the actual face projection.

## Fixture and connections

- **Datum.** Start with a supported, disposable 600 × 300 test board. The CAD uses 25 mm thickness. Align the machine's front base edge with its front and centre it left to right. Set the base underside 5 mm above the board. The top of the board is machine Z−17. Clamp the machine and temporary stands before marking anything. The [template](../cad/out/actuators/guide.svg) gives four Ø4.6 holes per stand for M4 hardware. Use through fixings with washers and locking nuts, allowing space beneath the board. Choose lengths to suit the measured stack. The exit foot extends 44 mm past the front edge. Keep the overhang supported. The template does not specify wall or shelf fixings.
- **Mounts.** Print stands upright, deburr the U slots and check the end ribs. Trial four M3 × 16 machine screws with Ø5.5 heads and nuts at each servo. Leave them loose for alignment. Use short, retained leads clear of moving parts. The transfer stand has a Ø17 opening for the [side USB lead](../electronics/installed/#optional-side-exit-for-pico-usb). Check connector passage first.
- **Electrical.** Test each servo in isolation with its own switched, current-limited 6 V bench supply and compatible servo tester. [DFRobot](https://wiki.dfrobot.com/ser0044) specifies 1.4 A at stall at 6 V. This is not a continuous rating or a target. Stop on unexpected current or binding. **Never feed 6 V into the controller's 5.1 V rail.** In a future external drive adapter, use a common signal reference and omit the power contact on J30, J31 and J34. Insulate feedback separately. Recheck buffer levels, grounding, reset behaviour, rail isolation and the independent cutoff before connecting any drive. This trial changes the [wiring card](../electronics/loom/) assumption for the two lifts. The 6 V arrangement is a separate test fixture.
- **Before coupling.** Verify neutral and sense of rotation unloaded. Mark the required sweep on a paper scale. Use only a measured portion of the 270° range. Never use the mechanical end stops to set command limits. Remove power and independently restrain the moving parts before making adjustments. Guard the mesh and swept linkages before any coupled test.

## Mechanical changes

| Station | Change from the [assisted machine](assisted.md) | Check by hand |
|---|---|---|
| Grip | Replace the long lever with [sector](../cad/out/actuators/sector.stl). Keep both stop washers, sleeve, key and stud. Fit the [20-tooth pinion](../cad/out/actuators/pinion.stl) with two opposite M3 × 12 screws on the horn. Heads must fit Ø5.5 × 2. | Set centres 62.5 apart. Start with a sector tooth centred between two pinion teeth. Confirm a 120° pinion rotation produces the opposite 30° at the cam. Verify full return and both sides past the crest independently. |
| Transfer | Replace the dial with the [revised dial](../cad/out/actuators/dial.stl). It adds a Ø3.5 blind drive socket at radius 7 towards the front at the lower stop. Use a retained Ø3 dog projecting 21.5 from the horn. | Nominal engagement 4.5 mm. Check the pin clears the nut, original pilot, slot and bottom throughout 127°. Keep the [stop assembly](relay-lift.md). |
| Exit | Support the roller assembly separately. Retain the existing knob with a secure shaft joint. Remove the manual locating pin **only with external support**. Use a retained Ø3 dog projecting 16.5 from the horn into the front hole at the lower stop. | Nominal engagement 6.5 mm. Sweep 180°. The dog must never project through the knob into the guard. Restore the manual pin before removing support. |

The Ø3 drive pins represent a smooth bearing section with an M3 threaded end in the disc. Procure or make pins to the measured projection. Check positive retention and clearance in the actual horn. The two direct drives have only 0.25 and 0.20 mm nominal radial play. Centre on the actual shafts. Any tightening of the coupling through a turn is a failed fit. A compliant coupling or slotted link may be needed. The manual exit lock and powered dog cannot operate together.

## Results and limits

The [CAD check](../cad/actuators.py) tests the mounts and controls with the left wall, shaft ends, nuts, bench and USB lead in four configurations. The output STEP includes 43 fixture solids. It omits the machine, bench, foot fasteners and test wiring. Load it at machine coordinates with the original lever, transfer dial and exit lock hidden. The six bed-oriented STLs pass mesh checks. This is a local fit study. Loaded deflection, manufacturing tolerances, all independent combinations of motion, grip pressure, lead motion and retention remain unverified.

The [involute model](../cad/sector.py) uses module 1.25, 20° pressure angle and an 80-tooth equivalent sector. It removes 0.12 mm of pitch thickness from each tooth. A 0.1° sampled sweep gives a minimum unloaded flank gap of 0.113 mm, dropping to 0.045 mm at 0.2 mm under nominal centre distance. At 0.4 mm under nominal the teeth intersect. Print a pair first and check the full mesh on the actual bearings. Pitch backlash is about 0.28° at the cam before spline and key play. Compare against the [5.45° over-centre budget](release.md).

The high-load grip study gives 0.652 N m on the stud or 0.217 N m at the servo with 75% transmission efficiency. The corresponding motor-side pitch force is 17.4 N across a nominal 6.7 mm overlap. A locked servo could apply about 90 N. Printed teeth, fasteners and servo bearings have no demonstrated margin under that fault. Measure actual running torque and limit travel and current independently.

| Axis | Servo sweep | High drag estimate | Derated estimate | Controller deadline |
|---|---:|---:|---:|---:|
| Grip | 120° | 580 ms | 1,260 ms | 1,800 ms |
| Transfer | 127° | 520 ms | 920 ms | 1,100 ms |
| Exit | 180° | 700 ms | **1,240 ms** | 1,200 ms |

At 6 V use 0.18 seconds per 60° unloaded and 11.5 kgf cm locking torque for a linear torque–speed approximation. Assume peak load throughout, 85% direct-drive efficiency, a 20% timing allowance, 20 ms frames and two settling frames. The stress case reduces both speed and available torque to 55%. The [controller](transport-control.md) also applies minimum times and needs physical inputs. **The slow exit fails its deadline.** Measure loaded travel before revising control timing. Changing a timer cannot fix [inadequate exit traction](assisted.md).

## Rebuild

From the repository root in the CAD environment, run

```sh
python cad/actuators.py
python cad/actuator_guide.py
python cad/sector.py
python -m sim.servo_trial
python -m unittest discover -s cad -p test_sector.py
python -m unittest sim.test_servo_trial
blender -b -t 3 --factory-startup --python-exit-code 1 --python cad/gallery_render.py -- actuators
```
