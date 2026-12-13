# Record a physical tracking or repeatability trial

[One-way travel and paper expansion](paper-climate/) · [Two-row test sheet](paper-climate/rows.pdf)

![Linked paper drive and close-up of the pinch and grit wheel](hardware/grit.jpg)

Use a fresh folder for each sheet. The two tests are independent. The first qualifies the paper drive using two fixed pointers. The second compares the same ten 10 mm circles drawn over one another after assembly. Keep separate records for **80 gsm copy paper and 160 gsm cartridge paper**.

This [offline tool](../host/openplotter/measure.py) analyses measurements you supply. It never sends motion or claims a physical result from the simulator. It accepts measured coordinates, including pixel coordinates with independent reference marks. The separate [camera reader](witness.md) extracts the M1 return marks. Measuring overlaid pen traces still needs independent observations.

## Start a record

After [host installation](../host/README.md), run from the checkout root. Substitute your own date, paper weight and run identifier.

```sh
.venv/bin/python -m openplotter.measure plots/test-80-track-01 --init tracking
.venv/bin/python -m openplotter.measure plots/test-80-ring-01 --init rings
```

Each new folder contains blank CSV readings and `record.json`. Leave the generated structure intact. Fill in the following fields.

| Field | What to enter |
| --- | --- |
| `stock_gsm` | Paper weight as a number, for example 80 |
| `conditions` | Date, machine revision, gearing, roller pressure, calibration, feed speed, acceleration, paper type, pen if used and instrument setup |
| `evidence` | Names of original photos, annotated frames, instrument logs and machine settings stored with this run. Include how you estimated measurement error. |
| `point_error_mm` | Positive upper bound on the error of **one** reading in millimetres. For a ring use the combined two-dimensional position error. Leave as `null` if unknown. |
| `inspection` | Enter JSON `true`, `false` or `null` for each item. Use `null` for an unchecked condition. |

Estimate a conservative error bound by repeatedly measuring a known independent standard at several positions in the field and across the complete acquisition procedure. Include scale, focus, registration, point picking, quantisation and reference uncertainty. A display's last digit or an advertised scanner resolution cannot establish this bound. At 600 dpi one pixel spans approximately 0.042 mm. An error of one pixel per point can use most of the 0.10 mm repeatability allowance.

## A. Paper drive over 200 returns

**Use every return for the wheel comparison.** A short slip can disappear before the next scheduled stop. Start a fresh record with the denser sampling option.

```sh
.venv/bin/python -m openplotter.measure plots/test-80-dense-01 --init tracking --every-return
python3 firmware/shuttle.py --interval 1 > plots/test-80-dense-01/paused.nc
```

The optional motion file pauses after the first 199 returns and ends after the last. Review the [bench setup](bench.md#tracking-gate) before moving. Each restart can affect the result. For continuous operation use `--interval 200` with synchronised video of both marks, retaining a clear reference frame at every reversal. Record the method and speed separately. Avoid comparing a paused trial with a continuous trial as a wheel-only change.

The dense file needs the initial observation and **all 200 returns** in order. The ordinary worksheet uses 11 observations, useful for first setup. The analyser rejects a missing, extra or duplicated cycle. A synthetic regression test displaces the left mark by 0.32 mm on returns 43–46, then restores it. Sampling at 40 and 60 misses the entire excursion. The full record identifies return 43 as the first maximum even though the sheet finishes exactly where it started.

1. Follow the [tracking gate](bench.md#tracking-gate). Each cycle moves 180 mm out and 180 mm back. Use a single registered sheet for all 200 returns. Keep pointers fixed to the machine, one at each paper edge. Define positive displacement toward the operator at both sides.
2. At cycle zero, read both paper marks against their pointers. At each scheduled return, record the two signed values in `tracking.csv` without shifting the paper. Include the final reading after cycle 200. Keep the same origin and units throughout. Do not reset either reading at an intermediate stop.
3. Record the setup columns and note any slip, damaged paper or changes of conditions. The ordinary CSV has the same header and cycles as the [existing worksheet](tracking.csv). A completed copy can replace the blank file. Any populated stock values must agree with the record. Mark `full_speed` true only for the intended operating speed and acceleration.
4. Inspect the two edges, especially if the signed values diverge. Complete `no_visible_skew` and `undamaged`. The report reuses [the existing edge calculation](../firmware/tracking.py). It shows the peak-to-peak spread on each side, the cycle numbers of the minimum and maximum, the largest signed change between adjacent observations, its ending cycle, the signed final change and the spread of left minus right.

The limit is **0.20 mm at each edge**. Equal and opposite movements can disappear in the average, so the larger edge spread decides the numerical check. The difference spread is a diagnostic for skew. A pass covers only the sampled positions. It cannot establish what happened between them or check one-way travel scale.

## B. Ten superimposed ring passes

Use the [calibration sheet](calibration.md). Measure the **left** member of the upper-right pair. The right member is a single-pass line-width control. The pen returns to the left ring after each group of eight hatch lines.

**If only the final merged line is visible, set `resolved_per_pass` to false.** You can leave the coordinate cells blank. Inspect `single_visible_line` separately. Ten copies of the same scan or a difference in ink widths do not measure ten centreline trajectories.

For a measured trace, use time-resolved observations that identify each actual pass and the pen contact relative to the paper. Keep the imager clear of the moving mechanism. Retain the original time series with pass and vertex identifiers. Verify that motion blur, pen occlusion, paper movement and frame spacing are within your error budget. If a frame cannot locate the point, leave the numerical result unverified. Never assume an unresolved pass landed exactly on a previous one.

### Directly measured coordinates

Enter each `x,y` pair in millimetres in a single paper coordinate system with X right and Y up. Any shared origin works. Use the same origin across all passes. Do not subtract a separate fitted centre per pass. The blank CSV selects eight matching points per pass.

| Vertex | 0 | 9 | 18 | 27 | 36 | 45 | 54 | 63 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Position | right | upper right | top | upper left | left | lower left | bottom | lower right |

For all programmed vertices, initialise a new folder with `--init rings --full`. This records 73 observations per pass in five-degree steps, including the final return to the start at vertex 72. The report then includes the largest closure gap. A sparse check can miss a local defect. Use full traces for a claim about all programmed vertices.

### Pixel coordinates with independent fiducials

If the observations are in image pixels, initialise a new folder with the **measured** width and height of an independent reference rectangle in millimetres. Here 20 × 20 is illustrative.

```sh
.venv/bin/python -m openplotter.measure plots/test-160-camera-01 --init rings --reference-mm 20 20
```

Use independent marks on the same plane as the paper, ideally bracketing the ring. Do not use the plotted circle or frame as its own scale. In `references.csv` enter one set of four pixel-coordinate pairs for each pass.

| Mark | Position in the reference frame | CSV columns |
| --- | --- | --- |
| O | Lower left, origin | `ox,oy` |
| X | Lower right, width along +X | `xx,xy` |
| Y | Upper left, height along +Y | `yx,yy` |
| C | Upper right, independent check | `cx,cy` |

Enter the circle samples in `rings.csv` in pixels using that same image frame. The first three marks correct translation, rotation, axis scale and shear, including downward image Y. The fourth tests the resulting map. A residual greater than the declared point bound prevents a numerical pass. Near-parallel reference axes, grossly wrong circle dimensions and mislabelled directions trigger input errors.

**Use one coordinate frame per pass.** If paper moves relative to the camera during a pass, register every observation to the paper first and use direct millimetre coordinates instead. A single affine transform per pass cannot correct that motion, perspective or lens distortion.

The tool checks all 45 pairs of passes at every corresponding vertex and reports the largest Euclidean separation, pass numbers and location. The sampled diameter range is diagnostic. The limit is **0.10 mm** with a visually single continuous line. Check scale, squareness, curves and the pen lift separately.

## Evaluate and archive

```sh
.venv/bin/python -m openplotter.measure plots/test-80-track-01
.venv/bin/python -m openplotter.measure plots/test-80-track-01 --save
.venv/bin/python -m openplotter.measure plots/test-80-ring-01 --save
```

The first command previews the JSON report. The others write `result.json` once. Existing records are never overwritten. Keep the raw files and evidence with the report. It includes a SHA-256 digest of each consumed JSON and CSV input. Photos and narrative claims require manual review. If you correct a saved measurement, create a new folder and note the previous run identifier.

For measured spread S and single-point bound U, the conservative interval is **max(0, S − 2U) to S + 2U**. Two points contribute to each difference. For example, 0.09 mm measured with U = 0.01 mm spans 0.07–0.11 mm, so the ring check remains unverified.

- **Pass** requires an upper bound within the limit, the specified stock, completed evidence fields and affirmative inspections.
- **Fail** means the lower bound exceeds the limit or inspection found visible skew, damage or a visibly split ring.
- **Unverified** covers uncertainty overlapping the limit, incomplete inspections, unresolved passes, an inadequate reference check and checkout-only runs.

Exit status 0 means a pass for this record, 1 means fail or unverified and 2 means invalid input. A missing required sample is invalid when the record claims the data are resolved. The generated files contain no acceptance evidence until completed with actual measurements.
