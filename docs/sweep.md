# X carriage travel and service clearances

![Belt-driven pen axis and enlarged view of the rail carriage](hardware/rail.jpg)

[Run the generator](motion.md) and execute `.cad-env/bin/python cad/sweep.py` from the repository root. The [audit](../cad/sweep.py) exits with an error on interference, loss of horn contact, a missed clearance target or an interval it cannot resolve. Numbers below are nominal CAD distances in mm. They do not include print error, bearing play, wiring, belt tension or deflection.

## Findings

The first thin block model omitted the return lips. Adding the lips revealed an overlap with the stand near the left switch. The revised stand steps down under the guide. Lowering the rail and narrowing the carriage gives room for the thicker link. A separate clamping jaw now bears on the back of the front belt strand. The earlier straight horn stopped short of the collar at the endpoints. Simply raising it made the inclined side cut into the shoulder at intermediate positions. The rounded contact now supports the shoulder throughout the lift.

| Pair | Computed clearance | Action before fitting power |
|---|---:|---|
| Link to closed window | 0.963 | Test across the whole rail with the lid latched. Include window bow and hinge tape. |
| Link to saddle top | 1.000 | Check under tension and with the harness attached. |
| Bearing block to nearest stand | 1.500 | Sweep to the switch by hand and verify the actual block lip. |
| Carriage to nearest arm at X −132 / +130 | 2.000 / 4.000 | Arms down during travel. Raise them only at centre. |
| Pen to nearest pinch at X −132 / +130 | 1.590 / 3.049 | Verify the pen nose with a gauge before homing. |
| Servo horn to sleeve | 0.600 | Measure contact radius and actual servo shaft position. |
| Horn to 12 mm barrel | 1.250 | Check free drop with the retaining tie in place. |
| Sleeve to collar | 0.250 radial | Check sliding fit on a printed pair before making spares. |

A straight Ø12 body extending down to 8.6 mm above the tip intersects the left pinch at X −132. Use a Ø1 tip through 0.5 mm, a nose within Ø8 up to 16 mm and a straight 7–12 mm grip from 16.6 to 41.6 mm above the tip. Thinner barrel diameters still require the correct shoulder height. The reference pen is 143.6 mm long including its tip. The insert above the pen is removed in all checks.

## Reproducible checks

- The cabinet, standard drive and gantry are assembled with simplified screw head envelopes, motor pilot, idler nut and link and carriage fastener cores. The nominal hardware check is independent of the published STEP part count. The idler spacer and wrap clearance are in the STEP model. The tiny bearing race, belt teeth and internal thread forms are omitted.
- Across X −132 to +130, the check encloses the nib, barrel, adapter and servo lever over the entire 4 mm lift. Bounding boxes reject distant parts. For closer pairs the minimum distance at the midpoint is compared with the largest possible movement to either endpoint. Any unresolved interval is halved and checked again. The current model takes 618 interval checks. The three intended sliding or clamping contacts on straight uniform sections are checked for zero overlap and position within the straight span.
- The lever rotates from about −14.4° to +14.4°. At 41 equally spaced heights the audit checks shoulder contact, absence of penetration and separation from the sleeve and barrel. These are samples of a rigid contact mechanism. They cannot verify the servo's actual horn geometry or tracking under load.
- With the pen raised at centre, each arm independently sweeps 0–8° and the window sweeps 0–85° about the rear edge. For rotations, the arc length at the furthest possible corner bounds movement. These service sweeps took 82 and 590 interval checks respectively. The hinge and pivot mating surfaces are assumed coaxial. No test permits homing with either arm lifted.
- The motion study addresses the standard case and gantry. Regenerate the [batch assembly](../cad/batch.py) separately for added covers, supports and transport. The real switch bracket, strain relief, flag, elastic movement, servo spline, screw-access tools and service hand space require a physical fit check.
