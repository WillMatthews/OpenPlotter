# Test one grit wheel on a scrap strip

[First test ZIP, illustrated A4 guide and wheel calculator](first-test/)

[Which grit wheels fit and how to match a pair](grit-sourcing.md) · [Adjust bearing height](crown.md)

![Bearing coupon, with the index hole at the 22.0 mm end and a loose bearing above the middle pocket](hardware/fit.jpg)

![Hand-driven jig with a split orange wheel, a white strip and a blue spring adjuster](../cad/out/jig/jig.png)

This **86 × 106 mm hand jig** tests the bearing fit, pinch pressure and feed distance before building the [full M1 rig](bench.md). A 15 × 160 mm strip and a single turn are enough to expose a slipping collar, binding wheel or abrasive seam. Repeat with the second set of rollers on the same shaft to compare them. Only the full-width rig can establish skew and tracking.

[Assembly STEP](../cad/out/jig/jig.step) · [Printable parts](../cad/out/jig/) · [CadQuery source](../cad/jig.py)

## Gather the parts

[Download the 13-part jig plate](../cad/out/jig/jig.3mf) or print one of each of the individual STLs. Use only one format. The 3MF contains geometry only, centred on a 256 × 256 bed. Keep the parts separate, preserve Z orientation, and check brim clearance and supports in the slicer. No machine or material presets are bundled. The cheeks use the undriven M1 shape. The arm is the M1 lever. Before printing the full jig, use the [bearing fit coupon](../cad/out/bearing_coupon.stl) first. The centre pocket assumes Ø22.1. Use four walls in PETG, clean bridges and check bores before installing hardware. The render shows the spring body as an envelope. Threads and hooks are omitted.

| Part | Quantity and fit |
|---|---|
| Straight shaft | One Ø8 × 100 mm or longer. Use the uncut 400 mm M1 shaft if available, centred with room on both sides |
| 608 bearings | Two 8 × 22 × 7 |
| Shaft collars | Three 8 × 16 × 8 with recessed locking screws. Two retain the shaft and the third carries the trial abrasive |
| Pinch roller | One Ø16 × 11 wide, Ø4 bearing bore. Check actual inner race width |
| Extension spring | One, up to 6 mm coil diameter, narrow hooks fitting the 3 mm arm slot and M3 pins. Aim for 5.2 N at about 35 mm installed pin spacing. Check the working extension before lifting |
| Base screws | Nine M4 × 20 socket heads. Eight hold the cheeks and decks. One adjusts preload through a standard M4 hex nut |
| Arm pivot | M5 × 35 socket head and locking nut |
| Pinch axle | M4 × 30 socket head and locking nut. Prefer a smooth bearing seat |
| Spring pins | M3 × 14 with locking nut above, M3 × 10 tapped into the clevis below |
| Wheel clamp | M3 × 20 socket head and locking nut |
| Tools | Hex keys, spanners, M3 and M4 taps, rule or calipers, fine marker and a small pull scale |

Use the [M1 parts list](m1-bom.csv) for shared hardware. Two bearings and three collars total £10.04 at the worksheet prices. Adding its pinch and spring allowances brings that to **£17.04** before the shaft, fasteners, grit, filament, delivery and tools. These parts carry over. A commercial grit roller can replace the centre collar after checking the actual diameter and face width.

## Assembly

Stand facing the nut pocket in the blue clevis. The wheel goes on the right. All dimensions are in mm.

1. **Prepare the threads.** Tap the 3.2 pilots under each cheek and deck M4. Tap the 2.5 transverse clevis bore M3 through both ears together. Check the M4 heads sit below the base. Bolt the front and rear decks down with their overhangs pointing inward, leaving 18 between them. Their surfaces should be 0.2 below the grit crown.
2. **Fit the clevis.** Slide a 7 across-flats M4 nut into its front pocket. Thread the adjuster up from below the base. Hold the block straight and leave an initial 4 gap between it and the base. Turn the screw with the spring unloaded. Keep the gap between 0 and 9, with full nut engagement. Closing the gap increases tension.
3. **Prepare the right arm.** From the right insert the M4 axle through the arm, 3.5 pinch bush, roller, 1 washer and locknut. The two small spacers must touch only the inner race. Use metal equivalents if the printed rings deform. Confirm the roller spins freely. Fit the spring's top hook in the slotted end using the M3 × 14 from the left, locking nut on the right. Assemble this before fitting the arm to the cheek.
4. **Pivot the arm.** Insert the M5 from the left through the arm, 6 pivot bush and right cheek. The nut belongs outside the cheek. Leave the pivot free with just perceptible side clearance. Both bearing recesses face outward. Fit each cheek loosely with two M4 screws from below.
5. **Install the shaft.** Slide it through the bearings and the central collar. Turn it to align the cheeks before tightening their screws. Set the centre collar under the pinch face. Tighten its screw flush before fitting a single butt-jointed strip of abrasive. Measure OD across several angles. The default model assumes 16.6. If necessary regenerate with the measured `GRIT_OD` in the shared rig source.
6. **Retain the shaft.** On each outer end fit a 1.5 shim against the bearing inner race and then a locking collar. Set about 0.1 clearance at each end. Tighten both collar screws. Check that a gentle push in either direction leaves the bearings seated and rotation free. Fit the split wheel over the right collar, align the small radial key hole with its screw, and tighten the M3 clamp gently into the hex recess. Mark a witness line across the wheel and shaft. Use the split as an index against a fixed mark on the cheek.
7. **Connect the spring.** Insert the lower M3 × 10 from the right through the clevis and spring hook. Its head sits close to the cheek. For access, thread the pin into the clevis before installing the right cheek or use a short key. At zero lift the pin spacing is 39.4 minus the gap. Raising the arm 8° adds about 7.24 to the spring extension and lifts the axle 3.76. Only lift far enough to insert the scrap. Confirm the spring stays within its rated extension.

## Check pressure and travel

- With the base held down, pull vertically upward at the upper spring pin with a small scale until a strip just releases. Use a thin loop around the exposed end of the arm at the pin line if necessary. The pivot-to-pin distance is 52 and pivot-to-wheel distance is 27. Approximate pinch force is the pull times 52/27. A reading near 5.2 N (about 530 g on a weight scale) gives about 10 N at the wheel. Repeat slowly to check for pivot friction. Start lighter and use the least pressure that feeds consistently.
- Centre a fresh strip, raise the arm slightly, lay the strip flat and lower gently. Mark the strip at the **front deck lip**. Index the wheel with the split upright. Turn one revolution towards the front and mark the same lip again. Measure between marks. At Ø16.6 the geometric prediction is π × 16.6 = **52.15 mm**. Loaded feed may differ. Reverse one turn and compare the first mark with the lip.
- Repeat ten times per wheel and record spring setting, actual travel, return error and any dents or repeating marks. Check the witness lines before blaming the paper. If detail is too fine for the rule, compare longer strips over several turns or use a magnified photograph with a scale. A 0.06 mm difference in mean travel per revolution implies about 0.21 mm differential feed over 180 mm. Resolve differences before spending time on the full build.

## Reproduce the checks

From the [CAD environment](../README.md) run `.cad-env/bin/python cad/jig.py`. It checks 55 solids, wheel quarter-turns and arm angles 0°, 4° and 8° at both adjustment limits. It also checks printable mesh closure, bed bounds and STEP readback. Then run `.cad-env/bin/python cad/plate.py` to rebuild the 3MF and check its 13 parts, bed placement and 5 mm minimum gap. Threaded sections are represented by their pilot diameters. Spring hooks, thread strength, clamp flex, print tolerances and rolling behaviour need bench testing. Keep the jig hand-driven.
