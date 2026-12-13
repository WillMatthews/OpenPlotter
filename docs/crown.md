# Match the deck to a wrapped grit pair

**Keep the paper at Z54.30.** On the nominal [M1](bench.md), the grit wheels stand 0.20 mm above the deck. A thin film on a 16 mm collar can erase almost all that height. The [cheek generator](../cad/crown.py) moves the two bearing seats together to compensate. It leaves the deck, pinch pivots, release bore, pen, registration windows and feeder at their existing coordinates.

[![An example wheel of 16.30 mm diameter needs a 0.15 mm increase in bearing height. A 0.30 mm feeler fits beneath a bridge on two 0.50 mm feet when the crown stands 0.20 mm above the deck.](crown.svg)](crown.svg)

## When to change the cheeks

1. Use the [wheel selection and wrap procedure](grit-sourcing.md). Screen the installed pair with the gauge below if the machine is already built. Keep existing cheeks if the assembly passes and the sheet actually feeds. Local print, deck and fit errors can exceed the proposed adjustment.
2. For a fresh build, measure the **physical outside diameter** of each finished wheel across several angles, including the socket and seam. Use the same light measuring pressure each time. Check eccentricity separately against the rotating shaft. If the two wheels run true and match, enter their mean. Nominal abrasive grade, loaded feed per turn and bare collar OD do not give this dimension.
3. Use only the standard 11 mm upper wheels at X ±143, 8 mm grit faces, Ø8 shaft, 608 bearings and **16.20–16.80 mm finished OD**. Keep the original `GRIT_OD = 16.6` and `SHAFT_Z = 46` in [rig.py](../cad/rig.py). This procedure supersedes changing those constants or trimming the deck for a complete machine. Never mix an original cheek with an offset one. An unmatched wheel pair needs remaking first.

The offset is `(16.60 − physical OD) / 2`. It applies to the bearing recess and concentric clearance hole. Reprinting two local supports avoids moving either the shaft's pivot neighbours or the large sheet-handling assembly. Whole-foot shims would also move the pivot and, on the pocket machine, the release journal. The optional 5 mm narrow pinch arrangement and nonstandard shafts are outside this kit.

| Example OD | Crown with original supports | New shaft Z | Motor Y, 3:1 | Crown with new supports |
|---:|---:|---:|---:|---:|
| 16.20 | 0.00 | 46.20 | 65.787 | 0.20 |
| 16.30 | 0.05 | 46.15 | 65.803 | 0.20 |
| 16.60 | 0.20 | 46.00 | 65.848 | 0.20 |
| 16.80 | 0.30 | 45.90 | 65.879 | 0.20 |

All dimensions are in mm, before gravity, preload or manufacturing errors. The driven pulley rises with the shaft. The motor slides along its existing slots by at most 0.062 mm to preserve the original pitch length. Set the actual tension and check the hub and guard by hand. The minimum calculated web between a Ø22.10 bearing seat and the Ø8.20 release journal is about 1.26 mm. Inspect this thin wall after printing and after seating the bearing. Reject cracks, loose bores and excessive press fits. The geometry check does not establish material strength.

## Generate the parts

Run from the repository root in the [CAD environment](../README.md). Substitute the measured diameter. The first command checks geometry without writing anything. The second needs a **new directory**. Choose just the variant you need.

```sh
.cad-env/bin/python cad/crown.py 16.30 --kind m1
.cad-env/bin/python cad/crown.py 16.30 --kind pocket --out crown-pocket-1630
```

| `--kind` | Replacement parts | Use |
|---|---|---|
| `jig` | `cheekL.stl`, `cheekR.stl` | [Hand jig](jig.md). The handwheel, shims, collars and clamp follow the shaft. |
| `m1` | `left_cheek.stl`, `right_cheek.stl` | Standard manual 60:20 drive, including the hand-fed cabinet. |
| `direct` | Same plain supports | 20:20 economy drive. Different belt and motor location. |
| `pocket` | Same filenames, **with journal holes** | [Common grip release](release.md) with the 60:20 drive. Retain its matching left wall, cams and pivot hardware. |

Each export includes a `changed.step` overlay in assembly coordinates. Hide the original parts with the same names before superimposing it. Only the two STL cheeks are new printed parts. They sit outside-face down. Retain the existing [fit coupon](jig.md), check the bearing recess support in the slicer and label the finished supports as a pair. Keep both the Ø22.1 seat and Ø17 relief concentric. Slide the shaft through the bearings before fully tightening the base screws. Confirm free rotation, axial retention and release travel.

## Measure the installed crown

Use a straight metal bridge and measured shim stock. A printed thickness gauge is unsuitable for deciding hundredths of a millimetre. The [gauge model](../cad/crown.py) checks the space occupied by the following trial arrangement.

1. **Isolate power**, remove paper, park the pen away and secure the pinch in its raised position. Work before fitting the covers if needed. Fit the belt and set tension for the full-width test. Keep fingers clear of the spring. Never power the drive with a gauge in the machine.
2. At the centre of the grit track, support a straight **50 × 8 × 0.80** bridge along Y on two equal **8 × 6 × 0.50** feet centred at Y ±18 on clean deck. On the jig use X0. In M1 check X−143 and +143 separately. Check flatness and actual foot height on a common reference first. A rocking foot, bowed bridge or dirty adhesive residue invalidates the reading.
3. Measure the gap over the wheel with a narrow, clean feeler from the inboard side. The model reserves a 20 × 8 tip, 0.30 thick at nominal height. Do not force it, abrade the strip or flex the bridge. **Height above deck = measured foot thickness − gap.** A 0.30 gap with 0.50 feet gives 0.20. If access is poor use a stand-mounted indicator referenced to both deck lands. Check the shaft stays seated consistently.
4. Lift the gauge clear before indexing the wheel. Sample at least 12 angles and both sides of each screw and seam. Repeat after remounting the bridge. Include the smallest and largest readings across all samples. Check actual deck level under the pen independently. The bridge only references the nearby deck.
5. Measure extra loss under load separately, with the gauge removed. A fixed indicator touching the shaft close to the wheel can compare the raised position against both pinches loaded on scrap, at the same shaft phase. Repeat at both sides. Allow for bearing movement, contact compression, paper, deck flex and measurement error. The [shaft study](mechanics.md) predicts about 0.035–0.036 mm downward motion at a 10 N load per wheel for a full-width steel shaft. The short jig has different supports. That calculation alone cannot bound the entire loss.

## Screen the tolerance stack

The proposed **0.10–0.30 mm** installation window allows ±0.10 around the 0.20 design value. It is an initial geometry screen. It reserves a positive rise above nearby supports while limiting how far the paper bends over the wheel. There is no measured feed guarantee for this interval.

The nominal Ø22.1 printed recess around a Ø22 bearing alone permits 0.05 mm radial movement. A 0.04 mm wheel OD error adds 0.02 mm height error. Combining those with 0.04 mm of relative deck error gives 0.11 mm before shaft bending. This is why an installed reading matters. Errors already represented in the measured extrema should only be counted once.

```sh
.cad-env/bin/python cad/crown.py 16.30 --kind m1 \
  --installed 0.18 0.22 0.19 0.21 --uncertainty 0.02 --drop 0.04
```

The four readings are **left minimum, left maximum, right minimum, right maximum**. Enter a conservative symmetric bound for gauge error, repeatability and missed angular peaks. Enter an additional nonnegative downward allowance for applying the pinch load. Include any possible upward motion in the symmetric bound. The example spans 0.12–0.24 after allowances. A 0.07 load loss would reduce the lower bound to 0.09 and trigger a hold. These are example readings. A failed screen exits with status 1 before export. Invalid input exits with status 2.

If both sides are low, check the seated bearings and actual deck before reprinting. A defect confined to one side suggests local support, hub or wrap trouble. A periodic fault suggests runout or a joint. Do not tilt the shaft or use differential spring pressure to conceal skew. Check loaded travel independently, then use the [two-edge tracking gate](bench.md#tracking-gate) on both paper stocks. The printed steps/mm estimate uses geometry only.

## Repeat the checks

```sh
.cad-env/bin/python cad/test_crown.py
OPENPLOTTER_CROWN_FULL=1 .cad-env/bin/python cad/test_crown.py -v
```

The quick tests check 61 diameters per belt ratio, nominal seat identity, gauge fit and acceptance limits. The extended tests check the two OD extremes in the hand jig and both drives, multiple lifts and wheel angles, the open grip gauge, STL mesh closure, print bounds and STEP readback. They also compare the changed solids against the [installed pocket assembly](../electronics/installed/) including board parts, connector reservations and optical paths at draw, registration, handoff and eject. The ejection endpoint omits the released page as in [shelf.py](../cad/shelf.py). These are discrete rigid poses. Installation access, cable slack, intermediate motion, actual pulley flanges, print errors and running behaviour require bench checks.
