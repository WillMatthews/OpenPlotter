# What stands between the model and a plot?

[Consolidated costs for the jig, rail and fabric receiver](budget/)

![Single sheet cabinet and assisted machine](hardware/stages.jpg)

**The first purchase to make count is a matched roller pair.** Grip affects the whole machine. Test the wheels on the [hand jig](jig.md) and then on one common shaft with real paper. Hold off on the batch hardware until that works. No physical test has been recorded here yet.

| Build stage | What could fail | Test before moving on |
|---|---|---|
| One roller | Bearing fit, poor grip, indentation or a tread seam | Use the [coupon and scrap test](jig.md). Measure loaded advance on both rollers, examine the backs of the strips and repeat after cleaning. |
| Full shaft | A sheet walks sideways, slips or changes length with humidity | [Log both edges](measurements.md) at cycle 0 and all 200 returns with `--every-return`. Require ≤0.20 mm spread at each edge including measurement uncertainty. Inspect skew separately. [Check apparent slip against an independent reference](paper-encoder/). Repeat with the actual guides and hanging sheet. |
| Pen head | Sleeve binds or tips when the load reverses | Check the [servo direction and lead](pen-drive.md) and [optical home overrun](../electronics/home/). Measure play under drag and tip clearance through the full stroke. Plot the [ten-ring sheet](calibration.md) and [ink trial](pen-trial.md). Choose a pressure, speed and dry time for each stock. |
| Magazine | Two sheets travel together or a corner folds | Test one sheet, nearly empty and full stacks. Vary curl, paper grain, humidity and roller wear. Confirm the double-sheet test rejects two thin pages without rejecting one thick page of the qualified stock. |
| Handoff | Competing drives buckle the sheet | Measure loaded surface speeds and lift timing. Check [both arm and cam signals](../electronics/limits/) before pickup. Watch the [paper turn](feed-physics.md) and [front edge](entry.md) in both directions. |
| Fabric receiver | A sheet clings, rests on a corner or smears the previous plot | Check the [sewing dimensions](fabric.md), loaded sag and [independent seating evidence](../electronics/seat/). Run 20 reversals over 10 seated sheets, then 10 supervised batches of 10. Record every missed or damaged page. |
| Actuation | A lift sticks, loses position or can descend without power | The current levers need a person. The [three rig-mounted servo trials](actuators.md) need guards and position sensing. Measure forces, actual travel, stops and loss-of-power positions before committing to actuators. Keep automatic operation disabled. |
| Controller and harness | Incorrect pin levels, hot drivers, brownouts, intermittent cables | Check real orientation, current settings, moving cable loops, noise, service access and strain relief. Measure startup, jam current, supply dips and [two-hour temperatures](thermal.md) and [custom controller hot spots](../electronics/heat/). |
| Firmware | A delayed event counts the wrong sheet or a reset loses alignment | Test the physical boards with dummy loads first. Interrupt each phase. Require a latched stop, pen up, path inspection, homing and explicit rearm. Do not retry an uncertain page automatically. |
| Above the desk | Pull-out, shelf flex, a loose guard or snagged fabric | Use a restrained low bench. Weigh the full machine and check supports, front access, cable movement, user reach, tip resistance and the actual wall fixing system before mounting. |
| Repeat build | Wrong revisions, overlooked fixings or high delivery charges | Reconcile one build-specific order including wiring, connectors, switches, fasteners, printed mass, cutting, PCB assembly, tax, shipping and spares. [Current comparison](lean.md) covers the hand-fed machine. |

## Where the simulation disagrees with the target

[Print the two-edge target and analyse a scan or phone photo](../host/registration/) to check the first reversal before the endurance trial. The [complete hand prototype](../cad/fitted/) has a contact switch. Use its [specific home checks](../cad/hand_home/) with the bought controller.

[How commercial grit drives worked](registration-physics.md) · [What builders tried](registration-practice.md) · [Paper tracking with a camera](witness.md) · [Optical registration](edge-light.md) · [Sampling stress test](registration-trials.md)

![Common shaft, paired rollers and idler](hardware/grit.jpg)

The [reference sensitivity case](mechanics.md) inserts a hypothetical 5 ppm bias per millimetre of total travel. It predicts 0.378 mm return spread over 72 m. The movement budget is just 0.20 mm. A uniform 2.78 ppm bias would use that whole budget before other effects. None of these numbers measures what the proposed wheel will do. Test both common drift and left–right difference. A motor encoder cannot see a page slipping on the grit.

## Electronics for the bench

[![Populated motion controller](../electronics/motion/preview.png)](../electronics/)

[Board drawing book](../electronics/boards.pdf) · [Board selection and fabrication checks](../electronics/) · [Assembly cost and sourcing](../electronics/assembly/) · [Sled and cable fit](../electronics/transport/fit.md) · [Read-only Pico sensor tests](../firmware/diagnostic/) · [Custom controller commissioning](../firmware/motion.md)

The custom electronics build adds two rear feeds for motion and a separate actuator supply. Use its rear panels and cable clearances together. Keep the original DLC32 option separate. The nine designs have passed KiCad checks. The bare PCBs, assembled boards and harnesses have no physical test record. Test one input and one motor stage at a time with the paper path clear. The simulated motion profile does not automate page loading.

## Latest shelf model

[Installed KiCad assembly](../electronics/installed/) · [Wiring schedule](../electronics/loom/) · [Encoder paths](../electronics/routes/) · [Original DLC32 assembly](../cad/out/shelf/shelf.step) · [Base](../cad/out/shelf/base.step) · [Long deck](../cad/out/shelf/deck.step) · [Generator](../cad/shelf.py)

![Fabric receiver, end seams and two rods](fabric-detail.png)

The 422-solid study combines the [assisted drive](assisted.md), [powered exit](pocket-lift.md), [rod retainers](pocket-stops.md), sewn envelope and the 15 mm deck extension. Use the drilled link pair from the retainer set and relieved slides from the pocket lift. Omit all flat tray parts. The electronics here are still the earlier bought-board study.

Four flush screw envelopes under the base use X ±165 and Y −12, −31 with Ø2.5 pilots 9 deep from below. The thread and wood strength are unverified. Check edge distances and material before drilling. The mounting tongues leave only 1 mm above the shelf. Restrain the pocket independently.

The registered and handoff states use paper resting on the deck. At full reach the free section follows a sampled gravity curve with a 0.6 mm horizontal tangent at the idler. The ejection check covers the hardware only. The [separate paper simulation](transport.md#fabric-pocket-mode) checks capture. Straight faces approximate the sewn panels. Thread, sleeves under the stiffener, actual wiring, contact loads and anchor strength still need a bench trial. The [pocket sensor study](pocket-sensors.md) explains why one successful drop signal alone cannot start the next page.
