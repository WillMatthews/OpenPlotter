# Can the top feeder push a sheet around the bend?

![A4 top magazine and enlarged paper path through the turn](hardware/feed.jpg)

**Keep the separator turning while the transfer takes over.** In the assumed 80 gsm case, the transfer has 1.40 N of spare traction while the separator pays out against its pad. If the transfer must pull the sheet through that pad unaided, the estimated reserve falls to 0.032 N. A slightly sticky guide or weak roller could use the entire margin. Test this handoff before adding automatic control.

The [calculation](../cad/feed_physics.py) is a reduced mechanical model of a longitudinal strip spanning the sheet width. It tests forces and displacement sensitivity rather than predicting jam probability. No measurements from this plotter exist. Use the [CAD environment](../README.md) to regenerate the results and [transport tests](transport.md).

```sh
.cad-env/bin/python cad/feed_physics.py > /tmp/bend.json
.cad-env/bin/python cad/feed_physics.py --thickness-mm 0.103 --modulus-mpa 4600
.cad-env/bin/python cad/feed_physics.py --tyre-mu 0.65 --guide-mu 0.35
.cad-env/bin/python cad/feed_physics.py --overfeed-fraction 0.001
```

The JSON includes inputs, station positions, force peaks and their locations, traction margins, column checks, and a one-factor sensitivity table. `first_limit` indicates a blocked passage or insufficient drive. Review `warnings` separately. In Python, `feed_physics.simulate()` produces the full report. Supply a `feed_physics.Stock` instance to `transport.simulate(stock=...)` to use the traction limits in an event simulation. Keep the as-built radius and width for transport.

## Inputs to replace with measurements

| Quantity | Assumption for screening |
|---|---|
| Landscape strip | 297 wide × 210 long × 0.10 mm, 80 g/m², mass 4.990 g |
| Effective Young's modulus along travel | 1,800 MPa, also test 4,600 MPa |
| Loaded turn radius and channel | 29.05 and 1.25 mm |
| Entry and exit curvature transition length | 12 mm each |
| Rubber, retard pad, sheet, guide, deck friction coefficients | 1.00, 0.50, 0.25, 0.20, 0.15 |
| Pickup, platen, separator, transfer normal loads | 0.45, 0.45, 2.0, 2.0 N summed across each pair |
| Available torque per driven axle at operating speed | 25 N·mm at a 10 mm loaded radius |
| Aggregate rubber/drive tangential stiffness | 4 N/mm |
| Returned elastic work on straightening | 50% |
| Acceleration allowance | 200 mm/s² |

The paper values bracket a measured office stock. Veronica Holmberg reports 103 ± 3 µm thickness and machine/cross-direction moduli of 4.6/1.8 GPa for one 80 g/m² copy paper in [Table 1 of the Linköping study](https://www.diva-portal.org/smash/get/diva2%3A18192/FULLTEXT01.pdf). Landscape orientation alone does not establish grain direction. Using tensile modulus in bending is a first approximation. Measure bending directly on your ream.

The ordering of traction, pad and sheet friction follows [Fukatsu and Inoue's paper-separation analysis](https://www.jstage.jst.go.jp/article/jsmeiip/2000/0/2000_42/_pdf). The actual coefficients in the table are trial values. Temperature, speed, coating and preload can change them. [Kiriyama and Yamaura](https://doi.org/10.1299/kikaic.79.4177) discuss how shear in a nip changes paper velocity. This is why the transport model takes effective feed loss as a separate measurement.

## Bend and compression model

Use N, mm and seconds. For width b, caliper t, effective modulus E and radius R, take bending rigidity B = Ebt³/12. The outside tensile strain and inside compression magnitude are t/(2R). Moment is B/R. Storing B/(2R²) per mm of sheet in the curved channel gives the elastic contribution to feed force while the leading edge enters. Integrating over the quarter turn gives Bπ/(4R). The tail releases a configurable fraction when it straightens.

| Result for the base case | Value |
|---|---:|
| Bending rigidity | 44.55 N·mm² |
| Surface strain magnitude | 0.172% |
| Bending moment | 1.534 N·mm |
| Work to form the quarter turn | 1.204 N·mm |
| Elastic entry force | 0.0264 N |
| Peak guide rubbing allowance | 0.1606 N |
| Peak compression just downstream of separator | 0.1530 N |
| Peak separator force including the pad and stack | 1.2655 N |

The calculation advances the sheet in 0.5 mm steps, including both sides of each contact transition. At each position it intersects the moving strip with the stack, arc and deck. Gravity assists motion by the weight per unit length times the vertical projection of the occupied path. It adds deck friction on horizontal stock and a whole-sheet inertial allowance. The acceleration allowance is conservative during constant-speed travel.

Two guide effects are estimated separately.

1. Axial load turning through the occupied angle θ produces normal load. A sliding-strip allowance multiplies the downstream load by exp(μθ). This is a capstan approximation under confinement. It breaks down when the compressed sheet lifts off the guide or buckles.
2. For a half-cosine change of curvature over distance a, integrating the absolute second spatial derivative of bending moment gives πB/(Ra) per transition. The script assumes both transitions rub at full occupancy and ramps this allowance with arc length on entry and exit. Multiply by guide friction for drag. This is an estimate of distributed reaction. Measure the effective transition length or fit it to measured feed force.

The model does not resolve local creases, plastic set, guide-edge impacts, through-thickness compression of rubber or paper, wall adhesion or moisture changes. In particular, the strain result alone cannot establish that a sheet will spring back flat.

## Independent contact calculation

The `guide_contact` result uses a discrete elastic strip from the separator to the transfer rather than prescribing the full turn. The base mesh has 95 nodes, with 32 links on the arc. Each node may move normal to the reference curve. The inner and outer walls limit this motion through the channel. The deck constrains downward motion only. Two end nodes per roller constrain position and slope.

The solver linearises link rotation with respect to the two normal end offsets. It minimises the sum of B times squared hinge rotation divided by twice the local link length, plus gravitational potential. On each iteration it solves for the free offsets, stops at the first wall touched and releases contacts that would have to pull the sheet. The JSON reports wall penetration and unbalanced force at free nodes as numerical checks.

| Quantity | 24 arc links | 48 arc links |
|---|---:|---:|
| Bending energy (N·mm) | 0.9569 | 0.9570 |
| Peak outer fibre strain | 0.1724% | 0.1723% |
| Total absolute normal reaction at guide walls (N) | 0.0960 | 0.0955 |

The sheet can relax near both lips. With no imposed axial load, the computed wall reaction implies about 0.019 N of rubbing. The prescribed-transition screen gives 0.161 N. **Do not add the two.** The first estimate omits roller thrust, sliding contact feedback and leading-edge impacts. The second assumes a short, fully engaged transition and is used for the traction budget. The large spread makes measured feed force especially valuable. The numerically small residuals only verify equilibrium in the linearised model. The contact calculation does not enforce a fixed total arc length between these rollers because paper can advance through them.

## Slip and buckling

Available drive force is the lesser of tyre friction times normal load and available shaft torque divided by loaded radius. The separator loses pad friction and inter-sheet drag. The transfer loses friction from pressing the sheet against the stationary deck. A second sheet can pass the rest when the gap is at least twice the caliper. The pad's estimated rejection reserve is its normal load times the difference between pad and inter-sheet coefficients. If both barriers fail the transport simulation injects a double. Real partial overlaps require independent detection even when these tests pass.

The straight sections have different end conditions. For a free length L, axial shortening before buckling is FL/(Ebt). Euler loads with pinned ends and with one fixed and one free end are π²B/L² and one quarter of that. The deck supports only one face. A distributed drag force, discrete tyres and imperfect flatness make these *sensitivity bounds*, not measured thresholds.

| Span | Compression estimate (N) | Fixed/free (N) | Pinned/pinned (N) |
|---|---:|---:|---:|
| Separator to guide, 14 mm | 0.1530 | 0.561 | 2.243 |
| Guide to transfer, 60.25 mm | 0.00239 | 0.0303 | 0.1211 |
| Transfer to grit, 145 mm | 0.00576 | 0.00523 | 0.0209 |

The final span exceeds the weaker bound. Check specifically for upward bow near the carriage and for a snag on the deck cutouts. Confirm that the leading edge enters the grit nip without needing appreciable force.

When two nips drive the same sheet, the model compares their relative speed error times simultaneous travel with available elastic compliance. The paper spring Ebt divided by the nip spacing acts in series with the contact spring. The smaller of residual traction and residual buckling load determines which failure occurs first. If a compressed half-sine bow absorbs excess length δ, the small-slope amplitude estimate is 2√(δL)/π. This ignores lateral variation, gravity and upper contact stops.

Nominal registration drives both the transfer and grit for about 12 mm. At 0.1% excess transfer speed the model flags buckling, with a 0.69 mm bow estimate. A stuck transfer held through all 65 mm of shared grip gives about 1.90 mm. Keep the overlap short, trial a lightly torque-limited or overrunning upstream drive, and check the release before reversing. The transport simulation treats a missing release signal as a fault.

## Sensitivity and calibration

| Single change | Approximate separator reserve |
|---|---:|
| Base case | 0.734 N |
| 4,600 MPa effective modulus | 0.429 N |
| 0.12 mm stock with other inputs held fixed | 0.591 N |
| 0.16 mm stock | Blocked at the 0.14 mm rest |
| Radius 20 / 35 mm | 0.623 / 0.772 N |
| Tyre coefficient 0.65 | 0.034 N |
| Pad coefficient 0.75 | 0.234 N |
| Halve transition length to 6 mm | 0.574 N |

The radius sweep changes the local curvature and arc length while keeping the straight spans for comparison. It does not refit the magazine. Independent variations are diagnostic, not a distribution of component tolerances.

1. **Caliper and mass.** Measure 20 sheets together, repeat at several points and divide by 20. Weigh the same stack. Record brand, grain orientation and room conditions. Set the rest with shims under actual platen load.
2. **Flexure.** Clamp a strip of measured width w along one edge. Apply a small known increment of tip force F over free length L and record incremental deflection d from the unloaded position. Keep d below about L/10 and repeat at two lengths in each grain direction. Estimate E = 4FL³/(wt³d). Repeat after feeding around the guide to check for residual set.
3. **Contact forces.** Use the [hand jig](jig.md) and a pull scale to measure each normal reaction and sliding force under controlled compression. Divide steady sliding force by normal force for each material pairing. Test the actual speed and repeat with dusty or worn surfaces. Check both ends of each axle.
4. **Guide drag.** With drives disconnected, compare the force required to pull a strip straight and around the guide at the same speed. Measure peak entry and steady pull separately. Vary preload to separate friction and bending. Record curling, drag oscillations and permanent marks.
5. **Handoff.** Mark both sides of one page. Measure displacement per revolution under load, the motion after a small imposed tangential force, and the time between the two edge detections. Use the measured stiffness and speed mismatch in the model. Sweep the overlap with a hand drive before trying power. Stop for bowing, slip or doubles.
6. **Independent check.** Reserve a fresh ream sample and compare predicted and observed onset of slip and missed pickup. A fitted model that cannot predict these events on fresh sheets is unsuitable for setting an automatic feed speed.
