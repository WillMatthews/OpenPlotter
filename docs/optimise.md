# Compare plot order offline

The regular host already uses [vpype linesort](https://vpype.readthedocs.io/en/latest/reference.html#linesort) within each colour. For drawings you plan to repeat, try a different starting stroke and optionally a more expensive search. Check the time saved before using the result.

After [installing the host](../host/README.md), run from the repository root

```sh
.venv/bin/python -m openplotter.optimise
.venv/bin/python -m openplotter.optimise --two-opt --out plots/benchmark-01
.venv/bin/python -m openplotter.optimise examples/two-pens.svg --layer 1 --actual-size
```

Omit the SVG for a reproducible two-colour benchmark. The report uses [virtual controller](virtual.md) time per layer including acceleration, lifts, dwell and the return to park. Travel is horizontal pen-up distance in the XY plane. There is no hardware connection. An explicit `--out` writes the selected standalone NC file per colour and a preview to a **new** directory. Generated examples also save the benchmark SVG. The tool accepts SVG input only and generates commands from whole paths. The normal plot and batch commands retain their existing order.

## How to interpret the report

- **Before sort** uses the regular host's curve sampling, 0.02 mm merge, 0.005 mm simplification and coordinate rounding with the sorting step disabled. Merging itself can already reverse or join strokes.
- **Default** includes the regular greedy sort. It considers distances between strokes and may reverse them. The plotter also travels from park to the first stroke and from the last stroke back to park.
- **Rotate** keeps the default cyclic order and direction. It tries every gap as a place to insert park, choosing the least added travel in one pass. There is no further simplification.
- **Two-opt + rotate** is optional. The [vpype search](https://vpype.readthedocs.io/en/latest/reference.html#linesort) can reverse runs of paths and their individual drawing directions. Only the endpoints are needed for the search. The optimiser recovers the original rounded vertices by stroke index, checks each index occurs once, then tests a new starting stroke. It caps the quadratic search at three passes and skips it above 1,000 paths per colour. Rotation remains available for larger drawings.
- **Selected** keeps the fastest simulated candidate whose pen-up travel stays within the default distance. Ties favour the earlier option. All colours retain their layer numbers, order and common registration. Selecting one layer still fits the entire artwork but skips merge and sorting work on the unused colours.

## Generated example

Each colour starts with 120 scattered strokes. Two pairs merge in the second colour. With vpype 1.15.0 and the standard motion profile, one run produced these rounded values.

| Plan | Blue travel (mm) | Blue time (s) | Orange travel (mm) | Orange time (s) |
| --- | ---: | ---: | ---: | ---: |
| Before sort | 14,140.1 | 486.5 | 14,256.9 | 487.9 |
| Default | 2,425.2 | 193.2 | 2,487.1 | 193.4 |
| Rotate | 2,238.8 | 188.7 | 2,089.8 | 183.5 |
| Two-opt + rotate | 1,882.2 | 179.9 | 1,793.4 | 176.2 |

The optional search saved about 30 seconds per sheet over the existing sort in this example. Real savings depend on the artwork and machine. These figures exclude host planning, loading, drying and manual pen changes. The host parses the input twice to compare with the unsorted case. Very large drawings can take longer to analyse than to prepare normally.

Changing stroke order changes when wet marks are crossed. Reversals can also affect a directional nib. Inspect a physical proof before repeating a job. Keep calibration and [pen trial](pen-trial.md) files in their original order.

## Reduce paper travel

```sh
.venv/bin/python -m openplotter.optimise --paper --two-opt --out plots/paper-01
.venv/bin/python -m openplotter.optimise examples/landfall.svg --paper --two-opt
```

[Paper ordering](../host/openplotter/paper_order.py) exchanges two adjacent runs of complete strokes within a window of 12 paths. It makes at most two passes and skips the exchanges above 1,000 paths per colour. Each exchange preserves stroke directions in its input. Use `--two-opt` only if further reversals of individual strokes are acceptable. Neither option can recover directions changed during the initial merge and sort.

The final comparison uses the simulated G-code. **Feed** adds up absolute Y travel from park to park with the pen both up and down. **Reversals** count changes of Y direction, ignoring lifts, pauses and horizontal strokes. A candidate must match or improve all four default measures within rounding tolerance. Of those, prefer shorter feed, then fewer reversals, then lower time.

| Example | Feed before → after | Reversals | Raised XY travel | Simulated seconds |
|---|---:|---:|---:|---:|
| Scattered blue strokes | 1,909.6 → 1,627.0 mm | 95 → 89 | 2,425.2 → 2,321.1 mm | 193.2 → 190.6 |
| Scattered orange strokes | 1,981.2 → 1,623.0 mm | 97 → 85 | 2,487.1 → 1,790.1 mm | 193.4 → 176.1 |
| [Landfall](../examples/landfall.svg) | 6,694.3 → 6,689.9 mm | 453 → 451 | 880.0 → 530.3 mm | 1,019.0 → 1,010.2 |

On the scattered example this saves about **641 mm of feed and 18 changes of direction** across both colours. Landfall saves almost no feed despite a large reduction in raised XY travel. Its drawn lines account for much of the paper movement. These are nominal commands. Driver microstep rounding, grit engagement and actual [sheet movement](witness.md) require separate checks. The estimates cannot predict whether a drawing slips.

## Choose stroke directions together

Use this for a non-directional pen after checking a proof. This option also enables paper ordering. It can reverse open strokes and move the start of a closed loop to another existing vertex. The line segments stay intact, including duplicate passes. Ink can pool at a different point on a ring.

```sh
.venv/bin/python -m openplotter.optimise --directions --two-opt
.venv/bin/python -m openplotter.optimise examples/landfall.svg --directions --two-opt
```

| Example | Standard feed → selected | Reversals | Raised XY travel | Simulated seconds |
|---|---:|---:|---:|---:|
| Scattered blue strokes | 1,909.6 → 1,494.0 mm | 95 → 55 | 2,425.2 → 2,341.7 mm | 193.2 → 190.9 |
| Scattered orange strokes | 1,981.2 → 1,534.9 mm | 97 → 61 | 2,487.1 → 1,851.9 mm | 193.4 → 177.5 |
| Landfall | 6,694.3 → 6,680.7 mm | 453 → 449 | 880.0 → 526.2 mm | 1,019.0 → 1,009.5 |

With the order fixed, the solver retains the cheapest prefix for each combination of endpoint and incoming paper direction. A horizontal stroke carries the previous direction through it. It considers both open ends or up to 12 evenly spaced vertex indices on a loop. It includes departure from park, the return and turns within the path.

The search score adds Y travel in mm, 3 per reversal and 0.25 per mm of raised XY movement. These are tuning weights, not measured wear. The final virtual run must keep time and raised travel within the standard plan and keep both feed and reversals at or below the previous paper candidate. The scattered example gives up about 1.7 s against the earlier paper plan to save another 58 reversals. Long continuous landscapes have fewer opportunities. The [tests](../host/tests/test_directions.py) compare the solver with exhaustive enumeration on small drawings.
