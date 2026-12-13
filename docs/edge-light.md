# Check the edge detectors against a square

![A sloping sheet can produce almost simultaneous electrical transitions](edge-light.svg)

**Timing alone can accept a skewed page.** In this simulation the right edge arrives 0.32 mm late. A more sensitive detector at the right trips 0.402 mm earlier than the left relative to its own centre. The inferred error changes sign and looks small enough to proceed. We reproduced this in the [transport controller](../firmware/transport_control.py) with the [synthetic sensor bench](../sim/test_edge_light.py). The new optional check holds that sheet using calibration bounds. The production behaviour of these sensors remains unknown.

## What to measure

Use two [reflective boards](../electronics/paper/) with the intended deck, baffles and wiring. Keep the drives isolated. Start with a hand slide against a square reference. Check the two **raw** changes of state at the sensor outputs with a scope or suitable synchronized acquisition. USB status snapshots are too slow to timestamp a passing edge. The [four-input Pico capture](../firmware/edge_capture/) brackets all four transitions locally before reporting over USB. Use an independent calibrated scale or instrumented slide at the paper plane.

1. Set the nominal sensing line at Y10 through both slot centres, X ±120. Move a straight, square-cut leading edge towards the front. Record each transition as signed advance from the line. An early switch is negative. Include the physical placement error of each sensor in the reading. A straightedge at Y10 establishes zero, regardless of the printed board locations.
2. Measure both directions to characterise hysteresis. Use only the forward transition from clear to paper in the calibration file. Repeat over sheet lots, clean and dusty windows, the permitted temperatures, background lighting and approach speeds. Include dynamic response at working speed on a controlled slide. Record missed or chattering detections as failures. Do not discard a miss and use only successful trials.
3. Compare the two channels with the same stock on both, then interchange boards. If the error follows the board, match the pair by measurement. Check for direct light leakage first. Try a removable black aperture on a separate coupon before altering the deck. A smaller slot loses signal. Never let a mask stand proud into the paper path.
4. Enter the measured offsets and an upper bound on each reading error. Cover reference alignment, scale, operator repeatability, trigger delay, lighting variation and time resolution. At 20 mm/s each millisecond consumes 0.020 mm. If you cannot substantiate the required accuracy, keep manual registration.
5. Challenge the assembled pair with known skew of both signs and test failure to see either edge. Separately check the registered position after stopping and grip transfer, including coast and slip. The target leading edge is Y−12 and the rear edge of a 210 mm sheet is Y198. Repeat the [return trial](witness.md) with both marks.

### Evaluate a set of readings

Example format only. Use your own file per qualified configuration. The speed ceiling is a separately established upper bound on **instantaneous paper speed**, including overshoot. The two illustrative rows below cannot establish calibration.

```csv
trial,left_mm,right_mm,uncertainty_mm,speed_mm_s
cold-01,-0.021,0.009,0.010,20
warm-01,-0.010,0.015,0.012,20
```

```sh
python3 -m sim.edge_trial plots/edges.csv --speed-ceiling 22
```

The [reader](../sim/edge_trial.py) expands each observation by its uncertainty and rounds outwards to integer micrometres. It gives an envelope for each channel and the permissible timestamp differences under these bounds. Exit code 1 means even simultaneous samples must hold. Malformed or duplicate rows are errors. The file has no way to prove that the calibration covers the real operating range.

To use a result in an **offline** rehearsal pass the printed bounds to `Transport(4096, receiver="pocket", edge_bounds=...)` or `Bench` with the same arguments. The default still runs the original timing experiment without a calibration. Neither setting enables physical motion.

- Keep the previous 8 ms ceiling. With measured time difference Δ in ms (right minus left), the actual time difference can be Δ ±2 ms due to scan phase. At speed ceiling V mm/s, possible paper travel in µm ranges from min(0, Δ−2) × V to max(0, Δ+2) × V. This assumes forward-only movement and no independent rotation during the crossing.
- Add the entire left offset interval and subtract the entire right interval. Hold if either bound exceeds ±200 µm. As a separate provisional check require each absolute trip envelope within ±50 µm of centre. This also rejects two equally early detectors. It does not qualify the 89/256-turn advance.
- All simulations now latch a confirmed edge. If it disappears on the way to the grip, the transport holds immediately. Reacquiring a lost edge cannot validate an old encoder origin.

## Why try a second aperture

The [light model](../sim/edge_light.py) integrates a diffuse paper surface under an 8 mm wide rectangular aperture with variable length along feed. It uses 3.6 mm between optical centres, 2.95 mm face-to-paper distance and 70% assumed diffuse reflectance. Approximate both angular responses with cosine functions. For each leg with slant distance r and normal gap h, use h²/r⁴, including the other projected area factor. Multiply the two legs by area, reflectance divided by π, on-axis intensity and detector response. The [Vishay emitter](https://www.vishay.com/docs/81933/vsmb1940.pdf) and [phototransistor](https://www.vishay.com/docs/81770/temt7100x01.pdf) have nominal half-response angles of 60°. Scaling the 100 mA test to 14 mA gives 0.84 mW/sr. The model assumes 450 µA per mW/cm² and the circuit's ideal 114.6 µA threshold.

| Opening along feed | Full signal¹ | Nominal trip | Straight accepted² | 0.32 mm skew accepted² |
|---|---:|---:|---:|---:|
| 4 mm as drawn | 373 µA | −0.570 mm | 60 | 25 |
| 2 mm | 236 µA | −0.027 mm | 64 | 23 |
| 1.2 mm | 151 µA | +0.303 mm | 64 | 24 |
| 0.8 mm | 103 µA | No trigger | 4 | 0 |

¹ Linear equivalent before transistor saturation. ² Each column uses 100 deliberate combinations, five sensitivities per side from 0.8× through 1.2× and four scan phases. The acceptance columns use the original timing-only rule, without optical bounds. Counts describe these synthetic cases, not field failure rates. The 2 mm slot centres the nominal transition but still accepts skew when the gains differ.

The model treats the dies as points, the opening as a thin mask and the page as flat. The real 2 mm thick deck, near-field package optics, comparator bias, ambient light, specular reflections, saturation, printed ink and paper curl can all change the result. No opening, gain adjustment or electrical threshold is selected for production.

```sh
python -m sim.edge_light
python -m sim.edge_figure
python -m unittest tests.test_edge_bounds tests.test_transport_control sim.test_edge_light
```
