# FS90 pen lift and travelling lead

[Fit the stock lead, moving plug and frame return](../cad/pen_wire/) · [Replacement print beds](../cad/printset/#optional-hand-feed-changes)

![Pen carriage with the servo screwed to its ears and a separate view of the moving loop](hardware/pen_drive.jpg)

[STEP assembly](../cad/out/pen_drive/lift.step) · [Four print files](../cad/out/pen_drive/) · [Carriage assembly](motion.md) · [Profile generator](../firmware/pen_profile.py)

**Unloaded trial only.** Choose the positional [FEETECH FS90](https://www.pololu.com/product/2818). The FS90R has continuous rotation and cannot hold a commanded lift angle. [Rapid 37-1339](https://www.rapidonline.com/feetech-fs90-mini-servo-120-9g-37-1339) listed £4.68 excluding VAT on 13 December 2026. Check the actual part against the [manufacturer drawing and pulse table](https://www.pololu.com/file/0J1435/FS90-specs.pdf) before printing. This option replaces the generic strapped servo and carriage as a pair.

## Orient and test the horn

1. Print the seat with the rear plate on the bed. Support the sleeve and ear shelves. Check the rail fasteners and 14.5 mm sleeve bore. The trial seat takes two M2 × 8 screws from the front on 27 mm centres. Tap the 1.65 pilots and check head clearance. The nominal 23.2 × 12.5 case faces forwards, spline on the left at X +16.5 relative to the pen and Z 87.8. Verify the cable exit, tab slots and horn supplied with your unit.
2. Remove the horn and pen. Generate a fresh file for your board with one of the commands below. The generator refuses to overwrite a file. Follow the [Motion](../firmware/motion.md) or [DLC32](../firmware/README.md) commissioning procedure with motor power isolated. Measure pulses and check reset, homing and startup direction before attaching the horn.
3. From the front, a horn pointing left must turn clockwise to lift. The sheet specifies clockwise for shorter pulses. The generic profile increases pulse width with Z. **The FS90 trial reverses that direction.** At 1,500 µs aim horizontally left. Check 1,658 µs at Z0 and 1,362 µs at Z4 unloaded, approaching gradually from centre. Stop for unexpected travel. [FluidNC](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Motors/RcServo.cpp) accepts descending endpoints. The Linux capture test verifies the loaded settings and motion commands. Measure actual GPIO32 timing separately.
4. With power off, fit the stock horn only if its spline, screw and axial stack fit. The STEP shows the **contact envelope**, requiring a smooth Ø2.4 contact centred 8.05 mm from the axis and Y −9. Nominal travel gives 0.19 mm free play at rest and 3.92 mm lift. Just 1° of indexing error shifts height by about 0.14 mm. Recheck with the real pen, confirm it settles freely on the page and clear the tie at full lift. If necessary re-index or shim the bracket and repeat the unloaded test. Do not drive into a hard stop.

```sh
python3 firmware/pen_profile.py motion /tmp/motion-fs90.yaml
python3 firmware/pen_profile.py dlc32 /tmp/dlc32-fs90.yaml
```

## Dress the lead

Leave the smoked insert off. Bond the two guide halves to the inclined front sill, spanning X −161 to +161 at Y −29 with a 0.2 mm joint near X −2. Align the running surfaces flush, deburr the joint and keep adhesive out of the groove. The flat floor faces upwards. Bond the green mast to the outer edge of the seat with its foot centred at local X +40.5, Y +2. Confirm the bond on a spare print first.

Try a 5 × 0.40 mm PET backing strip with three strands of [26 AWG silicone ribbon](https://thepihut.com/products/silicone-cover-stranded-core-ribbon-cable-4-wires-1-meter-long-1). Measure the actual stack against the 5.2 × 2 mm swept section. Allow the wires to slide relative to the strip as it rolls. Mark **233.69 mm between restraints** plus tails. Secure the lower tail at X +20, Z 102 on the rail and the upper tail to the underside of the mast at local X +27, Z 140. Both free runs leave their restraints to the left. Trial removable tape outside the rolling length. Never add a plug or splice in the moving bend.

The stock 200 mm lead alone is too short. Secure its connector on the carriage, clear of the moving collar and belt. Route the static extension separately. The STEP ends at the two restraints. The actual plug, pigtail, anchoring method and route back to the board still need fitting. Check [J8](../electronics/motion/) pin order and common return. At an assumed 0.15 Ω/m per conductor, 0.08 Ω total contacts and a 0.8 A transient, 0.8 m one way leaves **4.844 V** from 5.1 V. A 5.0 V source leaves **4.744 V**, below the 4.8 V trial target. Scope voltage at the servo under load, including controller reset and concurrent stepper motion.

## Where the bend actually goes

![Three predicted shapes of the lead and their maximum heights](pen-lead.svg)

The idealised CAD arc has a 19 mm radius. A flexible strip can bow **above** the upper clamp. The [elastic strip model](../sim/pen_elastica.py) minimises bending and gravity energy for 96 fixed-length segments with horizontal end tangents and a flat guide floor. It assumes 2 GPa stiffness and 10 g/m total mass. Across 27 carriage positions, the 0.40 mm trial reached 66.9 mm above the lower clamp at X +89.7. The smallest bend radius was 16.36 mm at the left end, about 1.22% outer fibre strain in the backing alone. The largest sampled energy slope was 9.4 mN. Refining to 160 segments at both ends and the peak changed predicted heights by up to 0.34 mm.

The [straight beam calculation](../sim/pen_lead.py) gives 14 mm sag with supported ends and becomes invalid for a free end. Neither model establishes fatigue life. Check for sideways buckling, friction, abrasion and plug movement by hand, then cycle under observation without paper or ink. Stop for whitening, a displaced loop, electrical dropouts or a change in X squareness.

Rebuild from the repository root with the full simulation environment and the [native capture binary](../firmware/motion.md). The [CAD check](../cad/pen_drive.py) exercises three X positions at two lifts and bounds the rigid additions through the full X stroke. The extra space checked against the fixed cabinet extends to Z 177. The bowed strip simulation is planar and excludes wire stiffness, transient whipping and twist.

```sh
python cad/pen_drive.py
blender -b --factory-startup --python-exit-code 1 --python cad/gallery_render.py -- pen_drive
python sim/pen_lead.py
OPENBLAS_NUM_THREADS=1 python sim/pen_elastica.py
python sim/motion_smoke.py --fs90
```
