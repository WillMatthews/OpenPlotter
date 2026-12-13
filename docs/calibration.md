# Calibrating a landscape A4 plot

[Check grain direction and moisture before changing steps per millimetre](paper-climate/). The printable one-way target separates scale from return error.

Use this after the [paper tracking test](bench.md) and [controller checkout](../firmware/README.md). The generator writes standalone files for the **260 × 195 mm** working area. No physical measurements have been taken.

![Generated calibration drawing](calibration.png)

## Make the files offline

Install the [host package](../host/README.md). From the repository root run

```sh
.venv/bin/python -m openplotter.calibration --frame-only
.venv/bin/python -m openplotter.calibration
```

Look in `plots/` for `frame.nc`, `calibration.nc` and their matching previews. Use `--out DIRECTORY` to keep separate versions. The files use the same limits, feeds and pen motion as the host. The generator works directly in millimetres and keeps all ten passes. Neither command connects to the machine. Measure ink on paper, since the PNG is only a preview.

## Establish scale and squareness

1. Use a fine pen, a fresh sheet and manual registration. Keep the batch feeder out of the test. Start with 80 gsm copy paper and repeat on 160 gsm cartridge stock. Register the rear edge 198 mm behind the grit wheels for the integrated carriage. Check `Idle` and machine position `2,0,4`. The pen must be up.
2. With the pen removed, run `frame.nc` through FluidNC's local file interface and check the path. The frame corners occupy machine X7 to X257 and Y7.5 to Y187.5. The file ends parked at X2 Y0 Z4. Stop if the sheet slips, buckles or approaches a mechanical obstruction.
3. Fit the pen and repeat on a fresh registered sheet. Let the ink dry. Lay the sheet flat without stretching it. With the rear edge at the top, label the corners A at lower left, B at lower right, C at upper right and D at upper left. Measure centreline to centreline at the intersections. Use an instrument with enough span for a 308.058 mm diagonal and resolution finer than the tolerance. A 300 mm ruler cannot measure either diagonal in one span.
4. Check the readings below. If opposite sides disagree, inspect tracking, wheel pressure and belt play before changing the scale. If the diagonal difference persists on a second sheet, check that the rail and shaft are parallel and the feed is square. Adjust the mechanical alignment first.
5. For a consistent scale error, multiply the current steps/mm by the target length divided by the mean of the two parallel sides. For example, 80 steps/mm and a measured X mean of 249.50 mm give **80.160 steps/mm**. Update one axis at a time, re-home and retest. Save the previous setting and the measured change. A scale factor cannot correct variable slip.

| Measurement | Target | Acceptance |
|---|---:|---|
| AB and DC | 250 mm | Each within ±0.20 mm |
| AD and BC | 180 mm | Each within ±0.20 mm |
| AC and BD | 308.058 mm nominal | Absolute difference ≤0.30 mm |

## Check repeats, curves and pen lift

Run `calibration.nc` on another fresh registered sheet. It includes the same frame. With the large rings on the left, inspect the following areas.

| Area | Expected marks | What to check |
|---|---|---|
| Left | Concentric diameters 2, 5, 10, 20, 40, 80, 120 and 150 mm | Smooth arcs with no visible facets, steps or gaps at closure |
| Upper right pair | Two 10 mm circles. Left receives ten passes, right one | Single continuous line on the left with centreline spread ≤0.10 mm |
| Middle right | Eight columns by six rows of stationary pen contacts | All 48 present with no double dots, tails or blobs |
| Lower right | 80 separate horizontal strokes, each 63 mm long at 0.75 mm pitch | Both ends aligned, with no missed starts, joins between strokes or ink on travel |

The pen returns to the repeated circle after every eight hatch strokes. The long repositioning moves expose drift. Compare the left ring with the single-pass control using a calibrated magnifier or a close-up with a scale in the same plane. Ink broadening can masquerade as motion error. If the strokes cannot be resolved, record the numerical result as **unverified**. For a direct measurement, capture each pass with a fixed calibrated camera when the sheet returns to the same position. Measure the maximum separation of corresponding centreline points across the ten passes. Check the pen sleeve for binding and adjust lift or settling time if the dots or alternating hatch starts fail.

## Record one row per sheet

Keep photos and the exact configuration alongside the results. Include paper stock, pen, roller pressure, steps/mm, speed and acceleration. Repeat at the intended drawing speed after tuning. These checks cover plotting accuracy and pen behaviour. Feeder reliability, long runs and noise need separate trials.

| Sheet | AB / DC | AD / BC | AC / BD | Diagonal difference | Repeat spread | Curves, dots and hatch | Next change |
|---|---|---|---|---|---|---|---|
| 80 gsm | | | | | | | |
| 160 gsm | | | | | | | |
