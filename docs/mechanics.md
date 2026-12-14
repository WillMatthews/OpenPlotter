# What moves the ink?

[Inspect two colours on the same sheet with the interactive ink viewer](../sim/ink_view/)

![Linked paper drive and close-up of the pinch and grit wheel](hardware/grit.jpg)

**Match the loaded roller travel first, then test for drift.** Simulating the [calibration sheet](calibration.md) exposed two faults a single scale rectangle misses. A loose carriage can draw a rectangle of the right size but shift the next pass. A very small net feed bias can pass both tests and still move the sheet off its datum over many reversals.

## Rehearse a file

Run in the [host environment](../host/README.md) from the project root. All commands work offline.

```sh
.venv/bin/python -m sim.mechanics
.venv/bin/python -m sim.mechanics --svg examples/two-pens.svg --case direct
.venv/bin/python -m sim.structure
.venv/bin/python -m sim.tolerances --count 4096 --workers 6
.venv/bin/python -m unittest sim.test_mechanics sim.test_structure
```

The first command runs the host's generator and [virtual planner](virtual.md) then computes roller travel, sheet orientation and lift on that same trace. The 569.31 s job has 2,739 blocks including dwells and 58,778 samples with a maximum interval of 10 ms. The second command accepts an SVG and reports each colour as a separate job. Use a shorter `--dt` for finer contact timing. The third estimates shaft deformation. The fourth runs the paired sensitivity sweep below.

See [the grit-drive research](registration-physics.md) and [builder experience](registration-practice.md) for evidence on re-engagement, roller coatings and paper alignment.

## What the model predicts

| Input case | Largest contact-position error | Ten-ring spread | Largest roller difference | Edge spread over 200 cycles |
|---|---:|---:|---:|---:|
| Step rounding alone, 3:1 | 0.007 | 0 | 0 | 0 |
| Trial, 3:1 | 0.121 | 0.027 | 0.076 | 0.378 |
| Trial, 1:1 | 0.124 | 0.027 | 0.076 | 0.378 |
| Mismatched pair | 0.292 | 0.027 | 0.497 | 0.378 |
| Loose and drifting | 0.392 | 0.187 | 0.076 | 3.720 |

All distances in mm. The trial is a hypothetical set of dimensions, with 0.025 / 0.035 lost motion on X / Y, a 0.004 mean diameter offset, 0.008 diameter difference, 0.012 radial eccentricity, 150 ppm X scale error, 0.06 rail error over 300 and 5 ppm net forward bias per mm travelled. The mismatch case uses a 0.04 diameter difference and opposing 0.04 eccentricities. The loose case has 0.15 / 0.25 slack and 50 ppm bias. See [scenario definitions](../sim/mechanics.py). The maximum compares intended points with sheet-relative tip position while drawing. The ring metric compares corresponding endpoints across every pair of passes.

The 200-cycle check reads [the relative motion program](../firmware/shuttle.py) and passes simulated readings at cycle zero and all 200 returns through the [same CSV analyser](../firmware/tracking.py) as a real log. The trial **fails** the 0.20 limit. In 72,000 mm of total movement, even 2.78 ppm persistent one-way creep consumes the entire budget before backlash. Symmetric scale error cancels on return. Characterise direction-dependent slip separately. Never enter synthetic readings in the hardware log.

The slew model follows delayed Z requests with a rate limit. At 25 ms, 32 mm/s and 0.12 overtravel the model reaches all 48 commanded dots by dwell end. A 140 ms delay and 13 mm/s slope reaches none by that deadline and loses roughly 295 mm of intended line at this sample spacing. Contact after the deadline could still leave a dot or a tail. There is no ink model.

## Paired tolerance experiment

4,096 seeded assemblies, each evaluated five ways. The [input ranges and results](tolerances.json) are deliberately broad and uniformly sampled. Counts are sensitivity comparisons. No production yields can be inferred. The sweep only uses block endpoints so it does not evaluate servo contact, torque, grip or between-block peaks.

| Change from previous row | Frame passes | Frame + rings | Also 200 returns | 95th percentile side error |
|---|---:|---:|---:|---:|
| Broad tolerances | 717 | 526 | 39 | 0.536 |
| X scale error ÷6, mean diameter error ÷8 | 3,558 | 2,480 | 204 | 0.225 |
| Match diameters 5× closer, reduce runout 3× | 4,096 | 2,957 | 245 | 0.127 |
| Quarter slack, third rail error, fifth creep | 4,096 | 4,096 | 1,596 | 0.081 |
| Switch tuned drive from 3:1 to 1:1 | 4,096 | 4,096 | 1,596 | 0.081 |

The same samples and slip model were used for both ratios. This comparison deliberately isolates command quantisation. It omits microstep nonlinearity, belt tooth deflection, resonance and motor stalls. Try direct drive on the bench if parts are available, especially if reduction introduces backlash. Keep 3:1 available when loaded torque margin or low-speed smoothness is poor.

## Mechanical assumptions and open measurements

- Round absolute X and Y positions to the nearest 1/16 step. Apply a centred backlash band. Each wheel integrates its effective radius plus a sinusoidal eccentricity over its rotation. Differential travel divided by 286 gives the sheet angle. Integrate mean advance in the rotating sheet frame, projecting the pen 9 forward of the nip. This assumes a rigid page following two no-slip contacts apart from the explicit signed drift term.
- At 10 N per wheel, friction coefficient 0.30 and assumed 0.14 N pen drag, peak per-track demand is about 0.55 N. Include the pen's moment about the nip, deck drag and a rolling allowance. Each moving component gets full drag, a conservative diagonal approximation. In the weak-grip case (3 N, coefficient 0.08 and deck drag 0.6 N) reserve is negative. **Discard its predicted coordinates.** The simulation does not integrate sliding after a traction failure.
- Approximate peak motor demands with inertia, load times effective radius and 85% transmission efficiency. The default run reaches about 11.3 mN m on X and 3.6 mN m on Y with reduction, or 9.7 mN m direct. Separate peak speeds are 60, 138 and 46 rpm respectively. At three times modelled torque, require at least 34, 11 and 30 mN m across those ranges for a provisional bench screen. Compare measured running torque at the actual current and supply. The model alone cannot approve the [cooler 0.50 A case](thermal.md). Bearing stiction, tension, cable snags and corner transients can dominate. The assumed rotor and driven inertias are 5.4 and 6.0 × 10⁻⁶ kg m².
- [Static shaft calculation](../sim/structure.py) uses a simply supported Euler-Bernoulli beam at X ±172.5 with self weight, two 10 N forces at ±143 and a 10 N belt resultant at +186. Steel properties assumed E 200 GPa, G 77 GPa and density 7,850 kg/m³. At Ø8 the predicted vertical movements are 0.036 and 0.035 at the wheels and 0.119 at centre. A 1 N feed load gives 0.00032 tangential difference from torsion. Ø10 reduces loaded wheel deflections to about 0.016 but would require different bearings, collars and pulley. Check wheel height under preload before changing diameter.
- Weigh the moving assembly. Measure pull forces with and without the pen, actual pulley drag and the lift time from a slow-motion recording. Record both wheel diameters under load and use back-and-forth travel to identify backlash and drift separately. Re-run the [physical calibration](calibration.md) after warming the motors. Current predictions omit tip play, humidity, sheet wrinkles and ink spreading.
