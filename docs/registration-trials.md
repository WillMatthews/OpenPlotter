# What a return test can miss

![Four modelled return traces and signed deviations over 200 cycles](registration.svg)

**Use every return when comparing wheel pairs.** In a controlled simulation, a left mark jumps by 0.32 mm for four returns, then recovers. The ordinary worksheet can miss the entire event. A centre pointer would see just 0.16 mm even at the peak. Measure both sides and keep the initial reading.

## Reading the plot

- **Cumulative bias.** A 5 ppm residual across each 360 mm round trip adds 1.8 µm each cycle, reaching 0.36 mm at return 200. This example isolates creep. The [larger mechanism model](mechanics.md) also includes play and step rounding.
- **Partial re-engagement.** Retaining 98% of the previous offset before adding the same 1.8 µm gives a final 0.088 mm. This is an illustrative version of the [grit re-engagement hypothesis](registration-physics.md). No roller pair has been measured to have this behaviour.
- **Short left slip.** The rings at returns 40 and 60 show no movement. Returns 43 to 46 expose it. Inspect local dents and compare with the shaft seam position.
- **Opposed errors.** The average stays at zero while each side moves 0.16 mm in a different direction. Across 270 mm, the difference implies about 0.068° change in sheet angle. A common steps/mm edit cannot remove it. Inspect grip, loading and pinch alignment.

## Sampling stress test

The [model](../sim/registration.py) ran 10,000 synthetic sheets in each row using seed 913 and NumPy 2.5.5. Each had 200 returns. The injected residual per return was 0.5 µm with independent Gaussian perturbations of 3 µm standard deviation at each edge and a shared 2 µm disturbance. Both sides were observed with simulated uniform errors bounded by ±10 µm per observation. Each row reused the same disturbances. The third added a four-cycle left slip at a uniformly selected starting return from 1 through 196.

| Scenario | Median true edge range | True range over 0.20 mm | Missed with every 20th return | Missed with every return |
|---|---:|---:|---:|---:|
| Prior error fully retained | 0.139 mm | 757 | 15 | 0 |
| 98% retained at each step | 0.068 mm | 0 | 0 | 0 |
| Fully retained plus a temporary slip | 0.377 mm | 10,000 | 7,052 | 0 |

A miss means the **larger** sampled edge range plus 0.02 mm was within the limit despite actual excess. Borderline results remain unresolved. With complete observations and a valid bound, zero misses follows from the definition. The test checks the method under its assumptions. These frequencies say nothing about the real likelihood of slip. Neither schedule measures motion between returns.

## Plot a bench run

Use the [photo method](witness.md) or [manual readings](measurements.md). Run from the repository root in the [simulation environment](simulation.md). Substitute the measured dot spacing for 270. The output SVG path must be new.

```sh
.sim-env/bin/python -m sim.registration --csv plots/observations-01/tracking.csv --spacing 270 --plot plots/observations-01/returns.svg
.sim-env/bin/python -m sim.registration
.sim-env/bin/python -m unittest sim.test_registration sim.test_witness
```

The first command reads the CSV, references both marks to the original readings and reports spreads, linear slopes, final changes, largest signed steps and yaw range. The difference here is **right minus left**. Its range is identical to the opposite sign used in the main evidence report. The second command reruns the synthetic comparison. Keep using the [uncertainty-aware measurement report](measurements.md) to assess a physical sheet.
