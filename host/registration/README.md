# Does the paper come back to the same line?

[Print the A4 target](target.pdf) · [Try a simulated flatbed scan](flatbed.png) · [Try a simulated phone photo](phone.jpg)

Each group has two outer dashes and a middle dash. OpenPlotter draws the outer pair on the way out, reverses once, then fills the gap on the way back. **A visible step at the middle dash means that the two visits landed at different heights.** Read both sides at seven positions across 180 mm of travel. Opposing errors can almost disappear in the average.

![Page orientation and seven paired measurements with an enlarged example of a displaced return dash](example.svg)

The plot above uses synthetic ink on a raster of the [actual PDF](target.pdf). At Y 97.5 the left return lies 0.303 mm towards the rear, the right 0.121 mm towards the front. The mean is only +0.091 mm. No physical accuracy or paper handling performance has been established.

## Try it without a plotter

Use the repository root and the [simulation environment](../../docs/simulation.md#reproduce-locally) or the [host environment](../README.md) with NumPy and SciPy available. The examples use the simulation environment. Choose a new folder for each run. All commands work offline and only create files.

```sh
.sim-env/bin/python -m host.registration.ladder read host/registration/flatbed.png plots/ladder-scan
.sim-env/bin/python -m host.registration.ladder read host/registration/phone.jpg plots/ladder-phone --field-mm 342
```

Start with `profile.svg`. Check the full-resolution `alignment.png` for every dash. Teal circles surround reference dots used in the optical fit. Purple circles indicate independent checks. Blue centre marks indicate outward strokes and orange the return. Both passes use **one black pen**. Keep the raw capture with `rows.csv`, `result.json` and your notes about sheet, humidity, wheel pair, pressure, pen, speed and support. The JSON records the source SHA-256, fitted geometry, profile range and signed results. Scan pixel coordinates include the recorded white padding.

## Make one physical record

1. **Print** [target.pdf](target.pdf) on an independent printer, single-sided landscape A4 at **100% / actual size**. Disable borderless expansion, scaling and fit-to-page. Keep the extra dot upper left. Let the print dry and the stock settle flat. Do not plot the reference dots with OpenPlotter.
2. **Measure** centre to centre along the middle row from the first dot to the last, nominally 268 mm. Check the middle column from first to last, nominally 150 mm. Compare several parallel rows and columns. Repeat the print if the scale varies, the diagonals disagree, marks are clipped or either span differs by over 1.5%. Record the actual middle spans. A ruler can reveal gross errors but cannot establish a small uncertainty bound.
3. **Prepare** a fresh job with the command below. Check `pen.png`. The generated `ladder.nc` preserves the order of all 43 marks, including the single top-centre turnaround. The virtual controller takes about 211 seconds. An SVG optimiser could destroy that order.
4. **Plot** only on a [commissioned machine](../../docs/calibration.md). Follow the dry run and loading procedure, verify park and registration, remove both squaring keys and keep both pinches engaged. Check the whole path without the pen first, including the turnaround at machine Y 193, then use a fine dark 0.3–0.5 mm pen. Keep the rear label away from you and the front towards you. Run the manual NC file once without changing the origin. Verify Idle at park before removing the sheet. Let the marks dry flat. Record interruptions separately and start a fresh sheet after a hold.
5. **Capture** the whole page and read it using the appropriate command. Measure both spans again at capture and replace 268 and 150 below with those readings. Keep the earlier readings to check [changes in the paper](../../docs/paper-climate/). Check the marked-up result before interpreting it.

```sh
.sim-env/bin/python -m host.registration.ladder make plots/ladder-job
# After plotting and drying, choose ONE of these capture methods.
.sim-env/bin/python -m host.registration.ladder read plots/scan.png plots/read-01 --span 268 150
.sim-env/bin/python -m host.registration.ladder read plots/photo.jpg plots/read-02 --field-mm 342 --span 268 150
```

| Capture | Setup |
| --- | --- |
| Flatbed | Full 297 × 210 mm scan area at 300 or 600 dpi. Save a greyscale or colour PNG, landscape and upright. Disable automatic cropping, deskew, thresholding and sharpening. Omit `--field-mm`. The reader adds a white search margin without resampling the scan. |
| Phone | Photograph the entire page flat with the main camera nearly parallel, centred and level. Use diffuse light and preserve the uncropped JPEG or PNG. Avoid perspective correction and wide-angle modes. Estimate `--field-mm` as 297 times image width divided by the apparent sheet width, both in pixels. Aim near 342 mm, at least 5 px/mm, following the [camera setup](../../sim/registration_camera/README.md#print-and-photograph). |

If fitting fails, inspect the orientation dot, page flatness, print size, missing dashes, skew and ink spread. Each 6 mm dash needs an intact central 2 mm band close to its expected X. The search extends ±3 mm in Y with a guard at each end. Inspect larger errors directly and retain failed attempts. The detector can miss damage outside its sampled band and can mistake unrelated ink for a mark.

## Interpret the evidence

The **positive direction is towards the rear**, up the photo. All reported coordinates and errors are millimetres. Y 7.5 is the first row near the front. The pen visits Y 187.5, turns at Y 193 and returns through those rows in reverse order. The measurements are made at X ±116 mm about the paper centre, 232 mm apart, inside the wheel tracks.

| Reading | Meaning |
| --- | --- |
| `first`, `last`, `out` | The two outer dashes are 8 mm either side of the middle dash. Average their signed errors to estimate the outward error at the middle. This cancels a linear tilt across the group. Inspect the outer split for unexpected local slope. |
| `back`, `change` | The central dash gives the return error. Change is back minus out. A shared loading offset cancels. |
| `common`, `differential` | Mean of both changes and right minus left. A large difference suggests inspecting alignment, grip and paper support before adjusting feed scale. A small mean alone is inconclusive. |
| Span error | Difference of endpoint errors at Y 187.5 and 7.5 for each side and each direction. Positive means longer than 180 mm along grid Y. A repeatable scale error can coexist with little change on reversal. |

The existing [camera grid fit](../../sim/registration_camera/optics.py) uses 46 printed dots to fit a planar projection with radial distortion and holds 22 out. The pen plays no part in the fit. Eleven profiles across each dash give a median darkness-weighted centre. Weak, split, overly wide or inconsistent profiles stop analysis. A separate check looks for at least 0.4 mm of clear space between adjacent dashes. A continuous line through all three positions could otherwise look perfectly registered.

**Uncertainty remains unknown by default.** The number of displayed decimals, 0.05 mm profile sampling and grid residuals cannot establish mark accuracy. Check independent known offsets at both edges with the same printer, stock, imaging system and stroke. Include print distortion, paper movement, blur and repeat measurements. Only supply `--bound-mm b` if there is evidence that every individual signed Y error is measured within ±b. Then outer mean error is bounded by b, edge change, common change and span error by 2b, and differential by 4b. For example, b = 0.05 mm gives ±0.10 mm per change and ±0.20 mm on the differential. A shift whose interval includes zero has unresolved direction.

All dashes run left to right. The two sides are visited sequentially. Local curvature, paper movement during a row, pen drag, lost motion and stock distortion can all contribute. This diagnostic samples **one reversal**. Keep the [200-return tracking record](../../docs/measurements.md), [frame geometry](../../sim/registration_camera/) and visual damage checks separate.

## Reproduce the fixtures

```sh
.sim-env/bin/python -m unittest host.registration.test_ladder -v
# Maintainers only. This rebuilds target.pdf using ReportLab.
.sim-env/bin/python -m host.registration.target
# Requires Poppler's pdftoppm. Use a new output folder.
.sim-env/bin/python -m host.registration.fixture plots/ladder-synthetic
```

The fixture rasterises the printed PDF at 300 dpi and adds marks from the real virtual toolpath. It includes loading shift, a 0.0015 slope, a +0.216 mm error over 180 mm, +0.30 mm left and −0.12 mm right on return. The phone case adds perspective, uneven lighting, blur, noise and JPEG compression. Both bundled images recover every per-edge change within 0.013 mm of this particular injection. This is a software regression result. The tests also cover opposite signs, clipped and mirrored inputs, missing or split marks, excessive width and invalid bounds.
