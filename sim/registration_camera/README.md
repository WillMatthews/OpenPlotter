# Measure the plotter with a phone

[Print the A4 grid](grid.pdf) · [Original synthetic JPEG](frame.jpg) · [Marked-up result](annotated.png) · [Example line profiles](profiles.svg)

![Example fitted frame with pen deviations in paper coordinates](profiles.svg)

Use an existing phone, a rigid support, diffuse light and black ink. Start with the pen rectangle if you have a complete plotter. Start with the fixed targets if you are testing the grit drive alone. The reader runs locally on still photos. It never moves the machine. **All results shown here come from synthetic images.** No phone, print, stock or plotter has been qualified.

| Question | Capture | What anchors the numbers |
|---|---|---|
| Does the pen draw a 250 × 180 mm rectangle with square corners? | `frame` reads a single photo after removing the sheet. | A reference grid printed on the same sheet by an independent printer. |
| Does either edge slip as the machine reverses? | `track` reads the original [M1 witness](../../docs/witness.md) photos plus two separate grid exposures. | Four marks fixed to the base in every frame. Two more fixed marks check the solution. |
| Is a grid photo usable? | `grid` checks a single still, no pen needed. | The known grid dimensions and 22 dots excluded from the optical fit. |

A grid attached to the paper moves with it. It cannot establish where the machine was. Conversely, a good return to the same two dots can conceal a wrong one-way travel scale. Keep both records.

## Try the supplied example

Use the [full simulation environment](../../docs/simulation.md) from the repository root. Choose a fresh output directory each time. No OpenCV, phone app, cloud service or camera API is required.

```sh
.sim-env/bin/python -m sim.registration_camera frame sim/registration_camera/frame.jpg plots/phone-demo
```

The deliberately distorted pen rectangle yields approximately 250.470 and 250.473 mm across, 180.377 and 180.369 mm vertically and a 0.512 mm diagonal difference. In `profiles.svg`, adjacent samples are 1 mm apart on the nominal pen path. A rising vertical-side trace means the pen moved further right as you read down the paper. Bow is the largest sampled departure from that side's own straight line. The line charts retain offsets and slopes relative to the grid.

## Print and photograph

1. Print [grid.pdf](grid.pdf) at actual size on flat A4, landscape and single sided. Disable borderless expansion and fit-to-page. Use an independent printer. A copy shop can print the master. Allow the stock to settle in the test room. Use a fresh copy on each stock for pen trials. The extra dot in the upper left is an orientation key.
2. Verify the centres of the two extreme dots of the middle row, nominally **268 mm apart**. On the centre column the first and last dots are **150 mm apart**. Check several parallel rows and columns. The four isolated outer corners span 268 × 188. Measure with a calibrated instrument if comparing to limits. Supply actual middle spans with `--span X Y` in mm. The default is `--span 268 150`. Reprint if either differs by over 1.5%, scales vary across the page, the diagonals disagree or the stock curls. Ordinary rulers can reveal gross shrinkage but cannot qualify these tolerances.
3. Put the phone overhead, main rear camera parallel to the page. Use landscape 4:3, no mirroring, digital zoom, stabilisation, portrait blur, document correction or perspective filters. Lock focus, exposure, resolution and lens selection. Use a rigid restraint clear of travel, a timer or remote shutter, and diffuse lighting from both sides. Keep the sheet flat on a matte surface. Photograph the entire sheet. A well-focused 3,840 px image spanning 372 mm samples about 0.097 mm per pixel. The minimum accepted is 5 px/mm.
4. Save original single JPEG or PNG stills. EXIF rotation is applied. If necessary export HEIC to full-size PNG without edits. Preserve the originals. Keep the optical centre at the image centre. Do not crop the images used for measurement. Centre the grid and level the rows to within about one degree. A useful starting estimate for `--field-mm` is **297 × image width in pixels / imaged sheet width in pixels**. Aim within 2%. Use 342 mm for a loose A4 shot, 372 mm for M1. The reader accepts 315–450 mm for paper and 352–450 mm for M1 with at least 212 mm visible vertically.

```sh
.sim-env/bin/python -m sim.registration_camera grid plots/grid.jpg plots/check-grid --field-mm 342
```

Inspect `alignment.png` at full resolution. Teal rings enclose the fitted dots. Purple rings are controls. If an expected point is missing, verify the upper-left key, framing, shadows, ink and orientation before retaking. Flatbed scans, ultra-wide images and electronically reframed videos need their own validation.

## A. Check the pen on paper

![Synthetic pen rectangle with grid fit in teal, independent check dots in purple and traced ink in orange](annotated.png)

Follow the [frame-only check](../../docs/calibration.md), including the dry run. Use a dry preprinted grid for the actual plot. Keep the orientation key upper left with the rear edge at the top. Use a fine, dark, consistent stroke, roughly 0.3–0.5 mm. Avoid the full calibration pattern on this page. Extra strokes can obscure dots or cross the fitted lines.

```sh
.sim-env/bin/python -m openplotter.calibration --frame-only
# After plotting frame.nc, let the ink dry and photograph the sheet flat.
.sim-env/bin/python -m sim.registration_camera frame plots/ink.jpg plots/phone-01 --field-mm 342
```

The [installed origin](../../docs/motion.md) gives nominal frame edges 23.5 mm from each short edge, 19.5 mm from the rear and 10.5 mm from the front. In `capture.json`, A is lower left, B lower right, C upper right and D upper left. Paper coordinates start at the centre of the printed grid, **positive right and down**. `shift_mm` includes loading error and grid placement on the stock. Distances are independent of a shared translation.

The reader samples grey values normal to the expected line every millimetre, searches ±4 mm, estimates the centre of each ink profile by darkness weighting and intersects independently fitted straight lines. It rejects weak, split, clipped or unusually broad profiles and sampled bow over 0.35 mm. The outermost 6 mm at each end are excluded to avoid neighbouring strokes. Inspect the corners and closure manually. A rounded corner, gap between sample points or asymmetric bleed can escape the fit. A merged line cannot reveal the individual passes of the [ten-ring test](../../docs/measurements.md).

For a separately established radial error bound **b** on each fitted corner, the worst-case span error is 2b and the error on the difference of diagonals is 4b by the triangle inequality. Use `--corner-bound-mm` only with such evidence. The optional calculation compares each span with ±0.20 mm and diagonal difference with 0.30 mm. It reports unresolved whenever the uncertainty interval crosses a limit. For instance b = 0.05 mm leaves just 0.10 mm nominal deviation for each span and 0.10 mm diagonal mismatch. Without a bound all checks remain unverified.

## B. Check paper motion on the open M1 drive

![Synthetic crop with four fitted fixed marks, two fixed controls and two moving paper dots](motion.png)

Use the [existing witness targets](../../docs/witness.pdf), [printed supports](../../cad/out/witness/reference.stl) and [setup measurements](../../docs/witness.md). The three-dot columns sit on level fixed stands centred at X ±166, Y144. The two moving dots are 270 mm apart. Take unmirrored stills facing the rear. The symmetric witness marks alone cannot detect a left/right swap. Verify signs with an independent known displacement.

1. With the drive at rest and no moving sheet installed, temporarily lay the separate camera grid flat, centred on the middle fixed marks' row. A thin rigid backing can support the overhanging rear edge. Keep the stands fixed and clear of the grid. Use the same plane and locked camera settings as the return photos. Capture `before.jpg`. Remove grid and backing completely.
2. Load the **two-dot witness sheet** at the M1 datum and follow the [supervised 200-return test](../../docs/measurements.md). Photograph the stationary initial position and every settled return. Save only `000.jpg` through `200.jpg` in `plots/returns`. No resetting the paper, renumbering missed returns or filling gaps. A coarse setup run can instead use `--interval 20` with 000, 020, …, 200. A coarse run [can miss temporary slip](../../docs/registration-trials.md).
3. After the final reading, with motion stopped, remove the test sheet and replace the original calibration grid and support for a fresh `after.jpg`. Leave the phone, stands and settings in place throughout. Use identical full image dimensions. Retain all raw files separately.

```sh
.sim-env/bin/python -m sim.registration_camera track plots/before.jpg plots/after.jpg plots/returns plots/phone-track --field-mm 372
.sim-env/bin/python -m sim.registration --csv plots/phone-track/tracking.csv --spacing 270 --plot plots/phone-track/returns.svg
.sim-env/bin/python -m openplotter.measure plots/phone-track
```

Check `before.png`, `after.png`, `alignment.png` and `extreme.png` and inspect original stills at **both** extrema of each edge. The extreme preview shows the largest absolute edge change from the first photo. The four outer fixed dots define a new perspective transformation per photo. The middle two fixed dots independently check it. Only orange marks travel with the sheet. The lens model alone transfers from the two grid exposures.

`tracking.csv` gives each signed change since the initial frame, positive toward the operator. `capture.json` records source hashes, measured image centres, corrected positions, lateral and longitudinal shifts, stationary checks and relative yaw in degrees, clockwise positive. The file-hash check catches exact duplicates only. Use the [physical record](../../docs/measurements.md) to document stock, speed, independent error and inspection. The report starts unverified. The numerical gate is the larger edge's peak-to-peak range plus twice the single-reading error bound, at most 0.20 mm. A settled trial cannot verify an uninterrupted reversal, one-way travel or repeatability of the pen.

## Establish what the phone can resolve

- Keep a small independently measured target flat at the actual dot height. With the phone locked, take repeated static captures and move that target at each paper mark through known positive and negative steps around 0.10, 0.20 and 0.40 mm. Check both axes and several intermediate positions with a calibrated indicator or stage. Repeat after replacing the grid. Include movement of the stands, settling time, remounting and measurement-reference uncertainty. Verify corner positions separately on a rigid known rectangle for the pen test.
- On each side compare observed changes against the independent readings. Use a conservative bound covering worst discrepancies, uncertainty of the reference, untested conditions and run-to-run changes. Use the full acquisition and extraction chain. For pen dimensions include grid scale and shear, stretch with humidity, ink asymmetry, local bow and extrapolation to corners. If a bound cannot be justified, keep the result unverified.
- A low grid residual cannot establish scale. In a synthetic counterexample, printing a 268 × 150 span as 267.2 × 150.3 kept all held-out errors below 0.04 mm. The nominal-scale reader nevertheless measured a 250.47 mm pen line as over 251 mm. Supplying the independently measured spans restored the result within 0.02 mm. Uniform skew of the reference can likewise disappear into the perspective fit.
- Perspective correction assumes a flat scene. At radius 135 mm and 350 mm camera height, 0.10 mm of sheet lift alone can cause roughly 135 × 0.10 / 350 = **0.039 mm** apparent radial shift. Both stands slipping together can look like paper motion. Verify the fixtures independently.

## Model and regression tests

[Optics](optics.py) locates the four outer dots on a reduced copy and uses their positions solely to seed full-resolution searches. The [original witness spot detector](../witness.py) estimates the 68 dark-disc centres with grey weights. A projective transformation and two radial coefficients are fitted jointly to 46 centres. For ideal projected coordinates q measured from the image centre in half-width units, the distorted location is q × (1 + k₁r² + k₂r⁴), with r = ‖q‖. The remaining 22 dots check the inverse mapping. Maximum dot error above 0.12 mm or held-out RMS above 0.055 mm rejects the grid. This centre-fixed lens model omits decentring, tangential distortion and local software warping.

For tracking, the two fitted radial corrections must agree within 0.15 mm equivalent displacement over the tested field. Their coefficients are averaged. The outer M1 dots lie slightly beyond the calibration grid's corner radius. Check this extrapolation physically. The [reader](__main__.py) rejects fixed control errors above 0.35 mm, control movement above 0.04 mm, displacement over 4 mm from the expected paper locations, missing frames, changed resolution and identical files. These thresholds detect suspect acquisitions. They do not bound the true point error.

```sh
.sim-env/bin/python -m unittest sim.registration_camera.test_camera
.sim-env/bin/python -m sim.registration_camera.synthetic
```

The [renderer](synthetic.py) rebuilds the printable PDF, JPEG, previews and example profile chart in this folder. The [tests](test_camera.py) exercise 3× supersampled raster scenes, oblique projection, opposite radial distortions, a small unmodelled tangential term, illumination gradient, blur, noise and JPEG compression. In four rendered pen fixtures the largest recovered corner error was below 0.010 mm. The synthetic 11-frame sequence moved the camera and imposed +0.320 and −0.100 mm final changes. The reader recovered +0.324 and −0.095 mm. Tests also reject a mirrored grid, absent dot, missing ink, curved line, shifted reference, changed lens and duplicated frame. When Poppler's `pdftoppm` is installed, an independent rasterisation test reads the actual print master. None of these numbers describes a physical phone's accuracy.
