# UK sourcing for ten-sheet batches

![Single sheet cabinet compared with the assisted feed and collection prototype](hardware/stages.jpg)

**Build the catcher by hand first.** Its £29.60 allowance protects the investment in the plotter if feeding proves unreliable. Next test a single roller and pad on scrap before making a full magazine. Keep the first automatic trials supervised, with one pen, a single ream of 80 gsm paper and no more than ten sheets.

## Spend in stages

The [incremental parts list](batch-bom.csv) uses GBP line totals. Add it to **one** manual build from [the comparison](options.md). These are planning figures based on supplier listings and engineering allowances, excluding delivery, filament, tools and failed prototypes. Check stock, variant, VAT, minimum order, delivery and dimensions in a single basket before committing. No part has been tested in this machine.

| Purchase stage | Extra | Running total with £195.41 manual mix | Stop and check |
|---|---:|---:|---|
| Catch | £29.60 | £225.01 | Turn the auxiliary drive and wings by hand. Can a dry sheet leave the nip, drop and stack without catching? |
| Hand | £58.30 | £283.31 | Hand-turn the pickup, separator and relay. Check ten single sheets, skew and release before reversing the paper. |
| Control | £76.25 | £359.56 | Motor and lift bench tests with no automatic queue. Verify torque, travel, holding and power. |
| Sense | £38.90 | £398.46 | Qualify all detectors, timeouts and fault handling before a supervised batch. |

All four stages add **£203.05**. That would mean £383.39 on the economy build or £476.48 on the standard build. With the recommended mix, the last two stages together exceed the initial £300 ceiling by £98.46 before delivery. Budget approval would be needed. The controller, drive adapters and sensors are candidate hardware. A working unattended feeder, sensor firmware and fault recovery are still development work.

The target mix above uses the budget guide and cover. To follow the integrated CAD with rail and glazing, add £37.02 at every stage. That makes £262.03 with just the catcher, £320.33 with both hand modules and £435.48 including controls and sensors. Compare all four combinations in the [cost breakdown](options.md#match-the-estimate-to-the-cad).

### Lowest-cost route

- A working pickup, pad, return spring, index cam and shaft from a discarded printer are more useful than a loose tyre. Take dimensions first. A donor designed for feeding a 210 mm edge may not accept 297 mm across the plotter. Reuse the individual mechanisms on a landscape-width support. Saving both paid pickup kits would remove £30 before any donor cost.
- [Printertree’s P1102 wear kit](https://printertree.uk/kitm1132feed-paper-feed-repair-kit-hp-laserjet-pro-p1102-m1132-m1136.html) lists RL1-2593 and RM1-4006 at £15 together. [Their individual listings](https://printertree.uk/hp-copier-printer-spares/laserjet-spare-parts/laserjet-pro-m127fn-mfp-repair-maintenance-supplies.html) show £5 and £1.81. If both separate items include the same carriers and hardware, two sets would save £16.38. This saving and donor reuse are alternatives. Compare VAT and delivery.
- The [manual-drive shaft pair](https://www.harfington.com/en-gb/products/p-1747393) leaves one Ø8 × 400 rod for the 390 mm output axle. Check length and end clearance before cutting a hardened rod. If using ordinary steel, budget £3.30 for a second metre of [EN3B](https://www.metals4u.co.uk/materials/mild-steel/mild-steel-round/round-bright/3070-p). One metre covers the three feeder axles with 34 mm spare for cuts. Keep precision shafting on the grit axis.
- Wiring a single pair of motors on a test jig first saves committing to the second driver and the remaining two motors until the loaded handoff works. A manual stack count starts with an empty tray, stops after ten and requires a human check after any interruption.

## Wheel interfaces

| Station | Candidate | Fit test |
|---|---|---|
| Main grit drive | [8 × 16 × 8 steel collars, £1.30 each](https://www.emmett-enterprises.com/index.php?main_page=product_info&products_id=5881) already counted in the base. [Frost 320 grit pressure-sensitive sheets, £11.99 pack](https://www.frost.co.uk/eastwood-contour-2-75-x-16-5-psa-320-grit-sandpaper-6-pack/) are a trial consumable. | Wrap two 8 mm strips with butt joints as in [the bench study](bench.md). Start near 50.3 mm long, trim to the actual hub and check the fit under load. Use the measured OD for calibration. Reject periodic seam marks, unequal tracking or shedding. No ready-to-fit carbide sleeve with a verified 8 mm bore was located. |
| Main and tray free wheels | [4 mm bore, 11 mm wide, Ø16 rubber pinch roller with bearing](https://digitalzakka.com/product/4x11x16mm-pinch-roller-wheel-for-vinyl-cutting-plotter/). [Grandado UK](https://gbr.grandado.com/products/2pcs-4x11x16mm-rubber-plotter-rollers-roland-vinyl-cutter-copper-core-pinch-roller-cutting-plotter-wheels-press-paper-wheel?variant=UHJvZHVjdFZhcmlhbnQ6NzgwMzIzNjc0) displayed £10.99 for a different selected pair. | Select **4.11.16** manually and reprice. The link defaults to 3.10.14. A copper core can require a different bearing arrangement. Confirm no binding and the actual inner-race width. The CSV adds only the two tray idlers. |
| Pickup | HP roller and pad pair at each station, X ±80. | The [feeder model](feeder.md) uses Ø20 × 20 D profiles on a common Ø8 axle. The donor listing does not specify bore, profile, drive key or width. Check the flat clears the stack and the working arc advances one sheet to the separator. Redraw around the donor if required. |
| Separation and transfer | [16 mm ID × 2 section EPDM rings](https://www.simplybearings.co.uk/products/2x16-epdm) on four grooved printed hubs with Ø8 bores. | Five per hub gives a nominal Ø20 over a 20 mm face. Test groove retention, effective loaded diameter, marking and paper friction against the pads. These are sealing rings being tried as tyres. |
| Powered exit | [12 mm ID × 2 section EPDM rings](https://uk.rs-online.com/web/p/gaskets-o-rings/0582040) on two Ø8 bore hubs with three grooves each. | Nominal Ø16 over a 10 mm face, leaving only 2 mm radial wall to the groove root. Place the locking feature beside the tyre. Reject creep, ink transfer or contact inside the artwork. |

The grit consumable replaces a manual build allowance. It is excluded from the incremental total. If substituting £11.99 for the £3 economy allowance, add £8.99. The £15 recommended roller allowance is sufficient for the trial consumable alone.

## Motion and sensing

Keep the existing FluidNC device responsible for plotting. The [Pico W](https://thepihut.com/products/raspberry-pi-pico-w) would supervise sheet handling on the local network. The host would need explicit ready, released, parked and fault messages between controllers. Loss of communication must stop further feeding. [The batch simulator](../host/BATCH.md) exercises the intended sequence only.

- Four [298:1 gearmotors](https://thepihut.com/products/micro-metal-gearmotor?variant=35654648273) drive the three input axles and the eject axle. At 75 rpm unloaded on 6 V a 20 mm tyre gives 78.5 mm/s and a 16 mm tyre 62.8 mm/s. For 20 mm/s aim for 19.1 rpm and 23.9 rpm respectively. Characterise the actual 5 V loaded speed, available torque and start PWM. Fit and time each handoff using the paper itself. Use a compliant or overrunning drive where two axles grip together. Gearmotor envelopes, adapters, sensor mounts and coupler space still need checking in CAD.
- Two [DRV8833 dual drivers](https://thepihut.com/collections/maker-store/products/adafruit-drv8833-dc-stepper-motor-driver-breakout-board) provide four channels. The vendor lists 1.2 A per channel, versus 0.7 A stall at 6 V for each selected motor. Verify the board current limit and thermal behaviour. The controller needs four more outputs for the transfer lift, exit lift and two tray supports. Trial [SG90s](https://thepihut.com/products/m5stack-sg90-servo) only after measuring the loaded lever torque.
- The [£3.45 converter](https://kunkune.co.uk/shop/dc-to-dc-converters/dc-dc-24v-12v-to-5v-5a-step-down-power-supply/) is a budget bench candidate. Measure actual simultaneous servo and motor starts, stall current, voltage sag, heat and the existing brick's headroom before integration. [Pololu D36V50F5](https://thepihut.com/collections/all/products/pololu-5v-5-5a-step-down-voltage-regulator-d36v50f5) is a £44.10 alternative, a £40.65 premium. Neither rating validates the full load.
- Five [beam pairs](https://thepihut.com/collections/motion-sensors/products/ir-break-beam-sensor-3mm-leds) cover input stock, two lateral leading-edge checks, output passage and a drop check below the wings. Shield them from room light and prove that the actual paper blocks them. Two edge times separated by Δt at speed v imply about v × Δt of edge mismatch. A drop pulse cannot establish that the sheet settled flat. Seven [lever switches](https://thepihut.com/collections/the-pi-hut/products/micro-switch-w-roller-lever-three-terminal) sense pickup home, both shaft releases and both limits of each wing. Arrange them to sense hardware rather than load the paper.
- [Pico W exposes 26 GPIOs](https://pip-assets.raspberrypi.com/categories/686-raspberry-pi-pico-w/documents/RP-008313-DS-1-pico-w-product-brief.pdf?disposition=inline#page=3). Eight motor inputs, four servos, five beams, seven switches and one analogue channel already take 25 before status, enable or fault lines. Move slow switches to an I²C expander and keep the timing channels local. Assign pins only after checking PWM slices and ADC availability.

### Double-sheet test

A digital presence beam cannot establish that exactly one sheet entered. Trial a [TSAL6200 emitter](https://uk.farnell.com/vishay/tsal6200/infrared-emitter-940nm-t-1-3-4/dp/3152856) facing a [TEFT4300 phototransistor](https://uk.farnell.com/vishay/teft4300/phototransistor-t1/dp/1045526) across a shielded gap before the relay. Use a conditioned analogue reading, sample with light off and on and reject saturated readings. Test empty, single and doubled samples from the actual ream at multiple lateral positions, including partial overlaps. Reserve fresh sheets for validation. Require distinct ranges with margin under ambient changes. If they overlap, keep operator verification and stop the automatic trial. Even a separated range at one spot can miss a partial double elsewhere.

A dedicated [ultrasonic double-sheet detector](https://www.scatts.co.uk/pepperl-fuchs-udc-18gm-400-3e3-m18-ultrasonic-2sheet-3xpnp-nc-192999-udc-18gm-400-3e3-21479237886165) is the upgrade to quote if needed. That example was back-order only. It needs its own mechanical space and an appropriate industrial signal interface. No price for it is included.
