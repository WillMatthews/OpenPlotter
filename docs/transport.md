# A4 sheet transport simulation

![A4 top magazine and enlarged paper path through the turn](hardware/feed.jpg)

This [event-driven model](../cad/transport.py) traces a sheet from the magazine to the catch tray. Run it with the [CAD environment](../README.md). Use the [batch replay](../host/BATCH.md#replay-cad-transport-with-the-actual-drawings) to check its events against the queue and substitute virtual plotting time for each successful shuttle. This model tests whether the sheet can reach the next set of rollers in time, how far it slips, and what happens if a detector or lift fails. Nothing connects to the controller.

```sh
.cad-env/bin/python cad/transport.py > /tmp/ten-sheets.json
.cad-env/bin/python cad/transport.py --sheets 1 --cycles 200 --reverse-slip 0.00001
.cad-env/bin/python cad/transport.py --sheets 3 --fault double-feed --fault-sheet 2
.cad-env/bin/python -m unittest discover -s cad -p test_transport.py
```

The first command emits JSON for a ten-sheet trial. The next two should stop. Exit status 0 means the sequence completed, 1 means a hold and 2 means bad input. Use `--help` for injection options. In the CAD Python environment with `cad` on the module search path, `transport.simulate()` returns the same dictionary. Each event includes elapsed seconds, both edge coordinates and differential feed at the two grit tracks. A sheet counts only after a confirmed drop and support closure.

## Geometry and clock

CAD Y increases toward the wall. Path distance increases down the stack and towards the operator. The model unrolls the vertical tangent, 29.05 mm quarter circle, two shallow transitions to the actual deck and the horizontal run. It maps each edge back into Y and Z at every event. The nominal 210 mm sheet is inextensible in this model. For compression, stiffness and traction bounds see [the paper model](feed-physics.md).

| Event | Nominal calculation |
|---|---|
| Pick | The flat on a 20 mm D roller leaves about 41.89 mm of live circumference. A 14 mm advance reaches the separator. Confirm the indexed return to the flat. |
| Separate | The bottom edge passes through a 0.14 mm shim gap. A thickness station after the bend must independently confirm one sheet. |
| Transfer | Pad to roller distance is 134.23 mm. At 20 mm/s the 75.77 mm handoff window lasts 3.79 s. A 0.50 s response leaves 65.77 mm of shared grip. |
| Align | The centre sensor is at Y +10. Two proposed lateral spots at X ±120 compare leading-edge crossing times. A 10 ms difference at 20 mm/s represents 0.20 mm. |
| Register | Advance 22 mm from the detection command including the handoff at the grit nip. A 5 ms uncorrected delay adds 0.10 mm. The target rear edge is +198. Both rollers grip for about 12 mm of travel, then the transfer must lift. |
| Draw and return | Drive through one 195 mm out-and-back stroke by default. Check scale, grip, skew and return drift, then allow the requested drying time. |
| Eject | Re-arm the exit detector only at park, move the grit drive to its 195 mm limit and confirm exit occupancy. Engage the exit tyres before releasing the grit. |
| Drop | Wait for exit clearance, complete the short runout, raise the exit drive and confirm both releases. Open supports, require a settled drop, then close the supports. |

**A CAD correction emerged here.** The original transfer tyre stopped 0.20 mm above a 0.10 mm sheet resting on the deck. The updated [feeder](../cad/feeder.py) lowers the engaged axle to 64.20 and leaves the raised position at 67.40. The script verifies the contact against the solid geometry. The parked STEP has the same geometry as before. Nominal tangency still needs real spring pressure.

The input and exit drives use a constant effective surface speed. The grit test strokes use 200 mm/s² trapezoidal acceleration with a 40 mm/s speed ceiling. Drying defaults to 15 s. Transfer engagement and lift each allow 0.50 s, exit engagement and lift each allow 0.60 s, and the grit release allows 1.0 s. These are timing assumptions for the [controller bench](transport-control.md). Require actual confirmation before proceeding. The hand-operated prototype needs a separate operator wait. The test pattern is a paper shuttle, so elapsed time excludes an actual drawing and lateral motion.

## Why the tail can still stick

The exit roller at Y −61 cannot drive the trailing edge farther once contact ends. An initially clear beam or a timed 64 mm move alone is insufficient. With **zero assumed coast**, a requested release at −64 would leave 3 mm unexplained. The simulation uses a proposed reflective spot at X 0 and Y −55, upstream of the shaft envelope. A through-floor beam there could be obscured by previously stacked sheets. Verify detector field of view, spot size and mounting clearance before making the cover.

In the default run the detector clears, then another 5.5 mm of travel leaves the tail at −60.5. This is still 0.5 mm short of the axle centre. The leading edge stops at −270.5, leaving 12.5 mm before the rim. Further commanded travel is capped at grip loss. A successful drop depends on confirmed upper-shaft release and the lower wheels swinging away with the wings. There is **no guaranteed free throw**. Confirm this by hand first with curled and flat paper. A sensor transition cannot prove that the page actually fell.

The simulation samples the tray solids to find the support height, rim, raised drive gap, open passage and underside of the open wing relative to a full stack. For the 192 mm unsupported gap and floor at Z −18, the open passage measures 303.4 mm. The lowest open wing clears ten nominal sheets by 7 mm. It estimates the earliest free fall from the paper plane using gravity and adds 0.5 s for settling. Actual release may begin during rotation. Air resistance, curled edges, contact with a moving wing and the surface of the finished stack are unresolved. Require physical drop confirmation independently of the clock.

## Fault trials

- `--relay-delay-s 4` at nominal speed loses the upstream grip. A genuine pickup failure, late relay, missed index or stuck release must stop further feeding.
- `--latency-s 0.03` gives 0.60 mm of uncorrected movement at nominal speed. This exceeds the 0.5 mm registration limit. `--skew-mm 0.6` imposes differential travel across the 240 mm detector span.
- `--diameter-difference-mm 0.02` changes the effective right grit diameter. Differential travel varies as displacement times diameter difference divided by nominal diameter. The differential includes registration as well as plotting. Reject more than 0.20 mm across the two tracks.
- `--feed-slip` applies to the feeder and exit drive. `--grit-slip` applies in both grit directions. `--reverse-slip` adds loss only on return. All use fractions. A loss of 0.00001 on each 195 mm return accumulates to more than 0.20 mm after 103 reversals.
- `--fault exit-held`, `--fault no-drop` and `--fault jam` must never count that sheet. Each hold terminates the trial. Inspect the path and restore registration manually.

The nominal run assumes clean sensor readings, matched surface speeds and successful actuator confirmations. Several detectors and both roller releases are still design proposals. The model can detect discrepancies using simulated ground truth that the physical controller cannot yet see. Slip inputs are explicit scenarios, not measured probabilities. A passing run is not approval for unattended operation.

## Fabric pocket mode

![The powered exit raised for plotting and lowered for discharge](hardware/exit.jpg)

Run from the repository root in the [combined environment](simulation.md).

```sh
mkdir -p plots
python cad/transport.py --receiver pocket --ring-picker --sheets 3 > plots/pocket.json
python -m openplotter.replay examples/batch.json plots/pocket.json
python -m sim.run examples/gallery.json --receiver pocket --out plots/gallery
```

Create the output directory first if needed. The combined runner selects the ring picker for the pocket. Pass `--ring-picker` explicitly to the standalone transport script. Original wing mode remains available without flags.

The model uses the [sewn pocket](fabric.md), [powered lift](pocket-lift.md) and gravity-loaded free sheet beyond the last idler. It uses the supplied modulus and thickness with 80 gsm and permits initial curvature up to ±0.002 per mm and tilt up to ±0.09 rad. It checks the **actual remaining length** after runout and reserves 0.45 mm rod sag, 4 mm rim clearance and 3 mm inward fabric movement. Excessive stroke skew, insufficient insertion or a missed mouth hold the release.

Four confirmations replace the wing states. Require the pocket fitted and stack clear, a fresh break followed by clearance on the drop beam, independent proof of seating and a final ready check. At Z −166 a beam lies below the worst unreleased reach (−159.65) and above the allowed seated stack (−172). The fabric obstructs a simple outside beam. The geometry alone does not establish a working sensor. Record the transitions during lift and read them after release. The event clock substitutes ideal vertical fall plus a 0.5 s dwell and an extra ready check. Coordinates at the two beam transitions are vertical reference poses. Flight, bounce and flutter remain unmodelled.

Try `--fault missing-pocket`, `blocked-pocket`, `missed-mouth`, `no-drop`, `blocked-beam`, `no-seat` and `hung-page` one at a time. Each simulation should hold before the next pickup and leave the count unchanged.
