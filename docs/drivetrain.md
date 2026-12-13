# Motor, pulley and roller choices

[Which grit wheels fit and how to match a pair](grit-sourcing.md) · [Adjust bearing height](crown.md)

![Economy 20-tooth paper drive and 60-tooth reduction compared at the same angle](hardware/ratios.jpg)

**Trial one 17HS15-1504S-X1 and one BIGTREETECH TMC2209 V1.3 on the Y rig.** Check the pulley screw lands on the shaft flat, the controller socket matches the module and the paper reverses reliably at low current. If those checks pass, a second identical pair keeps spares simple. This combination matches the [thermal study](thermal.md). It has yet to run in this machine.

## UK shopping shortlist

| Part | Price seen, each | What to check |
|---|---:|---|
| [STEPPERONLINE UK 17HS15-1504S-X1](https://www.stepperonline.co.uk/nema-17-bipolar-45ncm-63-74oz-in-1-5a-42x42x39mm-4-wires-w-1m-pin-connector-17hs15-1504s-x1.html) | £7.21 | Preferred for both axes. Supplied 1 m lead. Verify cable exit, top clearance and motor connector pinout. |
| [STEPPERONLINE UK 17HS15-1684S](https://www.stepperonline.co.uk/nema-17-bipolar-1-8deg-36ncm-51oz-in-1-68a-42x42x39mm-4-wires-17hs15-1684s.html) | £7.38 | Possible X substitute with an earlier shaft flat. Allow for termination of 500 mm leads. The short projection makes the outward Y hub difficult. |
| [3DJake UK BIGTREETECH TMC2209 V1.3](https://www.3djake.uk/bigtreetech/stepper-motor-driver) | £6.30 incl. VAT | Select the exact model. The shop lists multiple versions on one page. |
| [Kunkune A4988 with heatsink](https://kunkune.co.uk/shop/servo-motors-and-shields/a4988-stepper-motor-driver-with-heat-sink/) | £1.35, sold out | Low-cost lead only. Pinout, sense resistors, chip and actual continuous current require confirmation. |
| [Rapid Electronics 75-0626, Pololu 2128](https://www.rapidonline.com/pololu-2128-a4988-stepper-motor-driver-breakout-board-75-0626) | £17.31, confirm VAT | Documented A4988 alternative. Headers require soldering. [The Pi Hut](https://thepihut.com/products/a4988-stepper-motor-driver-carrier-black-edition) also listed £9 but showed sold out. |

One preferred motor and driver total **£13.51** and two sets **£27.02** before delivery, possible motor VAT, cable changes and any warehouse surcharge. The [cost worksheet](builds.csv) allows £29 for the economy motors and drivers or £45 standard. The two-set difference is £1.98 or £17.98 respectively before those extras. Check two actual UK-delivered baskets first. The motor seller offers China dispatch to the UK and lists prices in sterling. UK warehouse stock was unconfirmed. None of the listings is a purchase or a guaranteed quote.

## Motor drawings and loads

![Common shaft and the free upper wheel over a driven lower wheel](hardware/grit.jpg)

Both are 1.8° two-phase bipolar motors with four M3 holes on a 31 ±0.1 mm square, minimum tapped depth 4.5 mm, a Ø22 × 2 pilot and a 42.3 mm maximum square face. The shafts are Ø5 mm with a 15 ±0.25 mm flat measured back from the end. The flat leaves 4.5 ±0.1 mm thickness. Check the actual screw engagement and avoid bottoming. The X shelf is 3 mm thick and the Y mounting web 5 mm.

| Manufacturer drawing | Body, mm | Shaft from face, mm | A/phase | Ω/phase at 25 °C | mH/phase at 1 kHz | Holding N·m |
|---|---:|---:|---:|---:|---:|---:|
| [17HS15-1504S-X1](https://files.omc-stepperonline.com/17HS15-1504S-X1_Full_Datasheet.pdf) | ≤40 | 24 ±1 | 1.50 | 2.30 | 4.40 | 0.45 |
| [17HS15-1684S](https://files.omc-stepperonline.com/17HS15-1684S_Full_Datasheet.pdf) | 39 nominal | 22 ±1 | 1.68 | 1.65 | 3.20 | 0.36 |

Allow ±10% on resistance and ±20% on inductance. The earlier [X1 drawing](https://omc-stepperonline.com/download/17HS15-1504S-X1.pdf#page=1) gives 39 ±1 mm and rotor inertia 54 g·cm² (5.4 × 10⁻⁶ kg·m²). The current X1 sheet leaves inertia blank. Treat 54 as a modelling assumption pending confirmation. The 1684S drawing explicitly specifies 54. Both current drawings give 10 N maximum dynamic axial load and 21 N maximum dynamic radial load at a 20 mm shaft projection. Check the resultant of both belt spans, including preload and transient tension. With parallel runs, even two 10 N spans leave little room at that reference load. Keep the shaft loads within the motor supplier's limits at the actual belt plane.

### What the torque curves tell us

[Approximate curve samples in SI torque units](motors.csv) come from plotted markers. Both charts specify a DM542T at 24 V, 2,000 pulses/rev and current labelled 1.69 A. The [DM542T manual, p. 9](https://www.omc-stepperonline.com/download/DM542T.pdf#page=9) pairs 1.69 A RMS with 2.37 A peak. The charts do not state the current convention. The apparent RMS value would exceed the X1 phase rating, so **do not copy the chart setting**.

| Source | 30 rpm | 90 rpm | 210 rpm | 300 rpm | 600 rpm | 1,200 rpm |
|---|---:|---:|---:|---:|---:|---:|
| [X1 manufacturer curve](https://files.omc-stepperonline.com/17HS15-1504S-X1_Torque_Curve.pdf), approximate N·m from [OYO chart for the same part number](https://www.oyostepper.es/images/upload/File/17HS15-1504S-X1_Torque_Curve.pdf#page=1) | 0.42 | 0.43 | 0.43 | 0.40 | 0.25 | 0.10 |
| [1684S manufacturer curve](https://www.omc-stepperonline.com/download/17HS15-1684S_Torque_Curve.pdf#page=1), approximate N·m | 0.36 | 0.35 | 0.38 | 0.37 | 0.29 | 0.10 |

The X1 PDF confirms the test conditions and speed labels. Only the OYO version yielded readable torque values. Both rows are approximate graph readings. Confirm against the supplier's current curves before making decisions with small margins. A pull-out point describes loss of synchronism while already turning. Starting torque, holding torque and a sustainable operating load differ. Simple current scaling can help explore sensitivity but cannot account for current regulation, resonance, chopper mode or winding dynamics. Avoid extrapolating below 30 rpm or above 1,200 rpm.

With 20 teeth at 2 mm pitch, X motor rpm is `60 v / 40`. At paper speed v in mm/s, Y motor rpm is `60 v × ratio / (π × 16.6)`. At the 40 mm/s commissioning ceiling this gives 60 rpm on X, 46 rpm for direct Y and 138 rpm for 3:1 Y. Measure effective grit diameter before selecting final steps/mm. Test each speed through full-load starts and reversals, then check the reference mark after a warm batch. The 16× firmware sends 3,200 pulses/rev. Compare curves by mechanical rpm.

## Pulley fit before spending on two motors

Use a [Technobots 6001-002](https://www.technobotsonline.com/20-tooth-5mm-bore-2mm-pitch-gt2-pulley-with-for-6mm-belts.html) as a £1.78 trial 20T, 5 mm bore drive pulley for each motor. The listing confirms two grub screws but omits their axial location. [123-3D DME00051](https://www.123-3d.co.uk/123-3D-GT2-high-resolution-timing-belt-pulley-20-teeth-6mm-belt-5mm-bore-GT2-20T-W6-B5-i2081.html) is a £5.25 alternative, 16 mm high and Ø15 outside. Overall height alone cannot establish engagement.

Measure shaft projection L, flat length F, axial offset b from belt centre to screw centre and the half-width w of the actual screw contact. A screw at distance s from the motor face needs `L − F + w < s < L − w`. Keep extra room for chamfers and alignment. With the full X1 tolerances the common flat interval is **10.25 to 23 mm** before those allowances. For the 1684S it is **8.25 to 21 mm**.

| Axis | Modelled geometry | Implication |
|---|---|---|
| [X carriage](../cad/motion.py) | Motor face Z69, belt centre Z87, hub facing the motor. The modelled 7 mm hub spans Z75–82. | `s = 18 − b`. A screw in the middle of that hub would land at 9.5 mm, near the start of an X1 flat. Measure first. A shorter projection can help here. Check that the shaft reaches through the hub and that the pulley flange clears the window. |
| [Y transport](../cad/rig.py) | Motor face X171, belt centre X186, hub outward. The CAD only includes pitch cylinders. | `s = 15 + b`. An illustrative 8.5 mm offset would put the screw at 23.5 mm, beyond a short X1 tolerance sample. A shorter shaft makes this worse. Simply reversing the hub puts that screw at 6.5 mm, before the flat, with potential interference at the mounting web. |

For example, with measured L = 24, F = 15, b = 7.5 and w = 0.75 mm, the two contact spans run 9.75–11.25 and 21.75–23.25 mm, both inside that particular flat. This is a selection example. The listed pulley has no verified b dimension. If an actual hub fails this check, look first for a compact hub placing its screw closer to the belt. Any shift of the belt plane must move both pulleys together and repeat the clearance checks against the mounting screws, shaft retainer, frame and cover. Test for hub slip using witness marks.

A [Runice P20-2GT-6-A-P5-H10](https://www.onetwo3d.co.uk/product/runice-2gt-toothed-idlers/) has a 5 mm bearing bore, 10 mm overall height and 15 mm flanges, close to the X idler envelope. Clamp only the inner races and check the spacer. For 3:1 Y the [Technobots 6001-046](https://www.technobotsonline.com/60-tooth-8mm-bore-2mm-pitch-gt2-pulley-with-for-6mm-belts.html) is £4.68 for 60T and an 8 mm bore. Confirm actual flange clearance and shaft retention before tensioning.

## Controller compatibility

The [MKS DLC32](https://github.com/makerbase-mks/MKS-DLC32) lists a 12 or 24 V input. Inspect the exact [V2.1 revision schematic and pin drawing](https://github.com/makerbase-mks/MKS-DLC32/blob/main/MKS-DLC32-main/hardware/README.md) alongside the module pinout. Confirm VM, grounds, motor phases, logic supply, enable, microstep straps and any extra DIAG or UART pins with power disconnected. The [commissioning profile](../firmware/README.md) requires standalone STEP/DIR at 16× on both axes. Do not assume interchangeable jumper settings. Verify travel per revolution with the belt removed.

- The [BIGTREETECH V1.3 manual, p. 4](https://3d.nice-cdn.com/upload/file/BIGTREETECH_TMC2209_V1.3_User_Manual.pdf) specifies 12–28 V DC and 2 A peak, and calls for active cooling above 1.2 A. Use that module-specific envelope even though the [generic guide](https://github.com/bigtreetech/docs/blob/master/docs/TMC2209.md) lists higher chip figures. Headroom above nominal 24 V is only 4 V. Check the actual bus including overshoot, board decoupling and cable length. Verify the installed sense resistors and VREF circuit against the correct revision.
- The [Pololu 2128](https://www.pololu.com/product/2128) specifies 8–35 V and roughly 1.2 A per coil without extra cooling in the vendor's conditions. The enclosed machine needs its own measurements. The [Allegro IC data](https://www.allegromicro.com/~/media/files/datasheets/a4988-datasheet.pdf) do not qualify an unverified carrier. A4988 full-step coil readings, peak current limit and sinusoidal RMS are different quantities.
- The thermal study compares 0.50 and 0.65 A RMS, about 0.71 and 0.92 A sine peaks. The numbers describe winding currents. Confirm how each driver sets its limit before applying power. Record cold and warm tracking, standstill current and printed mount temperatures. Stop if a pulley shifts or the frame softens.

## Shaft and pressure wheel alternatives

- [Ooznest Ø8 h6 solid hardened ground shaft](https://ooznest.co.uk/product/8mm-solid-hardened-ground-bearing-linear-shaft-cut-to-size/) is cut to order within ±0.5 mm. Specify 400 mm for the grit axis and 390 mm for the separate eject shaft. The listed £3 starting price excludes the chosen length adjustment. Obtain a basket price. [Bearings 'R Us](https://www.bearingsrus.co.uk/w8-h6-cf53-linearshaft-400mm) lists a fixed 400 mm h6 shaft at £25.80. Check bearing fit, straightness, axial end play and runout with the actual pulleys. A hard surface can let screws slip.
- For a readily replaceable **free** pinch wheel, bench-test two [624ZZ bearings, 4 × 13 × 5 mm](https://www.simplybearings.co.uk/products/624-zz-eu) side by side under one 10 mm band cut from [12 mm ID × 15 mm OD silicone tube](https://brewkegtap.co.uk/collections/camlock-fittings/products/platinum-cured-silicone-tubing-12mm-id-x-15mm-od-per-metre). The £3.50 tube showed sold out. Four bearings at £2.20 each and the [£6.70 replacement tube](lean/README.md) give £15.50 for two wheels before postage. With unchanged length and rubber volume, mounted OD is approximately `√(13² + 15² − 12²) = 15.81 mm`. The sleeve can change length, walk sideways or compress. Measure OD under load. Check bearing freedom and retention on the smooth axle. The 10 mm wheel centred at |X| 143 needs a 4 mm inner-race spacer to the arm instead of 3.5 mm. Retain from the other side without rubbing the tyre. Test marking, lint pickup and drag before adopting it. The [printed-end trial](lean/README.md) checks the altered pinch geometry.
- Keep the lower drive on [grit collars](sourcing.md#wheel-interfaces). No matched, off-the-shelf 8 mm bore grit sleeve was verified. Pair-match the loaded diameter and run the [tracking gate](bench.md#tracking-gate) before committing to a full batch.
