# Try a 140° exit cam on the hanging pocket

[![Two profile sections showing the exit lift, service access and rise against rod angle](timing.png)](timing.pdf)

[Assembly and timing sheet](timing.pdf) · [87-solid STEP](exit.step) · [Four print beds](../printset/cam.zip) · [Bed map](../printset/cam.pdf) · [Single cam to test](exit_camR.stl)

This trial replaces the two round eccentrics on the [assisted hanging receiver](../../docs/pocket-lift.md). It keeps the Ø4 × 396 crossrod and **5 mm lift**. A shorter rotation gives the [bench actuator](../../docs/actuators.md) more time to settle. Flat regions in the lift curve make the resting height less sensitive to angular errors. Each set screw is accessible from the front. The existing locking pin fits both end positions with the revised knob.

**Try the mechanism by hand on a supported low bench.** The moving roller still needs independent support while unlocked. The flat regions cannot restrain the shaft against a knock. Keep automatic operation disabled. A position switch alone can report success with no grip on the paper.

[Sense both ends at full lift](../../electronics/far_exit/) to catch a slipping left cam. [Print the two-strip grip test](../../docs/exit-grip/README.md) to check both ends independently before trying a powered handoff.

## Parts and assembly

1. Use [linkL](linkL.stl) and [linkR](linkR.stl) in place of the two [rod retainer links](../../docs/pocket-stops.md). Replace both [left](exit_slideL.stl) and [right](exit_slideR.stl) slides, [both cams](exit_camR.stl) and the [knob](exit_knob.stl). Retain the pocket rods, sleeves, lower rollers, guides, stops, pins, covers and hardware. This is one alternative set. Replacing a single cam would twist the roller.
2. Print one cam first and check the profile against the flat face of a slide. The thinnest wall around its 4.1 bore is **0.85 mm**. Reject voids, cracks, seam bumps and excessive play. Deburr the access holes. Check the two radial 2.5 pilots and the top pilot in the knob on a scrap part before tapping M3. Trial two M3 × 5 socket set screws and one M3 × 8 for the knob. Confirm a flat tip and a head fully below the cam envelope. Test grip on the actual smooth rod. The CAD represents thread cores only.
3. With the servo absent, support the roller. Assemble as in the [original sequence](../../docs/assisted.md) with the new parts loose. Position the cam centres at X ±170.5. Both set screws must point straight towards the front. Raise both slides by **2.2 mm** using equal temporary spacers. From the front, the 4.2 access holes in the guide tower and slide align with each screw. The driver check uses a 2 mm diameter, 80 mm long clear cylinder. Test actual tool and handle clearance. Fit the screws, then withdraw both tools.
4. Ease off the spacers and support the roller as it descends. Viewed from the **right**, turn the rod 110° anticlockwise to reach the lower rest. Orient the knob with the two opposite holes level and the third towards the front and down. Insert the retaining pin in the rear-facing hole. Tighten the knob screw from above. Mark a witness line across each cam and shaft. Check that the panel and knob can be removed again.
5. With the load supported, withdraw the pin, rotate a further **140° anticlockwise** and refit the pin through the third hole. The upper roller should rise evenly by 5 mm. Check for free play at the low end and sag at the high end. Test both paper strips and check all witness marks before and after repeated cycles. Never use a detent, pin or a stalled servo to define powered travel. The pin is for manual use only.

The four beds estimate 93.27 g and 9 h 1 min, including both complete links. The first test needs only the small cam. Check tool access, wear, alignment, rod grip and switch mounting on the real parts. No screw tightening torque or service lifetime is qualified.

## Profile and fit

For flat followers the support function h is the height above the rod centre. It is 2.9 through 10°, then 5.7 − 2.8 cos(1.5 × (angle − 10°)) until 130°, and 8.5 through 180°. Opposite heights add to 11.4. The slide rises by max(0, h − 3.5). The curve uses the support normal and the derivative with respect to radians, so contact can move up to 4.2 mm sideways. A simple polar plot of h would give the wrong profile.

The [ideal curve](law.py) has positive curvature radius h + h″ of at least 2.2 mm on the open segments. Radius is bounded by 8.5, leaving 1 mm beside the rotating envelope. The lower wall clears by at least 1.6. The screw opening interrupts the upper dwell away from the working 0–140° arc. Do not turn the roller beyond the marked positions.

The [hardware check](hardware.py) covers 0°, 70°, 140° and the assembly pose, with 201 interval checks on the translating assembly. The tool enters at Y −148, Z80.1. The [STEP exporter](export.py) checks each returned solid. A projection of the CAD tessellation onto the follower normal at 1,401 working angles differed from the ideal height by at most 0.0013 mm. That is a digital check, well below expected printer error. The STEP omits the bench driver, switches and wiring. The moving slide and switch bracket must remain removable.

## Timing and false confirmations

The [servo screen](../../sim/servo_trial.py) uses a linear torque–speed assumption. The [weighted shaft](../exit_trial/) binding example adds 0.22 N slide loss per end, cam friction coefficient 0.4, the full [helper spring load](../../electronics/limits/) and 0.35 N per upper switch. The two-switch case bounds shaft torque at 27.4 N mm, requiring 32.2 N mm at the horn with 85% transfer efficiency. The torque bound includes the highest spring force even away from full lift. Static friction, mounting errors and wiring still require measurement.

| Assumed torque and speed | Full command including settling | Margin to 1,200 ms |
|---|---:|---:|
| Nominal | 560 ms | 600 ms minimum wait, then 600 ms spare |
| 55% | 1,020 ms | 180 ms |
| 45% | 1,240 ms | **40 ms late** |

The [coordinator replay](sequence.py) deliberately treats each of these durations as uniform motion. It uses the nominal contact thresholds, a synthetic drop 65 ms after reaching 0.25 mm of lift and a separate seat event. At 1,020 ms full travel the lower indication is accepted after 734 ms and the upper after 840 ms. Both precede the mechanical endpoints. Even the 1,240 ms case can complete in the simulation. A controller completion alone cannot qualify the drive.

* With the far cam 60° behind, a single upper switch lets settling start at only **1.15 mm** lift at the far end. The simulated series pair holds on timeout. A bypassed second switch recreates the fault. With drives isolated, hold one switch closed and open the other. Verify that E_UP clears. Repeat with the two switches reversed. The series connection also loses the ability to distinguish which switch is open.
* A slide stuck 0.20 mm high passes the lower threshold. Both upper switches can still pass later. The replay supplies synthetic paper signals even in this fault to isolate the weakness in the position evidence. Test actual grip on both sides.
* A 1,500 ms sweep, missing down contact and premature drop each cause a hold. Neither firmware timings nor the original 180° design have been changed.

## Rebuild from the root

```sh
PYTHONPATH=cad:. python -m cad.exit_cam.hardware
PYTHONPATH=cad:. python -m cad.exit_cam.export
python -m cad.exit_cam.law
python -m cad.exit_cam.sequence
python -m cad.exit_cam.drawing
pdftoppm -scale-to 1360 -singlefile -png cad/exit_cam/timing.pdf cad/exit_cam/timing
python checks/run.py --strict cad/exit_cam
```
