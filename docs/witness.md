# Compare the two paper edges with one fixed camera

![Top view showing the two fixed targets either side of the M1 deck and the two printed paper dots](witness.svg)

[Print the A4 targets](witness.pdf) · [Print two stands](../cad/out/witness/reference.stl) · [Stand STEP](../cad/out/witness/reference.step) · [Photo reader](../sim/witness.py)

[Phone workflow with lens calibration, A4 grid and annotated examples](../sim/registration_camera/)

For continuous motion between camera readings, see the [twin mouse experiment](paper-encoder/). Two missed reports can imitate a slip. Keep the camera as the independent return reference.

This is an optional supervised **M1 bench test**. Use it on the open paper drive before fitting the pen bridge, magazine or lid. The two dots return with the sheet. The six other dots stay on the base. A roller can turn perfectly and still lose its grip.

## Set up

1. Print page one on the stock under test, actual size, landscape, single-sided. The only ink should be two 3 mm dots **270 mm apart** on a line **58.5 mm from the rear edge**. Verify their positions. Page two has spare 28 × 70 mm strips. Cut two on the same stock. Check 48 mm between the outer dot centres on each, and the 100 mm horizontal scale. Keep print borders or cut lines out of the dots. Only the intact sheet enters the drive.
2. Position two stands on the base with centres **34 mm from the nearest side and 184 mm behind its front edge**. In [machine coordinates](bench.md) these are X ±166, Y 144. The supplied STL prints flat face down. Flip for use. Any flat, firm block exactly level with the deck works. The CAD top is 54.10 mm above the base. Each stand has 23.23 cm³ solid volume. The [fit check](../cad/witness.py) checks both drive ratios and pinch widths. It leaves 2 mm between stand and deck and 3.5 mm to a nominal centred sheet. Secure both stands against sliding. Check for paper contact through the entire stroke.
3. Lay the two reference strips flat on top. Secure at the ends without bowing them or raising the dot plane. Set the middle dots 332 mm apart. Load the sheet square with its rear edge 202.5 mm behind the nip. The four middle dots now share a line. Use a straightedge and check heights with the actual paper and adhesive. A few tenths of a millimetre of lift can matter when viewed obliquely.
4. Mount a camera **above the dot line**, perpendicular to the deck and secured independently of moving parts. Rear of the machine is up in the picture. Use an unmirrored image, manual focus, fixed exposure and diffuse illumination. Disable stabilisation and digital reframing. Aim for a 372 mm wide view centred on the targets, at least 80 mm high. The diagram shows a convenient crop. Preserve all pixels in the crop. 3,840 pixels across 372 mm gives 0.097 mm per pixel. The software estimates centres between pixels. The file dimensions alone cannot establish accuracy.

## Take readings

The reader processes numbered PNG or JPEG stills. It does not control a camera or machine. Use [the supervised shuttle procedure](measurements.md#a-paper-drive-over-200-returns). Record the same point of each cycle. Capture after settling for paused trials. For uninterrupted trials identify the true return extremum of each reversal independently, and include motion blur and frame timing in the error assessment. Do not mix capture modes or renumber missed returns.

From the checkout root, use the [full simulation environment](simulation.md). Create a folder such as `plots/photos-01` containing only the raw frames, `000.png` through `200.png`. Keep a new destination name for each run.

```sh
.sim-env/bin/python -m sim.witness plots/photos-01 plots/observations-01
.sim-env/bin/python -m openplotter.measure plots/observations-01
```

Use `--interval 20` only for the coarse check with `000`, `020`, …, `200`. Use `--field-mm` for a different measured frame width between 352 and 500 mm. If the reader cannot isolate a dot, check reflections, shadows, lighting, camera roll and framing. Discard an unreliable acquisition. Preserve its original files for diagnosis.

- Inspect `alignment.png` before using any values. Orange rings should enclose the two paper marks and blue rings the fixed marks. Inspect the original frames and their matching centres in `capture.json`, especially at the extrema. Keep the hashes and raw images together.
- The four outer marks determine a projective correction per frame. Two middle fixed marks check that correction independently. The tool rejects any middle mark more than 0.35 mm from nominal or moving over 0.04 mm relative to the first frame. These are screening thresholds. They do not bound residual lens distortion, moving supports, print scale, bending or paper expansion.
- The reader records signed changes from frame zero at the two moving marks, positive towards the operator, in `tracking.csv`. Lateral motion is retained in the first coordinate of each `movement_mm` pair. For yaw use the actual dot spacing, nominally 270 mm. The roller centres are 286 mm apart.
- The second command will initially report **unverified**. Complete [the physical measurement record](measurements.md) including observations, stock and an independent point-error bound. Test repeated static images, then move a separate rigid target through known displacements near both paper dots. Compare against an independent calibrated instrument. Include the uncertainty of the stage, optical error, timing, centring and changes during the trial. If the setup cannot resolve the 0.20 mm gate including uncertainty, use closer views or mechanical indicators.

## What the test can show
[Plot the measured drift and skew](registration-trials.md) and compare with four modelled failure patterns.

The [synthetic tests](../sim/test_witness.py) move the camera and one mark independently. In a 201-frame fixture the left dot shifts by 0.32 mm on returns 43–46, then recovers. The extracted range is within 0.006 mm of the injected value on the generated discs. The right range is below 0.006 mm. Other fixtures exercise a projective transform and reject missing, repeated and unstable evidence. **This result is for synthetic images.** The camera, print and paper still need a physical trial. A successful return can hide one-way scale error. Measure the independent 180 mm stroke as well.
