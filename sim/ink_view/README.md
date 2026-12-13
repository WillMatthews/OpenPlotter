# Inspect two pen passes on the same sheet

[**Download the interactive example**](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/sim/ink_view/demo.html) and open the saved HTML file in a browser. Everything runs offline.

[![A4 overview with magnified paths for two passes and the intended line](preview.png)](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/sim/ink_view/demo.html)

Click a stroke to position the magnifier. Choose **Unequal wheels**, then **Largest offset**. In this simulation the two pen passes stay within 0.006 mm of one another while missing the intended line by up to 0.240 mm. The two pens repeat almost the same distortion. Test scale and squareness against independent references as well as checking repeatability.

Try **Play and drift** to see the paths separate. **Slow pen lift** jumps to a missed stroke. The time slider follows the requested path including pen-up travel. Both passes remain visible. The cross is the requested position and the ring follows the predicted nib even when lifted. On the right, X and Y measure from the lower left of the drawing area. R − L is the difference in accumulated travel at the two drive contacts, in mm.

## Try a drawing

Use the [full simulation environment](../../docs/simulation.md). Keep the input file local. Each command creates one new file. No controller or network connection is used.

```sh
python -m sim.ink_view plots/two-pens.html --svg examples/two-pens.svg
python -m sim.ink_view plots/actual.html --svg examples/two-pens.svg --actual-size
python -m sim.ink_view plots/fine.html --dt 0.005
python -m unittest sim.ink_view.test_ink
```

With no SVG the two pens each draw the same five targets and perimeter. The built-in example has 21,069 samples in 208.1 seconds of virtual motion. The host prepares SVG strokes once, parks between colours and sends each layer to an isolated [virtual controller](../../docs/virtual.md). Its moves are concatenated **before** applying the [mechanics model](../../docs/mechanics.md). This preserves the lost motion, rotational phase and feed bias of the same sheet through a pen change. The model assumes no human disturbance, time-dependent relaxation or new datum between layers.

| Readout | Meaning |
|---|---|
| Peak XY offset | Largest distance from requested XY on a requested ink move, even if the lift missed contact. |
| Two-pass gap | Maximum separation where both pens are in contact. Available only for two identical sampled motion and drawing sequences. |
| Missed travel | Requested ink distance with the modelled pen still above the sheet. The interval uses the state at its end. |
| Grip reserve | Per-wheel friction capacity less peak demand. Negative reserve invalidates the rolling prediction. The plotted trace then only illustrates the failed assumption. |

The magnifier preserves the relative placement of centre lines. Stroke thickness on screen is illustrative. Precise nib width, ink spread, sheet stretching, lateral slip, pen changes and servo dynamics require measurements. The sampling interval defaults to 10 ms with extra samples at acceleration changes. Halve it to check convergence of brief contact events. File size grows with sample count and long plots can use substantial browser memory. Use the [camera workflow](../registration_camera/) to compare physical ink against independent targets.
