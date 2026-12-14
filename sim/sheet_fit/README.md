# Does the sheet still cover the wheels at full travel?

[**Download the offline guide calculator**](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/sim/sheet_fit/fit.html) and open the saved HTML file in a browser. Enter your measured width range, reading uncertainty and any additional centring error. Choose **Mixed 296–297**, then **Sorted 296** to compare guide sizes for the same narrow sheet. All dimensions are in mm.

[![A mixed stack can let a tread overhang by 0.187 mm](calculator.png)](fit.html)

The calculator uses the largest projected reach from each simulated wheel and rear-angle combination. Adding either sign of lateral offset increases that reach by the offset times the cosine of the initial angle. This lets the page reproduce the sampled side check offline. **Offset at first contact** is the total sideways movement that consumes the available margin. The calculator omits longitudinal margins and ink. Use the full replay for those.

## Compare stock widths

[![Minimum side coverage for seven guide and stock choices](guide.svg)](guide.csv)

**Sort sheets by measured width before choosing the [clip-on guides](../../cad/centre/).** The widest sheet determines which opening to print. The narrowest sheet has the least paper beyond the treads and the most room to move sideways. In the adverse full-border case, changing from a 297 guide to a 296 guide for 296 mm stock takes the minimum clearance from **−0.187 to +0.313 mm**. A 295.1 mm sheet in a 295.5 guide can expose the tread even before plotting. Check both edges after removing all loading tools. Use wider stock for the first trial if either side is marginal.

Negative clearance means part of the assumed contact extends beyond the sheet. Zero means first touch. Neither establishes when the remaining contact will slip. A positive result also needs an allowance for measurement error, paper curl, play and tread placement.

## What was exercised

The [sweep](study.py) sends a 260 × 195 border through the host planner and [mechanical model](../mechanics.py). It checks the CAD track centres, grit diameter and loading key positions, then tries 18 combinations per stock row.

* The reference, trial and mismatched drive cases include step rounding. The adverse case assumes 0.04 mm diameter mismatch, 0.04 mm radial runout in opposite phases and the trial play and creep.
* At the two rear keys 240 mm apart, the right reading minus the left is −0.16, 0 or +0.16 mm, centred on Y198. The 0.16 difference alone implies almost 0.20 mm across A4.
* The lateral offset at the nip takes both signs of half the spare opening. Each opening is the guide size plus 0.8 mm. This treats rotation and shift as independent disturbances after tool removal. It does not simulate the insertion path. The default sweep omits [jaw motion](../../cad/centre/slack.py). Use an extra measured offset for loose guides or an off-centre slot.
* Sample intervals are at most 10 ms and include move boundaries. Repeating at 5 ms changed the reported minima by less than 0.001 mm. These are sampled cases, not proof over all possible trajectories or materials.

## Try a real drawing offline

[![Simulated Landfall drawing with left tread exposure](contact.png)](../../docs/simulation.md)

The [standard replay](../../docs/replay.html) gives 1.479 mm minimum side margin for centred 297 mm stock. In the example above the same drawing starts with 295 mm stock shifted right by 0.49 mm. The first sampled left contact is 5.64 s into the plot. The side margin reaches −0.011 mm while the separate friction estimate still shows 2.45 N of reserve. After an edge warning the motion is an extrapolation. The software continues the offline trace to show where it would go.

Use the [simulation environment](../../docs/simulation.md#reproduce-locally) at the repository root. All measurements are in mm.

```sh
export PYTHONPATH=cad
python -m sim.sheet_fit.study --stock 296 297
python -m sim.sheet_fit.study --stock 296 296 --extra 0.4
python -m sim.sheet_fit.study --write
python -m sim.run examples/gallery.json --receiver pocket --sheet-width 295 --sheet-offset 0.49 --out plots/edge
python checks/run.py --strict sim/sheet_fit cad/centre cad/square sim
```

Open the generated replay or inspect each job's `sheet_fit` in results.json. Use `--sheet-left` and `--sheet-right` for actual rear readings at X ±120, `--sheet-length` for the feed dimension, and `--sheet-pen-radius` for the ink radius. The defaults use a 0.25 mm radius and 8 mm wide line contacts. Set `--sheet-patch-depth` for a measured fore-and-aft contact length and `--sheet-tread-width` for a different effective width. These parameters affect the coverage check during plotting only. The replay drawing retains its nominal A4 reference. The separate transfer and receiver models keep their own geometry.

The model transforms both rectangular contact patches into the moving sheet frame and projects the pen footprint only while the simulated nib touches down. The carriage, wheels, step rounding, play, cumulative creep, effective diameter and runout use the same trajectory as the ink simulation. The model assumes rigid rectangular paper. It excludes contact pressure redistribution, platen friction changes near the edge, buckling and actual grip loss.

**Why check returns separately?** A common scale error can cancel on return. In a synthetic example, 16.8 mm effective wheels driven as 16.6 mm advance about 197.35 mm on a 195 mm command. Only about 0.65 mm remains behind the nip centre. A hypothetical 2 mm deep patch reaches past the rear edge even though the drive returns exactly. The shuttle simulation now compares both edges at all 200 returns plus the initial state. An injected 0.32 mm slip on returns 43–46 is caught even though it disappears by return 60. See the [bench target](../../host/registration/) and [measurement procedure](../../docs/measurements.md).
